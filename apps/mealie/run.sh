#!/bin/sh
set -eu
mkdir -p /data/mealie
chown -R "${PUID:-911}:${PGID:-911}" /data/mealie
chmod 0700 /data/mealie
exec /opt/mealie/bin/python - <<'PY'
import json, os
from pathlib import Path
p = Path('/data/options.json')
options = json.loads(p.read_text()) if p.exists() else {}
if options.get('base_url'):
    os.environ['BASE_URL'] = options['base_url']
os.environ['ALLOW_SIGNUP'] = str(options.get('allow_signup', False)).lower()
os.execv('/app/run.sh', ['/app/run.sh'])
PY
