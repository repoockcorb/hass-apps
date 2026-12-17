import json, os, re, subprocess as sp, tempfile, time
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT)
def run(*args): return sp.check_output(args,text=True).strip()
def call(*args): sp.run(args,check=True)
def version(s):
    if not re.fullmatch(r'\d+\.\d+\.\d+',s): raise ValueError(f'Unsupported version {s}')
    return tuple(map(int,s.split('.')))
def release(folder):
    meta=json.loads((folder/'upstream.json').read_text());
    if not meta.get('enabled',True): return
    live=folder/'config.yaml'; pending=folder/'config.pending.yaml'; cfg=yaml.safe_load((live if live.exists() else pending).read_text())
    tag=run('gh','api',f'repos/{meta["repository"]}/releases/latest','--jq','.tag_name'); target=tag.removeprefix('v'); version(target)
    if live.exists() and version(target)<=version(str(cfg['version'])): return
    image=f'ghcr.io/{os.environ["GITHUB_REPOSITORY_OWNER"].lower()}/ha-app-{folder.name}'
    source=f'{meta["image"]}:{meta["tag_prefix"]}{target}'
    dockerfile=folder/'Dockerfile'; original=dockerfile.read_text(); candidate=re.sub(r'^FROM [^\n]+',f'FROM {source}',original,count=1,flags=re.M)
    platforms=[{'amd64':'amd64','aarch64':'arm64'}[a] for a in cfg['arch']]
    with tempfile.TemporaryDirectory() as tmp:
        df=Path(tmp)/'Dockerfile'; df.write_text(candidate)
        for arch in platforms:
            local=f'ha-test-{folder.name}:{arch}'
            call('docker','buildx','build','--platform',f'linux/{arch}','--load','-f',str(df),'-t',local,str(folder))
            with tempfile.TemporaryDirectory() as storage:
                os.chmod(storage,0o777)
                cid=run('docker','run','-d','--platform',f'linux/{arch}','-v',f'{storage}:/data','-p',f'127.0.0.1::{meta["port"]}',local)
                try:
                    address=run('docker','port',cid,f'{meta["port"]}/tcp').splitlines()[0]
                    call('curl','--fail','--silent','--show-error','--retry','60','--retry-delay','3','--retry-all-errors',f'http://{address}{meta["health_path"]}')
                finally:
                    call('docker','logs',cid); call('docker','rm','-f',cid)
        call('docker','buildx','build','--platform',','.join('linux/'+a for a in platforms),'--push','-f',str(df),'-t',f'{image}:{target}','--label',f'org.opencontainers.image.source=https://github.com/{os.environ["GITHUB_REPOSITORY"]}',str(folder))
    manifest=json.loads(run('docker','buildx','imagetools','inspect','--raw',f'{image}:{target}'))
    if 'manifests' in manifest and not set(platforms)<= {m.get('platform',{}).get('architecture') for m in manifest['manifests']}: raise RuntimeError('Missing architecture')
    # Anonymous pull must work before advertising. Use isolated Docker credentials.
    with tempfile.TemporaryDirectory() as tmp:
        sp.run(['docker','--config',tmp,'manifest','inspect',f'{image}:{target}'],check=True,stdout=sp.DEVNULL)
    cfg.update(version=target,image=image); live.write_text(yaml.safe_dump(cfg,sort_keys=False)); pending.unlink(missing_ok=True); dockerfile.write_text(candidate)
    log=folder/'CHANGELOG.md'; log.write_text(f'## {target}\n\n- Update to upstream {tag}.\n\n'+log.read_text())
    call('git','add',str(folder)); call('git','commit','-m',f'Release {folder.name} {target}'); call('git','push')
    release_tag=f'{folder.name}-v{target}'
    call('gh','release','create',release_tag,'--target',run('git','rev-parse','HEAD'),'--title',f'{cfg["name"]} {target}','--notes',f'Upstream {tag}; image `{image}:{target}`')
def main():
    failures=[]
    for folder in sorted((ROOT/'apps').iterdir()):
        if not (folder/'upstream.json').exists():continue
        try:release(folder)
        except Exception as e:
            print(f'::error::{folder.name}: {e}',flush=True); failures.append(folder.name)
            if run('git','status','--porcelain'): raise
    if failures: raise SystemExit('Failed: '+', '.join(failures))
if __name__=='__main__':main()
