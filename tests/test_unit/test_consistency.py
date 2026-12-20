# -*- coding: utf-8 -*-

"""
Unit test for consistency score

Author: G.J.J. van den Burg

"""

import unittest

from unittest import mock

from clevercsv import field_size_limit
from clevercsv.consistency import ConsistencyDetector
from clevercsv.consistency import ConsistencyScore
from clevercsv.dialect import SimpleDialect


class ConsistencyTestCase(unittest.TestCase):
    def test_get_best_set_1(self) -> None:
        scores = {
            SimpleDialect(",", None, None): ConsistencyScore(P=1, T=1, Q=1),
            SimpleDialect(";", None, None): ConsistencyScore(
                P=1, T=None, Q=None
            ),
            SimpleDialect("|", None, None): ConsistencyScore(P=2, T=1, Q=2),
        }
        H = ConsistencyDetector.get_best_dialects(scores)
        self.assertEqual(H, [SimpleDialect("|", None, None)])

    def test_detect_restores_field_size_limit_on_error(self) -> None:
        detector = ConsistencyDetector()
        original_limit = field_size_limit()
        with mock.patch.object(
            detector,
            "compute_consistency_scores",
            side_effect=RuntimeError("boom"),
        ):
            with self.assertRaises(RuntimeError):
                detector.detect("a,b\n1,2\n")
        self.assertEqual(field_size_limit(), original_limit)
