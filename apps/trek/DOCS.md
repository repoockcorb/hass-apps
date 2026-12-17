# TREK

[TREK](https://github.com/liketrek/TREK) is a self-hosted, real-time
collaborative travel planner. This add-on runs the official TREK image inside
Home Assistant and keeps all of its data in the add-on's own storage, so it is
included in Home Assistant backups.

## First start

1. Install and start the add-on.
2. Open the **Log** tab. On the very first start TREK creates an admin account
   and prints its e-mail and password there (unless you filled in
   *Initial admin e-mail* and *Initial admin password* before starting).
3. Click **Open Web UI**, or browse to `http://<home-assistant-ip>:3010`, and
   log in. Change the admin password under your profile.

## Opening TREK

TREK is served on its own port (3010 by default; change it under
**Configuration → Network**). It does not run through Home Assistant Ingress:
the TREK web app expects to live at the root of a host (`/api`, `/ws`, its
service worker), and Ingress serves add-ons under a changing sub-path.

For access away from home, put TREK behind a reverse proxy or tunnel on its
own hostname, for example:

- **Nginx Proxy Manager** add-on → proxy host `trek.example.com` → `http://<ha-ip>:3010`
  (enable *Websockets support*).
- **Cloudflared** add-on → a public hostname pointing at `http://<ha-ip>:3010`.

Then set:

| Option | Value |
|---|---|
| Public URL | `https://trek.example.com` |
| Trusted proxies | `1` |
| Force HTTPS | on |

To show TREK in the Home Assistant sidebar, add a **Webpage** dashboard
pointing at TREK's URL. If Home Assistant is opened over HTTPS, that URL must
be HTTPS too, or the browser blocks the frame.

## Options

| Option | TREK variable | Notes |
|---|---|---|
| Log level | `LOG_LEVEL` | `error`, `warn`, `info`, `debug` |
| Public URL | `APP_URL` | Needed for SSO and links in e-mails |
| Allowed origins | `ALLOWED_ORIGINS` | Comma-separated |
| Encryption key | `ENCRYPTION_KEY` | Optional; auto-generated and stored if empty. Do not change it later. |
| Initial admin e-mail / password | `ADMIN_EMAIL` / `ADMIN_PASSWORD` | First start only |
| Default language | `DEFAULT_LANGUAGE` | e.g. `en` |
| Session length / with "Remember me" | `SESSION_DURATION` / `SESSION_DURATION_REMEMBER` | e.g. `24h`, `30d` |
| Allow local network | `ALLOW_INTERNAL_NETWORK` | On by default so TREK can reach Immich and other LAN services |
| Force HTTPS | `FORCE_HTTPS` | Only behind a TLS proxy |
| Trusted proxies | `TRUST_PROXY` | Proxy hop count |
| OIDC issuer / client ID / secret / button label / SSO only | `OIDC_*` | Single sign-on |
| Extra environment variables | anything | Any other setting from TREK's `docker-compose.yml` |

The time zone is taken from Home Assistant automatically. To set it
differently, add `TZ` under *Extra environment variables*.

Example of extra variables in YAML mode:

```yaml
env_vars:
  - name: SMTP_HOST
    value: smtp.example.com
  - name: SMTP_PORT
    value: "587"
  - name: UNSPLASH_ACCESS_KEY
    value: your-key
```

`PORT`, `NODE_ENV` and `TREK_DB_FILE` are managed by the add-on and are
ignored if listed there.

## Where the data lives

Inside the add-on's private storage (`/data` in the container):

- `/data/trek` — database (`travel.db`), keys, TREK's own backups, logs
- `/data/uploads` — files, photos, covers and avatars

Home Assistant backups include both. The add-on is stopped during a backup so
the SQLite database is copied consistently. TREK's own backup archives
(`trek/backups`), its logs and scratch files are left out of Home Assistant
backups to keep them small; use *Admin → Backups* in TREK if you want those.

## Locked out?

Open the add-on's terminal through the *Advanced SSH & Web Terminal* add-on
(protection mode off) and run:

```sh
docker exec -it -u node addon_local_trek node /app/server/reset-admin.js
```

It prints a new password for `admin@trek.local` (set `-e RESET_ADMIN_EMAIL=...`
and `-e RESET_ADMIN_PASSWORD=...` after `-u node` to choose your own).

(The container name is `addon_<repository-id>_trek` when installed from a
repository instead of as a local add-on; `docker ps | grep trek` shows it.)

## Upgrading TREK

The add-on version follows the TREK release it wraps. When TREK publishes a
new release, update `version` in `config.yaml` and the image tag in
`build.yaml` to the same number; Home Assistant then offers the update and
rebuilds the add-on. TREK runs its database migrations on start.
