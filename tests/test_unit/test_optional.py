# -*- coding: utf-8 -*-

"""
Unit tests for optional dependency checks.
"""

import sys
import types
import unittest

from pathlib import Path
from unittest import mock

from packaging.requirements import Requirement

from clevercsv._optional import OPTIONAL_DEPENDENCIES
from clevercsv._optional import import_optional_dependency


class OptionalDependencyTestCase(unittest.TestCase):
    def test_pandas_min_version(self) -> None:
        old_pandas = types.ModuleType("pandas")
        setattr(old_pandas, "__version__", "0.24.1")
        with mock.patch("importlib.import_module", return_value=old_pandas):
            with self.assertRaisesRegex(ImportError, "1.0.0"):
                import_optional_dependency("pandas")

        ok_pandas = types.ModuleType("pandas")
        setattr(ok_pandas, "__version__", "1.0.0")
        with mock.patch("importlib.import_module", return_value=ok_pandas):
            self.assertIs(import_optional_dependency("pandas"), ok_pandas)

    def test_optional_dependencies_match_pyproject(self) -> None:
        if sys.version_info < (3, 11):
            return
        pyproject = Path(__file__).resolve().parents[2] / "pyproject.toml"
        if not pyproject.exists():
            return

        import tomllib

        with open(pyproject, "rb") as fp:
            data = tomllib.load(fp)

        expected = {}
        for spec in data["project"]["optional-dependencies"]["full"]:
            req = Requirement(spec)
            specs = list(req.specifier)
            self.assertEqual(len(specs), 1)
            self.assertEqual(specs[0].operator, ">=")
            expected[req.name] = specs[0].version

        actual = {
            dep.package_name: dep.min_version for dep in OPTIONAL_DEPENDENCIES
        }
        self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
