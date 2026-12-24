"""Run the RIPE local-first planning and evaluation web application."""

from __future__ import annotations

import argparse
import sys

from ripe.config import ConfigurationError, load_settings
from ripe.demo_data import seed_demo_data
from ripe.http import create_server
from ripe.store import DataStore, StorageError


def main() -> int:
    parser = argparse.ArgumentParser(description="RIPE rural infrastructure planning and evaluation workspace")
    parser.add_argument("--seed-demo", action="store_true", help="add clearly labelled sample projects when the data store is empty")
    args = parser.parse_args()

    try:
        settings = load_settings()
        store = DataStore(settings.data_file)
        if args.seed_demo:
            added = seed_demo_data(store)
            print(f"Added {added} illustrative demo project(s). Existing data was not changed.")
        server = create_server(settings.host, settings.port, store, settings.max_request_bytes)
    except (ConfigurationError, StorageError, OSError) as exc:
        print(f"RIPE startup failed: {exc}", file=sys.stderr)
        return 1

    print(f"RIPE {__import__('ripe').__version__} is available at http://{settings.host}:{server.server_port}")
    print(f"Data file: {settings.data_file.resolve()}")
    if settings.host not in {"127.0.0.1", "localhost", "::1"}:
        print("WARNING: remote binding is enabled. Put RIPE behind an authenticated trusted gateway before exposing it.", file=sys.stderr)
    try:
        server.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        print("\nStopping RIPE...")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
