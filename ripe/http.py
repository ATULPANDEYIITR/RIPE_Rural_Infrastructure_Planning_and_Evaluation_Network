"""Dependency-free HTTP API and static asset server."""

from __future__ import annotations

import json
import mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, unquote, urlsplit

from . import __version__
from .analytics import regional_coverage
from .lifecycle import lifecycle_cost_summary
from .domain import (
    CATEGORIES, SCORE_LABELS, SCORE_WEIGHTS, STATUSES, ValidationError,
    build_budget_scenario, dashboard_metrics, enrich_project, validate_budget, validate_project,
)
from .store import DataStore, StorageError


WEB_ROOT = Path(__file__).resolve().parent.parent / "web"
STATIC_FILES = {
    "/": WEB_ROOT / "index.html",
    "/index.html": WEB_ROOT / "index.html",
    "/assets/app.css": WEB_ROOT / "assets" / "app.css",
    "/assets/app.js": WEB_ROOT / "assets" / "app.js",
    "/favicon.svg": WEB_ROOT / "favicon.svg",
}


class RIPEHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def make_handler(store: DataStore, max_request_bytes: int = 1_048_576) -> type[BaseHTTPRequestHandler]:
    class RIPEHandler(BaseHTTPRequestHandler):
        server_version = "RIPE/1.0"
        sys_version = ""

        def end_headers(self) -> None:
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
            self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; script-src 'self'; style-src 'self'; style-src-attr 'unsafe-inline'; img-src 'self' data:; "
                "connect-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'; form-action 'self'",
            )
            super().end_headers()

        def _json(self, status: int, payload: Any) -> None:
            body = json.dumps(payload, ensure_ascii=False, allow_nan=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _error(self, status: int, code: str, message: str) -> None:
            self._json(status, {"error": {"code": code, "message": message}})

        def _body(self) -> dict[str, Any]:
            content_type = self.headers.get("Content-Type", "").split(";", 1)[0].strip().lower()
            if content_type != "application/json":
                raise ValueError("Content-Type must be application/json.")
            try:
                length = int(self.headers.get("Content-Length", "-1"))
            except ValueError as exc:
                raise ValueError("Content-Length must be a valid integer.") from exc
            if length < 0:
                raise ValueError("Content-Length is required.")
            if length > max_request_bytes:
                raise OverflowError("Request body is too large.")
            raw = self.rfile.read(length)
            try:
                payload = json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise ValueError("Request body must contain valid UTF-8 JSON.") from exc
            if not isinstance(payload, dict):
                raise ValueError("Request body must be a JSON object.")
            return payload

        def _send_static(self, path: str) -> None:
            file_path = STATIC_FILES.get(path)
            if file_path is None or not file_path.is_file():
                self._error(404, "not_found", "The requested resource was not found.")
                return
            content = file_path.read_bytes()
            content_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
            if content_type.startswith("text/") or content_type in {"application/javascript", "image/svg+xml"}:
                content_type += "; charset=utf-8"
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(content)))
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            self.wfile.write(content)

        def do_GET(self) -> None:  # noqa: N802 - stdlib handler naming
            path = unquote(urlsplit(self.path).path)
            try:
                if path.startswith("/api/"):
                    if path == "/api/health":
                        self._json(200, {"status": "ok", "version": __version__})
                    elif path == "/api/methodology":
                        self._json(200, {
                            "criteria": [
                                {"key": key, "label": SCORE_LABELS[key], "weight": weight, "weight_percent": int(weight * 100)}
                                for key, weight in SCORE_WEIGHTS.items()
                            ],
                            "scale": "Each criterion is rated from 1 (low) to 5 (high); weighted ratings are normalized to 0–100.",
                            "notice": "Scores support structured discussion. They are not engineering certification or an approval decision.",
                        })
                    elif path == "/api/projects":
                        projects = [enrich_project(p) for p in store.list_projects()]
                        projects.sort(key=lambda p: (-p["priority"]["score"], p["name"].casefold()))
                        self._json(200, {"projects": projects, "categories": CATEGORIES, "statuses": STATUSES})
                    elif path == "/api/dashboard":
                        self._json(200, dashboard_metrics(store.list_projects()))
                    elif path == "/api/analytics/regions":
                        self._json(200, regional_coverage(store.list_projects()))
                    elif path == "/api/analytics/lifecycle":
                        years_values = parse_qs(urlsplit(self.path).query, keep_blank_values=True).get("years", ["5"])
                        if len(years_values) != 1:
                            self._error(400, "invalid_request", "Specify the lifecycle horizon once.")
                            return
                        try:
                            horizon_years = int(years_values[0])
                            summary = lifecycle_cost_summary(store.list_projects(), horizon_years=horizon_years)
                        except ValueError as exc:
                            self._error(400, "invalid_request", str(exc))
                        else:
                            self._json(200, summary)
                    elif path.startswith("/api/projects/"):
                        project_id = path.removeprefix("/api/projects/")
                        if not project_id or "/" in project_id:
                            self._error(404, "not_found", "Project not found.")
                            return
                        project = store.get_project(project_id)
                        if project is None:
                            self._error(404, "not_found", "Project not found.")
                        else:
                            self._json(200, enrich_project(project))
                    else:
                        self._error(404, "not_found", "API route not found.")
                else:
                    self._send_static(path)
            except StorageError as exc:
                self._error(500, "storage_error", str(exc))

        def do_POST(self) -> None:  # noqa: N802
            path = unquote(urlsplit(self.path).path)
            try:
                payload = self._body()
                if path == "/api/projects":
                    project = validate_project(payload)
                    store.add_project(project)
                    self._json(201, enrich_project(project))
                elif path == "/api/scenarios":
                    budget = validate_budget(payload.get("budget"))
                    self._json(200, build_budget_scenario(store.list_projects(), budget))
                else:
                    self._error(404, "not_found", "API route not found.")
            except OverflowError as exc:
                self._error(413, "payload_too_large", str(exc))
            except ValidationError as exc:
                self._error(422, "validation_error", str(exc))
            except ValueError as exc:
                self._error(400, "invalid_request", str(exc))
            except StorageError as exc:
                self._error(500, "storage_error", str(exc))

        def do_PUT(self) -> None:  # noqa: N802
            path = unquote(urlsplit(self.path).path)
            if not path.startswith("/api/projects/") or not path.removeprefix("/api/projects/") or "/" in path.removeprefix("/api/projects/"):
                self._error(404, "not_found", "API route not found.")
                return
            project_id = path.removeprefix("/api/projects/")
            try:
                payload = self._body()
                current = store.get_project(project_id)
                if current is None:
                    self._error(404, "not_found", "Project not found.")
                    return
                updated = validate_project(payload, existing=current)
                saved = store.update_project(project_id, updated)
                if saved is None:
                    self._error(404, "not_found", "Project not found.")
                else:
                    self._json(200, enrich_project(saved))
            except OverflowError as exc:
                self._error(413, "payload_too_large", str(exc))
            except ValidationError as exc:
                self._error(422, "validation_error", str(exc))
            except ValueError as exc:
                self._error(400, "invalid_request", str(exc))
            except StorageError as exc:
                self._error(500, "storage_error", str(exc))

        def do_DELETE(self) -> None:  # noqa: N802
            path = unquote(urlsplit(self.path).path)
            prefix = "/api/projects/"
            project_id = path.removeprefix(prefix) if path.startswith(prefix) else ""
            if not project_id or "/" in project_id:
                self._error(404, "not_found", "API route not found.")
                return
            try:
                if not store.delete_project(project_id):
                    self._error(404, "not_found", "Project not found.")
                else:
                    self._json(200, {"deleted": True, "id": project_id})
            except StorageError as exc:
                self._error(500, "storage_error", str(exc))

        def log_message(self, format_string: str, *args: Any) -> None:
            # Keep useful request logs without leaking request bodies or headers.
            super().log_message(format_string, *args)

    return RIPEHandler


def create_server(host: str, port: int, store: DataStore, max_request_bytes: int = 1_048_576) -> RIPEHTTPServer:
    return RIPEHTTPServer((host, port), make_handler(store, max_request_bytes=max_request_bytes))
