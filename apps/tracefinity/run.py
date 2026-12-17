import json
import os
import sys
from pathlib import Path

# Read Home Assistant configuration
options_file = Path("/data/options.json")

options = (
    json.loads(options_file.read_text())
    if options_file.exists()
    else {}
)

# Configure persistent storage permissions
storage = Path("/data/tracefinity")
storage.mkdir(parents=True, exist_ok=True)

uid = int(os.environ.get("PUID", "1000"))
gid = int(os.environ.get("PGID", "1000"))

os.chown(storage, uid, gid)
os.chmod(storage, 0o750)

# Map Home Assistant options to environment variables
keys = [
    "tracers",
    "max_upload_mb",
    "max_image_pixels",
    "stl_generation_concurrency",
    "stl_retention_hours",
    "auth_cookie_secure",
    "google_api_key",
    "gemini_image_model",
    "replicate_api_token",
    "replicate_model",
    "replicate_resolution",
    "fal_key",
    "fal_model",
    "fal_operating_resolution",
]

for key in keys:
    value = options.get(key)

    if value is not None and value != "":
        os.environ[key.upper()] = (
            str(value).lower()
            if isinstance(value, bool)
            else str(value)
        )

os.environ["AUTH_MODE"] = "native"
os.environ["STORAGE_PATH"] = "/app/storage"

# Start the original Tracefinity entrypoint
os.execvp(
    "docker-entrypoint.sh",
    ["docker-entrypoint.sh", *sys.argv[1:]]
)
