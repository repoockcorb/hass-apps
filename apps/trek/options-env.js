'use strict';
// Reads the Home Assistant add-on options file and prints POSIX `export`
// lines for run.sh to source. Values are single-quoted, so nothing in them is
// expanded by the shell. Option names and the count of variables set go to
// stderr (the add-on log); values never do.

const fs = require('node:fs');

const MAPPING = {
  log_level: 'LOG_LEVEL',
  app_url: 'APP_URL',
  allowed_origins: 'ALLOWED_ORIGINS',
  encryption_key: 'ENCRYPTION_KEY',
  admin_email: 'ADMIN_EMAIL',
  admin_password: 'ADMIN_PASSWORD',
  default_language: 'DEFAULT_LANGUAGE',
  session_duration: 'SESSION_DURATION',
  session_duration_remember: 'SESSION_DURATION_REMEMBER',
  allow_internal_network: 'ALLOW_INTERNAL_NETWORK',
  force_https: 'FORCE_HTTPS',
  trust_proxy: 'TRUST_PROXY',
  oidc_issuer: 'OIDC_ISSUER',
  oidc_client_id: 'OIDC_CLIENT_ID',
  oidc_client_secret: 'OIDC_CLIENT_SECRET',
  oidc_display_name: 'OIDC_DISPLAY_NAME',
  oidc_only: 'OIDC_ONLY',
};

// The add-on maps the host port onto container port 3000 and the data paths
// onto /data, so these must not be changed from the options.
const RESERVED = new Set(['PORT', 'NODE_ENV', 'TREK_DB_FILE']);

const log = (msg) => process.stderr.write(`[trek-addon] ${msg}\n`);
const quote = (value) => `'${String(value).replace(/'/g, `'\\''`)}'`;

function toEnvValue(value) {
  if (value === null || value === undefined) return undefined;
  if (typeof value === 'boolean') return value ? 'true' : 'false';
  const str = String(value).trim();
  return str === '' ? undefined : str;
}

function main() {
  const file = process.argv[2] || '/data/options.json';
  const options = JSON.parse(fs.readFileSync(file, 'utf8'));
  const env = new Map();

  for (const [option, name] of Object.entries(MAPPING)) {
    const value = toEnvValue(options[option]);
    if (value !== undefined) env.set(name, value);
  }

  for (const entry of Array.isArray(options.env_vars) ? options.env_vars : []) {
    const name = entry && typeof entry.name === 'string' ? entry.name.trim() : '';
    if (!/^[A-Za-z_][A-Za-z0-9_]*$/.test(name)) {
      log(`Ignoring env_vars entry with invalid name "${name}"`);
      continue;
    }
    if (RESERVED.has(name)) {
      log(`Ignoring env_vars entry ${name}: managed by the add-on`);
      continue;
    }
    const value = entry.value === undefined || entry.value === null ? '' : String(entry.value);
    env.set(name, value);
  }

  const lines = [];
  for (const [name, value] of env) lines.push(`export ${name}=${quote(value)}`);
  process.stdout.write(lines.join('\n') + (lines.length ? '\n' : ''));
  log(`Configured ${env.size} environment variable(s): ${[...env.keys()].join(', ') || 'none'}`);
}

try {
  main();
} catch (err) {
  log(`Could not read add-on options: ${err.message}`);
  process.exit(1);
}
