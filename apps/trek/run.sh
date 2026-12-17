#!/bin/sh
# Home Assistant add-on start-up for TREK:
#   1. create TREK's data and uploads dirs inside the add-on's /data volume
#   2. hand them to the node user TREK runs as
#   3. turn the add-on options (/data/options.json) into environment variables
#   4. start TREK through the image's own entrypoint
set -e

OPTIONS_FILE=/data/options.json
DATA_DIR=/data/trek
UPLOADS_DIR=/data/uploads

log() { echo "[trek-addon] $*"; }

mkdir -p "$DATA_DIR/logs" \
  "$UPLOADS_DIR/files" "$UPLOADS_DIR/covers" "$UPLOADS_DIR/avatars" \
  "$UPLOADS_DIR/photos" "$UPLOADS_DIR/journey" "$UPLOADS_DIR/places"

# Only look at each dir's top level so a large uploads volume is not walked
# on every start; a fresh dir (root-owned) is handed over once.
for dir in "$DATA_DIR" "$UPLOADS_DIR"; do
  if [ -n "$(find "$dir" -maxdepth 1 \( ! -user node -o ! -group node \) -print -quit)" ]; then
    log "Handing $dir to the node user..."
    chown -R node:node "$dir"
  fi
done

if [ -f "$OPTIONS_FILE" ]; then
  env_file=$(mktemp)
  node /usr/local/lib/trek-addon/options-env.js "$OPTIONS_FILE" > "$env_file"
  # shellcheck disable=SC1090
  . "$env_file"
  rm -f "$env_file"
else
  log "No $OPTIONS_FILE found, starting with TREK defaults."
fi

log "Starting TREK $(cat /app/server/VERSION 2>/dev/null || echo '')"
exec /usr/local/bin/trek-entrypoint
