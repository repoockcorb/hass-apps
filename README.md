# Cooperbilt Community Apps

A collection of community-maintained Home Assistant apps built using official upstream Docker images, with automated updates, independent application versions and prebuilt multi-architecture images hosted on GitHub Container Registry (GHCR).

## Available Apps

| App | Description | Upstream |
| --- | --- | --- |
| Homebox | Home inventory and organisation management | [GitHub](https://github.com/sysadminsmedia/homebox) |
| TREK | Self-hosted collaborative travel planner | [GitHub](https://github.com/liketrek/TREK) |
| Mealie | Recipe management, meal planning and shopping lists | [GitHub](https://github.com/mealie-recipes/mealie) |
| Tracefinity | AI-assisted custom tool storage and Gridfinity generation | [GitHub](https://github.com/tracefinity/tracefinity) |

Apps become available in the Home Assistant app store once their initial build, testing and publication have completed successfully.

## Features

- Automated upstream release detection every six hours.
- Prebuilt AMD64 and ARM64 container images.
- No local container builds required on Home Assistant.
- Independent application versions and GitHub releases.
- Automatic container startup and HTTP smoke testing.
- Persistent application storage.
- Home Assistant configuration options and translations.
- Manual wrapper revisions with automatic revision resets.
- Centralised GitHub Actions publishing workflow.
- Python-based application generator.

## Installation

1. Open Home Assistant.
2. Navigate to **Settings → Apps → App Store**.
3. Open the three-dot menu and select **Repositories**.
4. Add the following repository:

   https://github.com/repoockcorb/hassio-apps

5. Select the application you wish to install.
6. Configure the application as required and start it.

All applications use prebuilt container images downloaded from GitHub Container Registry.

## Supported Architectures

| Architecture | Platform | Supported |
| --- | --- | --- |
| amd64 | x86-64 | Yes |
| aarch64 | ARM64 | Yes |
| armv7 | 32-bit ARM | No |
| armhf | 32-bit ARM | No |
| i386 | 32-bit x86 | No |

Individual application support depends on upstream container image availability.

## Automatic Updates

The shared GitHub Actions workflow checks for new stable upstream releases every six hours.

When an update is detected, the workflow:

1. Detects the latest stable upstream version.
2. Resolves the corresponding upstream Docker image.
3. Builds the Home Assistant wrapper for each supported architecture.
4. Generates Home Assistant configuration options for testing.
5. Performs container startup and HTTP smoke tests.
6. Publishes the tested images to GHCR.
7. Creates a multi-architecture image manifest.
8. Verifies anonymous registry access.
9. Updates the advertised Home Assistant app version.
10. Creates an application-specific GitHub release.

Failed builds do not advertise a new application version. Previously published versions are retained, and automatic downgrades are not performed.

## Versioning

Each application maintains its own independent version, based on the upstream release and an optional Home Assistant wrapper revision.

| Event | Example version |
| --- | --- |
| Initial upstream release | `1.2.3` |
| First wrapper revision | `1.2.3-1` |
| Second wrapper revision | `1.2.3-2` |
| New upstream patch release | `1.2.4` |
| New upstream minor release | `1.3.0` |
| New upstream major release | `2.0.0` |

Wrapper revisions allow changes to the Home Assistant implementation to be published without waiting for a new upstream release.

To publish a wrapper update, increment the `revision` field in the application's `upstream.json`:

```json
"revision": 1
```

The revision counter automatically resets to `0` when a new upstream version is successfully published.

The upstream Docker image tag remains independent of the Home Assistant wrapper revision.

Do not manually update the version in `config.yaml`. The publishing workflow manages this automatically.

## Repository Structure

```text
.
├── .github/
│   └── workflows/
│       └── release.yml
├── apps/
│   ├── homebox/
│   ├── trek/
│   ├── mealie/
│   └── tracefinity/
├── scripts/
│   ├── create_app.py
│   └── release.py
├── requirements.txt
├── repository.yaml
└── README.md
```

Each application maintains its own configuration, Dockerfile, documentation, startup scripts and upstream release settings.

## Development

### Adding an Application

Install the Python dependencies:

```sh
python -m pip install -r requirements.txt
```

Run the application generator:

```sh
python scripts/create_app.py
```

Review the generated application files, make any necessary application-specific modifications, then commit and push the changes.

No additional GitHub Actions workflows or issue forms are required.

### Application Structure

A typical application directory contains:

```text
apps/example/
├── config.pending.yaml
├── upstream.json
├── Dockerfile
├── README.md
├── DOCS.md
├── CHANGELOG.md
├── translations/
│   └── en.yaml
└── Startup scripts
```

New applications use `config.pending.yaml` until their first successful publication. The publishing workflow then renames this file to `config.yaml`, making the application discoverable by Home Assistant.

### Upstream Configuration

Each application's `upstream.json` defines its upstream repository, Docker image and publishing requirements.

```json
{
  "repository": "owner/application",
  "image": "ghcr.io/owner/application",
  "tag_prefix": "",
  "port": 8080,
  "health_path": "/",
  "data_path": "/data",
  "health_timeout": 300,
  "revision": 0,
  "enabled": true
}
```

Application-specific settings may include:

| Setting | Description |
| --- | --- |
| `repository` | Upstream GitHub repository |
| `image` | Upstream Docker image |
| `tag_prefix` | Prefix used by upstream Docker image tags |
| `port` | Internal HTTP port used for testing |
| `health_path` | HTTP endpoint used for smoke testing |
| `data_path` | Persistent data mount location |
| `health_timeout` | Maximum startup test duration in seconds |
| `test_options` | Optional configuration overrides for testing |
| `revision` | Home Assistant wrapper revision |
| `enabled` | Enable or disable automated publishing |

### Application Requirements

The generator is designed primarily for single-container HTTP applications with stable GitHub releases and corresponding versioned Docker images.

Applications with specialised storage layouts, multiple containers, custom permissions, hardware requirements or Ingress support may require manual adaptation.

Before publishing an application, verify:

- Upstream licensing and redistribution requirements.
- Supported CPU architectures.
- Container entrypoint and startup behaviour.
- Configuration and environment variable mappings.
- Persistent storage paths and permissions.
- Authentication and security requirements.
- Network ports and potential conflicts.
- Backup, restore and migration behaviour.

### Publishing Wrapper Changes

Increment the application's revision when modifying:

- Dockerfiles.
- Startup scripts.
- Configuration options.
- Environment variable mappings.
- Storage layouts or permissions.
- Application-specific functionality.

Documentation-only changes generally do not require a new wrapper revision.

### GitHub Actions Setup

For forks or new repositories:

1. Enable GitHub Actions.
2. Enable read and write workflow permissions.
3. Ensure the workflow can push to the default branch.
4. Run the **Publish apps** workflow.
5. Make newly created GHCR packages public if required.
6. Rerun the workflow if anonymous registry validation fails.

The workflow can also be triggered manually from the GitHub Actions tab.

## Storage and Backups

Applications are designed to use Home Assistant-managed persistent storage and support application backups.

Persistent storage implementations vary between applications. Always verify backup and restore functionality before relying on an application for important data.

When migrating from another Home Assistant app or standalone Docker installation, retain the original installation and backups until the migration has been successfully verified.

## Testing and Reliability

Each published application is designed to pass automated container startup and HTTP smoke tests before being made available to Home Assistant.

These tests verify basic container operation but do not guarantee complete application functionality, data migration compatibility, backup integrity or hardware-specific features.

If GitHub release creation fails after the application version has been committed, the missing release may need to be created manually.

## Support

For issues related to the Home Assistant wrapper, configuration, installation, persistent storage or automated publishing, open an issue in this repository.

For issues related to the underlying application's functionality, refer to the respective upstream project.

## Acknowledgements

This repository packages existing open-source applications for use within Home Assistant.

All credit for the underlying applications belongs to their respective developers and contributors.

Cooperbilt Community Apps is an independent community project and is not affiliated with or officially endorsed by Home Assistant or the upstream application developers.
