from __future__ import annotations

import json
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from ripe.http import create_server
from ripe.store import DataStore
from tests.helpers import PROJECT


class HttpIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.temp_dir = tempfile.TemporaryDirectory()
        cls.store = DataStore(Path(cls.temp_dir.name) / "projects.json")
        cls.server = create_server("127.0.0.1", 0, cls.store, max_request_bytes=2048)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)
        cls.temp_dir.cleanup()

    def setUp(self) -> None:
        for project in self.store.list_projects():
            self.store.delete_project(project["id"])

    def request(self, path: str, method: str = "GET", payload: dict | None = None):
        body = json.dumps(payload).encode("utf-8") if payload is not None else None
        request = Request(
            self.base_url + path, data=body, method=method,
            headers={"Content-Type": "application/json"} if body is not None else {},
        )
        return urlopen(request, timeout=3)

    def test_health_and_security_headers(self) -> None:
        response = self.request("/api/health")
        payload = json.loads(response.read())
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(response.headers["X-Content-Type-Options"], "nosniff")
        self.assertIn("frame-ancestors 'none'", response.headers["Content-Security-Policy"])

    def test_static_dashboard_is_served(self) -> None:
        response = self.request("/")
        self.assertIn("RIPE", response.read().decode("utf-8"))
        self.assertIn("text/html", response.headers["Content-Type"])

    def test_project_create_update_and_delete(self) -> None:
        created_response = self.request("/api/projects", "POST", PROJECT)
        self.assertEqual(created_response.status, 201)
        created = json.loads(created_response.read())
        project_id = created["id"]
        self.assertEqual(created["priority"]["score"], 88.0)
        updated_response = self.request("/api/projects/" + project_id, "PUT", {**PROJECT, "name": "Updated village water"})
        updated = json.loads(updated_response.read())
        self.assertEqual(updated["name"], "Updated village water")
        deleted_response = self.request("/api/projects/" + project_id, "DELETE")
        self.assertTrue(json.loads(deleted_response.read())["deleted"])

    def test_validation_and_missing_project_errors(self) -> None:
        with self.assertRaises(HTTPError) as caught:
            self.request("/api/projects", "POST", {**PROJECT, "urgency": 9})
        self.assertEqual(caught.exception.code, 422)
        payload = json.loads(caught.exception.read())
        self.assertEqual(payload["error"]["code"], "validation_error")
        with self.assertRaises(HTTPError) as missing:
            self.request("/api/projects/not-a-project")
        self.assertEqual(missing.exception.code, 404)

    def test_budget_scenario_endpoint(self) -> None:
        self.request("/api/projects", "POST", PROJECT).read()
        response = self.request("/api/scenarios", "POST", {"budget": 3000000})
        result = json.loads(response.read())
        self.assertEqual(result["selected_count"], 1)
        self.assertLessEqual(result["committed"], result["budget"])

    def test_regional_coverage_endpoint_aggregates_projects(self) -> None:
        self.request("/api/projects", "POST", PROJECT).read()
        self.request(
            "/api/projects",
            "POST",
            {**PROJECT, "name": "Village road improvement", "district": "Another district", "estimated_cost": 1_500_000},
        ).read()

        response = self.request("/api/analytics/regions")
        result = json.loads(response.read())

        self.assertEqual(result["state_count"], 1)
        self.assertEqual(result["district_count"], 2)
        self.assertEqual(result["project_count"], 2)
        self.assertEqual(result["total_investment"], 4_000_000)
        self.assertEqual(result["largest_district_share_percent"], 62.5)
        self.assertIn("not a geographic map", result["notice"])

    def test_lifecycle_analytics_endpoint_and_horizon_validation(self) -> None:
        self.request("/api/projects", "POST", PROJECT).read()

        default_result = json.loads(self.request("/api/analytics/lifecycle").read())
        extended_result = json.loads(self.request("/api/analytics/lifecycle?years=10").read())

        self.assertEqual(default_result["horizon_years"], 5)
        self.assertEqual(default_result["capital_cost_total"], 2_500_000)
        self.assertEqual(default_result["annual_operating_cost_total"], 85_000)
        self.assertEqual(default_result["operating_cost_over_horizon"], 425_000)
        self.assertEqual(default_result["lifecycle_cost_total"], 2_925_000)
        self.assertEqual(extended_result["horizon_years"], 10)
        self.assertEqual(extended_result["lifecycle_cost_total"], 3_350_000)

        with self.assertRaises(HTTPError) as invalid:
            self.request("/api/analytics/lifecycle?years=51")
        self.assertEqual(invalid.exception.code, 400)
        self.assertEqual(json.loads(invalid.exception.read())["error"]["code"], "invalid_request")

    def test_rejects_oversized_request(self) -> None:
        with self.assertRaises(HTTPError) as caught:
            self.request("/api/projects", "POST", {**PROJECT, "description": "x" * 3000})
        self.assertEqual(caught.exception.code, 413)


if __name__ == "__main__":
    unittest.main()
