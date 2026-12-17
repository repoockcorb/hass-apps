#!/bin/sh
set -eu

umask 077

OPTIONS="/data/options.json"

# Read Home Assistant configuration
get_option() {
    if [ -f "$OPTIONS" ]; then
        jq -r --arg key "$1" --arg default "$2" \
            'if has($key) and .[$key] != null
             then .[$key]
             else $default
             end' "$OPTIONS"
    else
        printf '%s\n' "$2"
    fi
}

# General configuration
export HBOX_OPTIONS_ALLOW_REGISTRATION="$(get_option allow_registration true)"
export HBOX_OPTIONS_AUTO_INCREMENT_ASSET_ID="$(get_option auto_increment_asset_id true)"
export HBOX_WEB_MAX_UPLOAD_SIZE="$(get_option max_upload_size 20)"
export HBOX_LOG_LEVEL="$(get_option log_level info)"

# Disable upstream update notifications
export HBOX_OPTIONS_GITHUB_RELEASE_CHECK="false"

# Base URL
BASE_URL="$(get_option base_url "")"

if [ -n "$BASE_URL" ]; then
    export HBOX_OPTIONS_HOSTNAME="$BASE_URL"
fi

# SMTP configuration
SMTP_HOST="$(get_option smtp_host "")"

if [ -n "$SMTP_HOST" ]; then
    export HBOX_MAILER_HOST="$SMTP_HOST"
    export HBOX_MAILER_PORT="$(get_option smtp_port 587)"
    export HBOX_MAILER_FROM="$(get_option smtp_from "")"
    export HBOX_MAILER_USERNAME="$(get_option smtp_user "")"
    export HBOX_MAILER_PASSWORD="$(get_option smtp_password "")"
fi

# Persistent API key pepper
if [ ! -s /data/.api-key-pepper ]; then
    head -c 48 /dev/urandom | base64 | tr -d '\n' \
        > /data/.api-key-pepper.tmp

    mv /data/.api-key-pepper.tmp /data/.api-key-pepper
fi

export HBOX_AUTH_API_KEY_PEPPER="$(cat /data/.api-key-pepper)"

# Start Homebox
exec "$@"
