"""Small JSON repository with atomic writes for a single-user local deployment."""

from __future__ import annotations

import json
import os
import tempfile
import threading
from pathlib import Path
from typing import Any

from .domain import ValidationError, validate_project


class StorageError(RuntimeError):
    """Raised when the on-disk project store cannot be read or written safely."""


class DataStore:
    def __init__(self, path: Path | str) -> None:
        self.path = Path(path)
        self._lock = threading.RLock()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self._write({"schema_version": 1, "projects": []})

    def _read(self) -> dict[str, Any]:
        try:
            with self.path.open("r", encoding="utf-8") as stream:
                data = json.load(stream)
        except FileNotFoundError as exc:
            raise StorageError("Project data file disappeared after initialization; restore it from a backup.") from exc
        except (OSError, json.JSONDecodeError) as exc:
            raise StorageError(f"Unable to read project data: {exc}") from exc
        if (
            not isinstance(data, dict)
            or type(data.get("schema_version")) is not int
            or data.get("schema_version") != 1
            or not isinstance(data.get("projects"), list)
        ):
            raise StorageError("Project data file has an unsupported or invalid format.")
        seen_ids: set[str] = set()
        for record in data["projects"]:
            if not isinstance(record, dict):
                raise StorageError("Project data file contains a record that is not a JSON object.")
            try:
                normalized = validate_project(record, existing=record)
            except (ValidationError, TypeError, ValueError) as exc:
                raise StorageError(f"Project data file contains an invalid project record: {exc}") from exc
            project_id = normalized["id"]
            if not isinstance(project_id, str) or not project_id or project_id in seen_ids:
                raise StorageError("Project data file contains a missing or duplicate project identifier.")
            seen_ids.add(project_id)
        return data

    def _write(self, data: dict[str, Any]) -> None:
        temporary_name: str | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=self.path.parent,
                prefix=f".{self.path.name}.", suffix=".tmp", delete=False,
            ) as stream:
                temporary_name = stream.name
                json.dump(data, stream, ensure_ascii=False, indent=2, allow_nan=False)
                stream.write("\n")
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary_name, self.path)
            temporary_name = None
        except (OSError, TypeError, ValueError) as exc:
            raise StorageError(f"Unable to write project data: {exc}") from exc
        finally:
            if temporary_name:
                try:
                    os.unlink(temporary_name)
                except OSError:
                    pass

    def list_projects(self) -> list[dict[str, Any]]:
        with self._lock:
            return list(self._read()["projects"])

    def get_project(self, project_id: str) -> dict[str, Any] | None:
        with self._lock:
            return next((p for p in self._read()["projects"] if p["id"] == project_id), None)

    def add_project(self, project: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            data = self._read()
            if any(p["id"] == project["id"] for p in data["projects"]):
                raise StorageError("A project with this identifier already exists.")
            data["projects"].append(project)
            self._write(data)
            return project

    def update_project(self, project_id: str, project: dict[str, Any]) -> dict[str, Any] | None:
        with self._lock:
            data = self._read()
            for index, current in enumerate(data["projects"]):
                if current["id"] == project_id:
                    updated = {**project, "id": project_id, "created_at": current["created_at"]}
                    data["projects"][index] = updated
                    self._write(data)
                    return updated
            return None

    def delete_project(self, project_id: str) -> bool:
        with self._lock:
            data = self._read()
            remaining = [p for p in data["projects"] if p["id"] != project_id]
            if len(remaining) == len(data["projects"]):
                return False
            data["projects"] = remaining
            self._write(data)
            return True
