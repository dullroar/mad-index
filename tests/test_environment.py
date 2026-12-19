"""Check the prototype environment and dependency policy."""

import importlib
from pathlib import Path
import sys
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


class EnvironmentTests(unittest.TestCase):
    def test_package_imports(self):
        self.assertEqual(importlib.import_module("mad_index").__name__, "mad_index")

    def test_python_and_lock_match_project(self):
        project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
        self.assertEqual(project["requires-python"], ">=3.12,<3.15")
        self.assertGreaterEqual(sys.version_info[:2], (3, 12))
        self.assertLess(sys.version_info[:2], (3, 15))
        self.assertEqual((ROOT / ".python-version").read_text().strip(), "3.12.8")
        self.assertEqual(project["dependencies"], [])
        lines = (ROOT / "requirements.lock").read_text().splitlines()
        self.assertFalse([line for line in lines if line.strip() and not line.lstrip().startswith("#")])
