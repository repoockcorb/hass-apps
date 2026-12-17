# Repoockcorb Community Apps

One Home Assistant repository, independent app versions, prebuilt GHCR images. Homebox is the initial candidate.

## Setup
Upload all files including `.github` to a public repository `repoockcorb/ha-apps`. Enable Actions write permissions and allow the bot to push to the default branch. Run **Publish apps**. The first run may fail at the anonymous registry check: open each newly created GitHub package, make it public, then rerun. Only after publication does `config.pending.yaml` become `config.yaml`, making the app discoverable. Add `https://github.com/repoockcorb/ha-apps` to the HA app store. Do not remove an existing Homebox installation until its data is migrated and verified.

## Add an app
```sh
python -m pip install -r requirements.txt
python scripts/create_app.py
```
Review generated files, commit and push. No issue forms or per-app workflows. The generator supports single-container HTTP apps with GitHub stable releases in X.Y.Z or vX.Y.Z format, matching Docker tags, and storage directly in /data or redirected via an environment variable. Other storage layouts, multi-container services, special permissions and ingress require manual adaptation. Verify upstream license, entrypoint, user permissions, ports, data persistence, authentication and backup restore. Avoid host port conflicts.

## Updates
The shared workflow checks every six hours, builds and smoke-tests each changed app for its selected architectures, pushes versioned images, checks anonymous access, commits the advertised version and creates an app-specific release. Existing versions are retained. A failed app normally does not stop other apps unless the git working tree is dirty. No automatic downgrades. Wrapper-only changes require a separately designed revision mechanism; the current engine publishes new upstream versions only. If release creation fails after the commit, create the missing GitHub release manually. A smoke test is not a full functional or migration test. No live Docker or GitHub tests have been performed on this package.
