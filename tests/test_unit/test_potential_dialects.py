# -*- coding: utf-8 -*-

"""
Unit tests for the potential dialect selection.

Author: Gertjan van den Burg

"""

import time
import unittest

from clevercsv.potential_dialects import filter_urls
from clevercsv.potential_dialects import get_delimiters
from clevercsv.potential_dialects import get_quotechars
from clevercsv.potential_dialects import masked_by_quotechar


class PotentialDialectTestCase(unittest.TestCase):
    def test_masked_by_quotechar(self) -> None:
        self.assertTrue(masked_by_quotechar('A"B&C"A', '"', "", "&"))
        self.assertFalse(masked_by_quotechar('A"B&C"A&A', '"', "", "&"))
        self.assertFalse(masked_by_quotechar('A|"B&C"A', '"', "|", "&"))
        self.assertFalse(masked_by_quotechar('A"B"C', '"', "", ""))
        self.assertFalse(masked_by_quotechar('"a\\"b",c', '"', "\\", ","))
        self.assertFalse(masked_by_quotechar('"a\\\\",c', '"', "\\", ","))
        self.assertTrue(masked_by_quotechar('a\\x"b,c"', '"', "\\", ","))

    def test_filter_urls(self) -> None:
        data = "A,B\nwww.google.com,10\nhttps://gertjanvandenburg.com,25\n"
        exp = "A,B\nU,10\nU,25\n"
        self.assertEqual(exp, filter_urls(data))

    def test_filter_urls_no_catastrophic_backtracking(self) -> None:
        for payload in (
            "id,name\n1," + "a." * 6000 + "\n2,b,c\n",
            "a" * 20000 + "!",
            "http://" + "a." * 6000,
        ):
            t0 = time.perf_counter()
            out = filter_urls(payload)
            elapsed = time.perf_counter() - t0
            self.assertEqual(out, payload)
            self.assertLess(elapsed, 0.5)

    def test_get_quotechars(self) -> None:
        data = "A,B,'A',B\"D\"E"
        exp = set(['"', "'", ""])
        out = get_quotechars(data)
        self.assertEqual(out, exp)

    def test_get_delimiters(self) -> None:
        data = "A,B|CD,E;F\tD123£123€10.,0"
        exp = set([",", "|", ";", "\t", "€", "£", ""])
        out = get_delimiters(data, "UTF-8")
        self.assertEqual(out, exp)


if __name__ == "__main__":
    unittest.main()
