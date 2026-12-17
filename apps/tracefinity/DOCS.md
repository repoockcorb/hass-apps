# Tracefinity

Open http://HOME_ASSISTANT_IP:3011 and create an administrator account. Native authentication is enforced. Use HTTPS via an external reverse proxy for remote access. Enable secure cookies only with HTTPS.

Default IS-Net runs locally; allow about 3 GB of available RAM for this app alone. On x86 expose AVX to the VM. Remote providers require API keys and receive image crops. Keep keys private. Select the corresponding tracer in the comma-separated tracers option.

Storage is mapped from /app/storage to /data/tracefinity and included in cold backups. Verify backup and restore before relying on it. Start manually; enable start on boot if desired.

The initial health check tests the web root, not actual tracing or export generation. If authentication redirects prevent a 2xx response, select a verified public health endpoint before publication.
