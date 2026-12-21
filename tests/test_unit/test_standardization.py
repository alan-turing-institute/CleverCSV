# -*- coding: utf-8 -*-

"""
Unit tests for standardization.

Author: Gertjan van den Burg

"""

import io
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

import clevercsv

from clevercsv import standardization
from clevercsv.dialect import SimpleDialect
from clevercsv.exceptions import NoDetectionResult


class StandardizationTestCase(unittest.TestCase):
    def test_standardize_stream(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "in.csv"
            original = b"name;note\nAda;one,two\nBob;three\n"
            path.write_bytes(original)
            stream = io.StringIO(newline="")
            self.assertTrue(
                clevercsv.standardize(path, stream, encoding="utf-8")
            )
            self.assertEqual(
                stream.getvalue(),
                'name,note\r\nAda,"one,two"\r\nBob,three\r\n',
            )
            self.assertEqual(path.read_bytes(), original)

    def test_standardize_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "in.csv"
            out = Path(tmp) / "out.csv"
            path.write_bytes(b"a;b\n1;\xe9\n")
            self.assertTrue(
                clevercsv.standardize(
                    path,
                    out,
                    encoding="latin-1",
                    target_encoding="utf-8",
                    transpose=True,
                    num_chars=8,
                )
            )
            self.assertEqual(out.read_bytes(), b"a,1\r\nb,\xc3\xa9\r\n")

    def test_standardize_explicit_dialect(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "in.csv"
            path.write_bytes(b"a|b\n1|2\n")
            stream = io.StringIO(newline="")
            dialect = SimpleDialect(delimiter="|", quotechar="", escapechar="")
            with patch.object(
                standardization,
                "detect_dialect",
                side_effect=AssertionError("should not detect"),
            ):
                self.assertTrue(
                    clevercsv.standardize(
                        path, stream, dialect=dialect, encoding="utf-8"
                    )
                )
            self.assertEqual(stream.getvalue(), "a,b\r\n1,2\r\n")

    def test_standardize_transpose_ragged(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "in.csv"
            path.write_bytes(b"A;B;C\n1;2\n")
            stream = io.StringIO(newline="")
            self.assertTrue(
                clevercsv.standardize(
                    path, stream, encoding="utf-8", transpose=True
                )
            )
            self.assertEqual(stream.getvalue(), "A,1\r\nB,2\r\nC,\r\n")

    def test_standardize_in_place(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "in.csv"
            path.write_bytes(b"a;b\n1;2\n")
            self.assertTrue(clevercsv.standardize(path, in_place=True))
            self.assertEqual(path.read_bytes(), b"a,b\r\n1,2\r\n")
            self.assertFalse(clevercsv.standardize(path, in_place=True))

    def test_standardize_errors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "in.csv"
            original = b"a;b\n1;\xe9\n"
            path.write_bytes(original)
            with self.assertRaises(ValueError):
                clevercsv.standardize(path)
            with self.assertRaises(ValueError):
                clevercsv.standardize(path, path, in_place=True)
            with self.assertRaises(ValueError):
                clevercsv.standardize(path, path)
            with patch.object(
                standardization, "detect_dialect", return_value=None
            ):
                with self.assertRaises(NoDetectionResult):
                    clevercsv.standardize(
                        path, io.StringIO(newline=""), encoding="latin-1"
                    )
            with self.assertRaises(UnicodeEncodeError):
                clevercsv.standardize(
                    path,
                    in_place=True,
                    encoding="latin-1",
                    target_encoding="ascii",
                )
            self.assertEqual(path.read_bytes(), original)
            self.assertEqual(list(Path(tmp).iterdir()), [path])
