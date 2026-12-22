# -*- coding: utf-8 -*-

"""
Unit tests for tie breaking.
"""

import itertools
import unittest

from clevercsv.break_ties import break_ties_three
from clevercsv.break_ties import break_ties_two
from clevercsv.consistency import ConsistencyDetector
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

    def test_break_ties_two_quote_and_escape_with_self_escape(self) -> None:
        data = 'id\tname\tnote\n1\tAlice\t5\\" wide\n2\tBob\tpath\\\\dir\n3\tCarol\tok\n'
        d_no = SimpleDialect("\t", "", "")
        d_yes = SimpleDialect("\t", '"', "\\")
        self.assertEqual(break_ties_two(data, d_no, d_yes), d_yes)
        self.assertEqual(break_ties_two(data, d_yes, d_no), d_yes)
        self.assertEqual(ConsistencyDetector().detect(data), d_yes)

    def test_break_ties_two_quote_and_escape_with_quoted_cell(self) -> None:
        data = 'id\tsym\tnote\n1\t"!@#"\t5\\" wide\n2\tok\thello\n'
        d_no = SimpleDialect("\t", "", "")
        d_yes = SimpleDialect("\t", '"', "\\")
        self.assertEqual(break_ties_two(data, d_no, d_yes), d_yes)
        self.assertEqual(break_ties_two(data, d_yes, d_no), d_yes)
        self.assertEqual(ConsistencyDetector().detect(data), d_yes)

    def test_break_ties_two_quote_and_escape_no_diff(self) -> None:
        data = "a\tb\n1\t2\n"
        d_no = SimpleDialect("\t", "", "")
        d_yes = SimpleDialect("\t", '"', "\\")
        self.assertEqual(break_ties_two(data, d_no, d_yes), d_no)
        self.assertEqual(break_ties_two(data, d_yes, d_no), d_no)

    def test_break_ties_two_quote_and_escape_only_self_escape(self) -> None:
        data = "id\tpath\n1\ta\\\\b\n2\tc\n"
        d_no = SimpleDialect("\t", "", "")
        d_yes = SimpleDialect("\t", '"', "\\")
        self.assertIsNone(break_ties_two(data, d_no, d_yes))
        self.assertIsNone(break_ties_two(data, d_yes, d_no))


if __name__ == "__main__":
    unittest.main()
