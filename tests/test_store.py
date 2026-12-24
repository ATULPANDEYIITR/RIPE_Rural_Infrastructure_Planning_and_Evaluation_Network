from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from ripe.domain import validate_project
from ripe.store import DataStore, StorageError
from tests.helpers import PROJECT


class DataStoreTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path = Path(self.temp_dir.name) / "nested" / "projects.json"
        self.store = DataStore(self.path)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_initializes_and_crud_round_trip(self) -> None:
        self.assertEqual(self.store.list_projects(), [])
        created = self.store.add_project(validate_project(PROJECT))
        self.assertEqual(self.store.get_project(created["id"])["name"], PROJECT["name"])
        updated = self.store.update_project(created["id"], validate_project({"name": "Changed"}, existing=created))
        self.assertEqual(updated["name"], "Changed")
        self.assertTrue(self.store.delete_project(created["id"]))
        self.assertFalse(self.store.delete_project(created["id"]))

    def test_atomic_file_is_valid_json(self) -> None:
        self.store.add_project(validate_project(PROJECT))
        with self.path.open(encoding="utf-8") as stream:
            payload = json.load(stream)
        self.assertEqual(len(payload["projects"]), 1)
        self.assertFalse(list(self.path.parent.glob("*.tmp")))

    def test_corrupt_file_fails_clearly_without_resetting_data(self) -> None:
        self.path.write_text("{invalid", encoding="utf-8")
        with self.assertRaises(StorageError):
            self.store.list_projects()
        self.assertEqual(self.path.read_text(encoding="utf-8"), "{invalid")

    def test_rejects_invalid_project_records_without_resetting_store(self) -> None:
        self.path.write_text('{"schema_version": 1, "projects": [{"id": "bad"}]}', encoding="utf-8")
        with self.assertRaisesRegex(StorageError, "invalid project record"):
            self.store.list_projects()

    def test_missing_store_after_initialization_is_not_silently_reset(self) -> None:
        self.path.unlink()
        with self.assertRaisesRegex(StorageError, "disappeared"):
            self.store.list_projects()


if __name__ == "__main__":
    unittest.main()
