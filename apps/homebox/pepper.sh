#!/bin/sh
set -eu

umask 077

OPTIONS="/data/options.json"

# Read Home Assistant configuration
get_option() {
    if [ -f "$OPTIONS" ]; then
        jq -r --arg key "$1" --arg default "$2" \
            'if has($key) then .[$key] else $default end' \
            "$OPTIONS"
    else
        printf '%s\n' "$2"
    fi
}

# Homebox configuration
export HBOX_OPTIONS_ALLOW_REGISTRATION="$(get_option allow_registration true)"
export HBOX_OPTIONS_AUTO_INCREMENT_ASSET_ID="$(get_option auto_increment_asset_id true)"
export HBOX_WEB_MAX_UPLOAD_SIZE="$(get_option max_upload_size 20)"
export HBOX_LOG_LEVEL="$(get_option log_level info)"

# Persistent API key pepper
if [ ! -s /data/.api-key-pepper ]; then
    head -c 48 /dev/urandom | base64 | tr -d '\n' \
        > /data/.api-key-pepper.tmp

    mv /data/.api-key-pepper.tmp /data/.api-key-pepper
fi

export HBOX_AUTH_API_KEY_PEPPER="$(cat /data/.api-key-pepper)"

# Start Homebox
exec "$@"
