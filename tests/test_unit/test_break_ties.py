# -*- coding: utf-8 -*-

"""
Unit tests for tie breaking.
"""

import itertools
import unittest

from clevercsv.break_ties import break_ties_three
from clevercsv.dialect import SimpleDialect


class BreakTiesTestCase(unittest.TestCase):
    def test_break_ties_three_quotechar_no_effect(self) -> None:
        data = "a,b\n1,2\n"
        d_none = SimpleDialect(",", "", "")
        d_dq = SimpleDialect(",", '"', "")
        d_sq = SimpleDialect(",", "'", "")
        for perm in itertools.permutations([d_none, d_dq, d_sq]):
            with self.subTest(perm=perm):
                self.assertEqual(break_ties_three(data, *perm), d_none)

    def test_break_ties_three_one_active_quotechar(self) -> None:
        data = '"a","b"\n"1","2"\n'
        d_none = SimpleDialect(",", "", "")
        d_dq = SimpleDialect(",", '"', "")
        d_sq = SimpleDialect(",", "'", "")
        for perm in itertools.permutations([d_none, d_dq, d_sq]):
            with self.subTest(perm=perm):
                self.assertEqual(break_ties_three(data, *perm), d_dq)

    def test_break_ties_three_two_active_quotechars(self) -> None:
        data = "\"a\",'b'\n\"1\",'2'\n"
        d_none = SimpleDialect(",", "", "")
        d_dq = SimpleDialect(",", '"', "")
        d_sq = SimpleDialect(",", "'", "")
        for perm in itertools.permutations([d_none, d_dq, d_sq]):
            with self.subTest(perm=perm):
                self.assertIsNone(break_ties_three(data, *perm))


if __name__ == "__main__":
    unittest.main()
