# Deployment and operations

## Local run

1. Install Python 3.11 or newer.
2. Copy .env.example to .env and adjust the local port or data path if needed.
3. Run python server.py from the repository root.
4. Open http://127.0.0.1:8000.

For an illustrative portfolio, use python server.py --seed-demo. It seeds only an empty store and never overwrites existing records. Demo values are not real survey or project data.

## Container run

Install Docker Engine and the Compose plugin, then run:

    docker compose up --build -d
    docker compose ps

Open http://127.0.0.1:8000. Compose publishes the service only on host loopback and stores data in the named ripe-data volume. To stop it, run docker compose down; the named data volume is retained. Do not run docker compose down -v unless intentionally deleting the stored data.

## Configuration

| Variable | Default | Meaning |
|---|---|---|
| RIPE_HOST | 127.0.0.1 | Listen address |
| RIPE_PORT | 8000 | TCP port, 1–65535 |
| RIPE_DATA_FILE | data/projects.json | JSON data file |
| RIPE_MAX_REQUEST_BYTES | 1048576 | Request body limit, 1 KiB–10 MiB |
| RIPE_ALLOW_REMOTE | 0 | Explicit opt-in for non-loopback binding |

The application reads simple KEY=VALUE lines from .env without overriding existing process environment variables. Shell or container environment values take precedence.

## Backups and restore

Stop writes before copying the data file or create a filesystem-consistent snapshot of the Docker volume. Store backups outside the repository with access controls. To restore, stop the service and replace the configured JSON file with a verified backup. RIPE fails visibly on malformed or unsupported data instead of silently resetting it.

## Deployment boundary

RIPE 1.0 is a local single-user tool with no login, authorization, audit trail, tenant isolation, or encryption-at-rest layer. The Docker image enables container-interface binding, but Compose maps the service to host loopback. Any broader network deployment must add TLS, authentication, authorization, network restrictions, operational monitoring, and a security review before enabling remote access. No public URL is provisioned by this repository.
