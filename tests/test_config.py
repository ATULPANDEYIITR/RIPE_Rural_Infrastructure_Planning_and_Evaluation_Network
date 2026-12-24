from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ripe.config import ConfigurationError, load_settings


class SettingsTests(unittest.TestCase):
    def test_local_defaults_are_safe(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            settings = load_settings()
        self.assertEqual(settings.host, "127.0.0.1")
        self.assertEqual(settings.port, 8000)
        self.assertFalse(settings.allow_remote)

    def test_dotenv_is_loaded_without_overriding_environment(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            env_file = Path(directory) / ".env"
            env_file.write_text("RIPE_PORT=8123\nRIPE_HOST=127.0.0.1\n", encoding="utf-8")
            old_cwd = Path.cwd()
            try:
                os.chdir(directory)
                with patch.dict(os.environ, {"RIPE_PORT": "8124"}, clear=True):
                    settings = load_settings()
            finally:
                os.chdir(old_cwd)
        self.assertEqual(settings.port, 8124)

    def test_remote_binding_requires_explicit_opt_in(self) -> None:
        with patch.dict(os.environ, {"RIPE_HOST": "0.0.0.0"}, clear=True):
            with self.assertRaises(ConfigurationError):
                load_settings()
        with patch.dict(os.environ, {"RIPE_HOST": "0.0.0.0", "RIPE_ALLOW_REMOTE": "1"}, clear=True):
            self.assertTrue(load_settings().allow_remote)

    def test_rejects_invalid_ports_and_limits(self) -> None:
        for values in ({"RIPE_PORT": "0"}, {"RIPE_PORT": "oops"}, {"RIPE_MAX_REQUEST_BYTES": "10"}):
            with self.subTest(values=values), patch.dict(os.environ, values, clear=True):
                with self.assertRaises(ConfigurationError):
                    load_settings()


if __name__ == "__main__":
    unittest.main()
