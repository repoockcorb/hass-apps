# Mealie

Install and start the app, then open its web UI on port 9925 (default). Initial credentials documented upstream are `changeme@example.com` / `MyPassword`; change them immediately. Do not expose the service publicly before securing it.

Set `base_url` to the actual URL used to access Mealie (including scheme and port where needed). `allow_signup` defaults to false. Use a separate HTTPS reverse proxy for remote access. Ingress is not enabled.

SQLite and application data are intended to reside in `/data/mealie`, included in cold Home Assistant backups. Verify persistence and restore before relying on the app. Mealie also supports its own downloadable backups. Keep SQLite on local storage.

Upstream documentation: https://mealie.io/
