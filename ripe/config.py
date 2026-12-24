"""Environment-backed settings with safe local-first defaults."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


class ConfigurationError(ValueError):
    """Raised when an unsafe or invalid runtime configuration is supplied."""


def _env_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True, slots=True)
class Settings:
    host: str = "127.0.0.1"
    port: int = 8000
    data_file: Path = Path("data/projects.json")
    max_request_bytes: int = 1_048_576
    allow_remote: bool = False


def _load_dotenv(path: Path = Path(".env")) -> None:
    """Load simple KEY=VALUE entries without overriding process environment variables."""
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return
    except OSError as exc:
        raise ConfigurationError(f"Unable to read environment file: {exc}") from exc
    for line_number, raw_line in enumerate(lines, start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].lstrip()
        if "=" not in line:
            raise ConfigurationError(f"Invalid .env entry on line {line_number}.")
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if not key or not key.replace("_", "").isalnum() or key[0].isdigit():
            raise ConfigurationError(f"Invalid .env variable name on line {line_number}.")
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {"\"", "'"}:
            value = value[1:-1]
        os.environ.setdefault(key, value)


def load_settings() -> Settings:
    """Load and validate settings from .env and the process environment."""
    _load_dotenv()
    host = os.getenv("RIPE_HOST", "127.0.0.1").strip()
    if not host:
        raise ConfigurationError("RIPE_HOST cannot be empty.")

    try:
        port = int(os.getenv("RIPE_PORT", "8000"))
        max_request_bytes = int(os.getenv("RIPE_MAX_REQUEST_BYTES", "1048576"))
    except ValueError as exc:
        raise ConfigurationError("RIPE_PORT and RIPE_MAX_REQUEST_BYTES must be integers.") from exc

    if not 1 <= port <= 65535:
        raise ConfigurationError("RIPE_PORT must be between 1 and 65535.")
    if not 1024 <= max_request_bytes <= 10_485_760:
        raise ConfigurationError("RIPE_MAX_REQUEST_BYTES must be between 1024 and 10485760.")

    allow_remote = _env_bool("RIPE_ALLOW_REMOTE", False)
    loopback_hosts = {"127.0.0.1", "localhost", "::1"}
    if host not in loopback_hosts and not allow_remote:
        raise ConfigurationError(
            "Non-loopback binding is disabled. Set RIPE_ALLOW_REMOTE=1 only behind an authenticated trusted gateway."
        )

    data_file = Path(os.getenv("RIPE_DATA_FILE", "data/projects.json")).expanduser()
    return Settings(
        host=host,
        port=port,
        data_file=data_file,
        max_request_bytes=max_request_bytes,
        allow_remote=allow_remote,
    )
