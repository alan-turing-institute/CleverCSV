# -*- coding: utf-8 -*-

"""
Unit tests for SimpleDialect.
"""

import unittest

from clevercsv.dialect import SimpleDialect


class SimpleDialectTestCase(unittest.TestCase):
    def test_ordering(self) -> None:
        comma = SimpleDialect(",", "", "")
        semi = SimpleDialect(";", "", "")
        tab = SimpleDialect("\t", "", "")
        self.assertLess(comma, semi)
        self.assertLess(semi, tab)
        self.assertLess(comma, tab)

    def test_comparison_with_other_types(self) -> None:
        dialect = SimpleDialect(",", "", "")
        self.assertFalse(dialect == 1)
        self.assertTrue(dialect != 1)
        with self.assertRaises(TypeError):
            _ = dialect < 1
        with self.assertRaises(TypeError):
            _ = dialect <= 1
        with self.assertRaises(TypeError):
            _ = dialect > 1
        with self.assertRaises(TypeError):
            _ = dialect >= 1


if __name__ == "__main__":
    unittest.main()
