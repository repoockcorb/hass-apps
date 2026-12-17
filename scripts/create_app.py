import json, re
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parents[1]
def ask(label, default=''):
    return input(f'{label} [{default}]: ').strip() or default

def main():
    name=ask('App name'); slug=ask('Slug',re.sub(r'[^a-z0-9]+','-',name.lower()).strip('-'))
    if not name or not re.fullmatch(r'[a-z0-9][a-z0-9-]*',slug): raise SystemExit('Invalid name or slug')
    repo=ask('Upstream GitHub owner/repo'); image=ask('Upstream Docker image (without tag)')
    if not re.fullmatch(r'[\w.-]+/[\w.-]+',repo) or not re.fullmatch(r'[a-zA-Z0-9._/-]+',image): raise SystemExit('Invalid repository/image')
    prefix=ask('Docker tag prefix (enter none for no prefix)','v'); prefix='' if prefix=='none' else prefix
    port=int(ask('Container web port','8080')); host=int(ask('Host web port',str(port)))
    if not all(1<=p<=65535 for p in (port,host)): raise SystemExit('Invalid port')
    data=ask('Persistent data path (must already be /data or configurable to /data)','/data')
    envkey=ask('Environment variable to redirect storage to /data (blank if already /data)')
    if data!='/data' and not envkey: raise SystemExit('Custom storage wrapper required; cannot safely generate automatically')
    if envkey and not re.fullmatch(r'[A-Z_a-z][A-Z_a-z0-9]*',envkey): raise SystemExit('Invalid environment variable')
    arch=ask('Architectures, comma separated','amd64,aarch64').split(','); arch=[a.strip() for a in arch]
    if not arch or not set(arch)<= {'amd64','aarch64'}: raise SystemExit('Unsupported architecture')
    health=ask('HTTP health path','/'); assert health.startswith('/')
    folder=ROOT/'apps'/slug; folder.mkdir(parents=True,exist_ok=False)
    cfg=dict(name=name,version='0.0.0',slug=slug,description=name,url=f'https://github.com/{repo}',arch=arch,startup='application',boot='auto',init=False,ingress=False,ports={f'{port}/tcp':host},webui=f'http://[HOST]:[PORT:{port}]/',backup='cold',options={},schema={})
    (folder/'config.pending.yaml').write_text(yaml.safe_dump(cfg,sort_keys=False))
    (folder/'upstream.json').write_text(json.dumps(dict(repository=repo,image=image,tag_prefix=prefix,port=port,health_path=health,data_path='/data',revision=0,enabled=True),indent=2)+'\n')
    (folder/'Dockerfile').write_text(f'FROM {image}:placeholder\n'+(f'ENV {envkey}=/data\n' if envkey else ''))
    for f in ['README.md','DOCS.md']:(folder/f).write_text(f'# {name}\n\nUpstream: https://github.com/{repo}\n\nVerify authentication, storage persistence and backups before use.\n')
    (folder/'CHANGELOG.md').write_text('# Changelog\n')
    print(f'Created {folder}. Review files, commit and push, then run Publish apps.')
if __name__=='__main__':main()
