
import json, os, re, subprocess as sp, tempfile, time
from pathlib import Path
import yaml
import traceback
from contextlib import contextmanager

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)


def run(*args):
    return sp.check_output(args, text=True).strip()


def call(*args):
    sp.run(args, check=True)


def version(s):
    # Support upstream versions, legacy hyphen-based revisions
    # and new dot-based revisions.
    match = re.fullmatch(
        r'(\d+)\.(\d+)\.(\d+)(?:[.-](\d+))?', s
    )

    if not match:
        raise ValueError(f'Unsupported version {s}')

    return tuple(int(x or 0) for x in match.groups())


def release_plan(upstream, published, revision):
    if type(revision) is not int or revision < 0:
        raise ValueError('revision must be a non-negative integer')

    base = version(upstream)[:3]

    if published is not None:
        current = version(published)

        if base < current[:3]:
            return None

        if base > current[:3]:
            revision = 0

        elif revision < current[3]:
            return None

        elif revision == current[3]:
            # Allow migration from legacy hyphen-based versions.
            # Example: 3.33.0-1 -> 3.33.0.1
            if not (revision > 0 and '-' in published):
                return None

    target = f'{upstream}.{revision}' if revision else upstream

    return target, revision


@contextmanager
def test_storage(local, arch, options):
    volume = run('docker', 'volume', 'create')

    try:
        sp.run(
            [
                'docker', 'run', '--rm', '-i',
                '--platform', f'linux/{arch}',
                '--user', '0:0',
                '--entrypoint', '/bin/sh',
                '-v', f'{volume}:/data',
                local, '-c',
                'chmod 0777 /data && '
                'cat > /data/options.json && '
                'chmod 0644 /data/options.json'
            ],
            input=json.dumps(options),
            text=True,
            check=True
        )

        yield volume

    finally:
        call('docker', 'volume', 'rm', volume)


def release(folder):
    meta = json.loads(
        (folder / 'upstream.json').read_text()
    )

    if not meta.get('enabled', True):
        return

    live = folder / 'config.yaml'
    pending = folder / 'config.pending.yaml'

    cfg = yaml.safe_load(
        (live if live.exists() else pending).read_text()
    )

    tag = run(
        'gh', 'api',
        f'repos/{meta["repository"]}/releases/latest',
        '--jq', '.tag_name'
    )

    upstream = tag.removeprefix('v')
    version(upstream)

    if not re.fullmatch(r'\d+\.\d+\.\d+', upstream):
        raise ValueError(f'Unsupported upstream tag {tag}')

    plan = release_plan(
        upstream,
        str(cfg['version']) if live.exists() else None,
        meta.get('revision', 0)
    )

    if plan is None:
        return

    target, revision = plan

    image = (
        f'ghcr.io/'
        f'{os.environ["GITHUB_REPOSITORY_OWNER"].lower()}'
        f'/ha-app-{folder.name}'
    )

    source = (
        f'{meta["image"]}:'
        f'{meta["tag_prefix"]}{upstream}'
    )

    dockerfile = folder / 'Dockerfile'
    original = dockerfile.read_text()

    candidate = re.sub(
        r'^FROM [^\n]+',
        f'FROM {source}',
        original,
        count=1,
        flags=re.M
    )

    platforms = [
        {'amd64': 'amd64', 'aarch64': 'arm64'}[a]
        for a in cfg['arch']
    ]

    # Validate the upstream manifest before spending
    # time building.
    manifest = json.loads(
        run(
            'docker', 'buildx', 'imagetools',
            'inspect', '--raw', source
        )
    )

    if 'manifests' in manifest:
        available = {
            m.get('platform', {}).get('architecture')
            for m in manifest['manifests']
            if m.get('platform', {}).get('os') == 'linux'
        }

        if not set(platforms) <= available:
            raise RuntimeError(
                f'{source}: missing architectures '
                f'{set(platforms) - available}'
            )

    elif len(platforms) > 1:
        raise RuntimeError(
            f'{source}: expected a multi-architecture image'
        )

    with tempfile.TemporaryDirectory() as tmp:
        df = Path(tmp) / 'Dockerfile'

        df.write_text(
            candidate
            + '\nARG TARGETARCH'
            + '\nARG HA_ARCH'
            + '\nARG HA_VERSION'
            + '\nLABEL io.hass.arch="${HA_ARCH}" '
            + 'io.hass.version="${HA_VERSION}" '
            + 'io.hass.type="addon"\n'
        )

        labels = [
            '--label',
            f'io.hass.name={cfg["name"]}',

            '--label',
            f'io.hass.description={cfg["description"]}',

            '--label',
            'org.opencontainers.image.source='
            f'https://github.com/'
            f'{os.environ["GITHUB_REPOSITORY"]}'
        ]

        if cfg.get('url'):
            labels += [
                '--label',
                f'io.hass.url={cfg["url"]}'
            ]

        tested = []

        for arch in platforms:
            local = f'ha-test-{folder.name}:{arch}'

            ha_arch = {
                'amd64': 'amd64',
                'arm64': 'aarch64'
            }[arch]

            call(
                'docker', 'buildx', 'build',
                '--platform', f'linux/{arch}',
                '--load',
                '-f', str(df),
                '-t', local,
                '--build-arg', f'HA_ARCH={ha_arch}',
                '--build-arg', f'HA_VERSION={target}',
                *labels,
                str(folder)
            )

            options = dict(cfg.get('options') or {})
            options.update(meta.get('test_options', {}))

            with test_storage(local, arch, options) as storage:
                env = []

                for key, value in (
                    cfg.get('environment') or {}
                ).items():

                    env += [
                        '-e',
                        f'{key}='
                        f'{str(value).lower() if isinstance(value, bool) else value}'
                    ]

                cid = run(
                    'docker', 'run', '-d',
                    '--platform', f'linux/{arch}',
                    *(
                        ['--init']
                        if cfg.get('init', True)
                        else []
                    ),
                    *env,
                    '-v', f'{storage}:/data',
                    '-p', f'127.0.0.1::{meta["port"]}',
                    local
                )

                try:
                    address = run(
                        'docker', 'port',
                        cid, f'{meta["port"]}/tcp'
                    ).splitlines()[0]

                    deadline = (
                        time.monotonic()
                        + int(meta.get('health_timeout', 300))
                    )

                    while True:
                        if run(
                            'docker', 'inspect', '-f',
                            '{{.State.Running}}', cid
                        ) != 'true':

                            raise RuntimeError(
                                f'{folder.name}/{arch} '
                                'exited during startup'
                            )

                        result = sp.run(
                            [
                                'curl',
                                '--silent',
                                '--output', '/dev/null',
                                '--write-out', '%{http_code}',
                                '--connect-timeout', '3',
                                '--max-time', '10',
                                f'http://{address}'
                                f'{meta["health_path"]}'
                            ],
                            capture_output=True,
                            text=True
                        )

                        if (
                            result.returncode == 0
                            and result.stdout.startswith('2')
                        ):
                            break

                        if time.monotonic() >= deadline:
                            raise RuntimeError(
                                f'{folder.name}/{arch} '
                                'health check timed out: '
                                f'{result.stdout}'
                            )

                        time.sleep(3)

                finally:
                    sp.run([
                        'docker', 'logs',
                        '--tail', '150', cid
                    ])

                    sp.run([
                        'docker', 'rm', '-f', cid
                    ])

            tested.append((arch, local))

        # Publish the exact images that passed testing,
        # rather than performing a second build.
        refs = []

        for arch, local in tested:
            ref = f'{image}:{target}-{arch}'

            call('docker', 'tag', local, ref)
            call('docker', 'push', ref)

            refs.append(ref)

        call(
            'docker', 'buildx', 'imagetools',
            'create',
            '-t', f'{image}:{target}',
            *refs
        )

    # Verify the published multi-architecture manifest.
    manifest = json.loads(
        run(
            'docker', 'buildx', 'imagetools',
            'inspect', '--raw',
            f'{image}:{target}'
        )
    )

    if 'manifests' in manifest and not set(platforms) <= {
        m.get('platform', {}).get('architecture')
        for m in manifest['manifests']
    }:
        raise RuntimeError('Missing architecture')

    # Anonymous pull must work before advertising.
    # Use isolated Docker credentials.
    with tempfile.TemporaryDirectory() as tmp:
        sp.run(
            [
                'docker', '--config', tmp,
                'manifest', 'inspect',
                f'{image}:{target}'
            ],
            check=True,
            stdout=sp.DEVNULL
        )

    # Update release metadata.
    meta['revision'] = revision

    (folder / 'upstream.json').write_text(
        json.dumps(meta, indent=2) + '\n'
    )

    # Advertise the app only after successful publication.
    cfg.update(
        version=target,
        image=image
    )

    live.write_text(
        yaml.safe_dump(cfg, sort_keys=False)
    )

    pending.unlink(missing_ok=True)
    dockerfile.write_text(candidate)

    # Update the changelog.
    note = (
        f'Wrapper revision {revision} for upstream {tag}'
        if revision
        else f'Update to upstream {tag}'
    )

    log = folder / 'CHANGELOG.md'

    log.write_text(
        f'## {target}\n\n'
        f'- {note}.\n\n'
        + log.read_text()
    )

    # Commit and publish the updated app configuration.
    call('git', 'add', str(folder))

    call(
        'git', 'commit',
        '-m', f'Release {folder.name} {target}'
    )

    call(
        'git', 'pull',
        '--rebase', 'origin', 'main'
    )

    call('git', 'push', 'origin', 'main')

    # Create the GitHub release.
    release_tag = f'{folder.name}-v{target}'

    call(
        'gh', 'release', 'create',
        release_tag,
        '--target', run('git', 'rev-parse', 'HEAD'),
        '--title', f'{cfg["name"]} {target}',
        '--notes', f'Upstream {tag}; image `{image}:{target}`'
    )


def main():
    failures = []

    for folder in sorted((ROOT / 'apps').iterdir()):
        if not (folder / 'upstream.json').exists():
            continue

        try:
            release(folder)

        except Exception as e:
            traceback.print_exc()

            print(
                f'::error::{folder.name}: {e}',
                flush=True
            )

            failures.append(folder.name)

            if run('git', 'status', '--porcelain'):
                raise

    if failures:
        raise SystemExit(
            'Failed: ' + ', '.join(failures)
        )


if __name__ == '__main__':
    main()
