#!/bin/sh
set -eu
umask 077
if [ ! -s /data/.api-key-pepper ]; then
  head -c 48 /dev/urandom | base64 | tr -d '\n' > /data/.api-key-pepper.tmp
  mv /data/.api-key-pepper.tmp /data/.api-key-pepper
fi
export HBOX_AUTH_API_KEY_PEPPER="$(cat /data/.api-key-pepper)"
exec "$@"
