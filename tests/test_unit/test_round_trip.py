# -*- coding: utf-8 -*-

"""
Unit tests for round trips.

Author: Gertjan van den Burg

"""

import csv
import io
import tempfile
import unittest

from collections.abc import Iterable

from typing import Any

import clevercsv

from clevercsv.dialect import SimpleDialect


class RoundTripTestCase(unittest.TestCase):
    def _expected_rows(self, rows: Iterable[Iterable[Any]]) -> list[list[str]]:
        return [
            ["" if field is None else str(field) for field in row]
            for row in rows
        ]

    def _round_trip(
        self,
        rows: list[list[Any]],
        expect_serialized: str | None = None,
        **kwargs: Any,
    ) -> None:
        buf = io.StringIO(newline="")
        writer = clevercsv.writer(buf, **kwargs)
        writer.writerows(rows)
        serialized = buf.getvalue()
        if expect_serialized is not None:
            self.assertEqual(serialized, expect_serialized)
        buf.seek(0)
        reader = clevercsv.reader(buf, **kwargs)
        self.assertEqual(list(reader), self._expected_rows(rows))

    def _round_trip_row_vary_doublequote(
        self,
        fields: list[Any],
        expect: str | None = None,
        **kwargs: Any,
    ) -> None:
        for doublequote in (True, False):
            params: dict[str, Any] = dict(kwargs, doublequote=doublequote)
            with self.subTest(fields=fields, **params):
                buf = io.StringIO(newline="")
                writer = clevercsv.writer(buf, **params)
                writer.writerow(fields)
                if expect is not None:
                    self.assertEqual(
                        buf.getvalue(),
                        expect + writer.dialect.lineterminator,
                    )
                buf.seek(0)
                reader = clevercsv.reader(buf, **params)
                self.assertEqual(list(reader), self._expected_rows([fields]))

    def test_basic_round_trip(self) -> None:
        cases: list[list[list[Any]]] = [
            [["a", "b", "c"]],
            [["a", 1, 2.5, None]],
            [[""]],
            [["", "", ""]],
            [[]],
            [["a,b", "c", "d,e,f"]],
            [['a"b', '"', '""', '"quoted"']],
            [[" lead", "trail ", "  both  "]],
            [["line1\nline2", "a\r\nb", "c\rd"]],
            [
                ["h1", "h2", "h3"],
                ["v1", "v2,with,commas", 'v3 "with" quotes'],
                ["", "multi\nline", "end"],
            ],
        ]
        for rows in cases:
            with self.subTest(rows=rows):
                self._round_trip(rows)

    def test_tempfile_round_trip(self) -> None:
        rows: list[list[Any]] = [
            ["id", "text", "notes"],
            [1, "hello, world", 'she said "hi"'],
            [2, "line1\nline2", "line1\r\nline2"],
            [3, "", None],
        ]
        with tempfile.TemporaryFile(
            "w+", newline="", encoding="utf-8", prefix="ccsv_"
        ) as fp:
            writer = clevercsv.writer(fp)
            writer.writerows(rows)
            fp.seek(0)
            reader = clevercsv.reader(fp)
            self.assertEqual(list(reader), self._expected_rows(rows))

    def test_named_and_csv_dialects(self) -> None:
        rows: list[list[Any]] = [
            ["a,b", 'c"d', "e\tf"],
            ["1", "2", "3"],
            ["line1\nline2", "", "x"],
        ]
        dialects: list[Any] = [
            "excel",
            "excel-tab",
            "unix",
            csv.excel,
            csv.excel(),
            csv.excel_tab,
            csv.excel_tab(),
            csv.unix_dialect,
            csv.unix_dialect(),
            csv.get_dialect("excel"),
        ]
        for dialect in dialects:
            with self.subTest(dialect=dialect):
                self._round_trip(rows, dialect=dialect)

    def test_quoting_modes(self) -> None:
        rows: list[list[Any]] = [
            ["a", 1, "p,q"],
            ['a"b', "line1\nline2", "plain"],
            ["", 0, ""],
        ]
        for quoting in (
            clevercsv.QUOTE_MINIMAL,
            clevercsv.QUOTE_ALL,
            clevercsv.QUOTE_NONNUMERIC,
        ):
            with self.subTest(quoting=quoting):
                self._round_trip(rows, quoting=quoting)

        with self.subTest(quoting=clevercsv.QUOTE_NONE):
            self._round_trip(
                rows,
                quoting=clevercsv.QUOTE_NONE,
                escapechar="\\",
            )

    def test_escape_escapechar(self) -> None:
        dialect_qminimal: dict[str, Any] = dict(
            escapechar="/", quoting=clevercsv.QUOTE_MINIMAL
        )
        dialect_qnone: dict[str, Any] = dict(
            escapechar="/", quoting=clevercsv.QUOTE_NONE
        )
        dialect_qall: dict[str, Any] = dict(
            escapechar="/", quoting=clevercsv.QUOTE_ALL
        )

        cases: list[tuple[list[Any], str, str]] = [
            (["a/", 1], "a//,1", '"a//","1"'),
            (["a/b", 1], "a//b,1", '"a//b","1"'),
            (["/", 2], "//,2", '"//","2"'),
            (["a", 1, "p/q"], "a,1,p//q", '"a","1","p//q"'),
            (["//", "/a/"], "////,//a//", '"////","//a//"'),
        ]
        for fields, exp_none, exp_all in cases:
            self._round_trip_row_vary_doublequote(
                fields, None, **dialect_qminimal
            )
            self._round_trip_row_vary_doublequote(
                fields, exp_none, **dialect_qnone
            )
            self._round_trip_row_vary_doublequote(
                fields, exp_all, **dialect_qall
            )

    def test_escape_special_chars(self) -> None:
        rows: list[list[Any]] = [
            ["a,b", 'c"d', "e\\f"],
            ["a\\,b", 'c\\"d', "e\\\\f"],
            ['"', "\\", ","],
            ["a\nb", "c\\d", "e,f"],
        ]
        for doublequote in (True, False):
            for quoting in (
                clevercsv.QUOTE_MINIMAL,
                clevercsv.QUOTE_ALL,
                clevercsv.QUOTE_NONE,
            ):
                with self.subTest(doublequote=doublequote, quoting=quoting):
                    self._round_trip(
                        rows,
                        escapechar="\\",
                        doublequote=doublequote,
                        quoting=quoting,
                    )

    def test_simple_dialects(self) -> None:
        dialects_and_rows: list[tuple[SimpleDialect, list[list[Any]]]] = [
            (
                SimpleDialect(delimiter=",", quotechar='"', escapechar=""),
                [
                    ["a,b", 'c"d', "e\\f"],
                    ["line1\nline2", "", "plain"],
                ],
            ),
            (
                SimpleDialect(delimiter=";", quotechar="'", escapechar="\\"),
                [
                    ["a;b", "c'd", "e\\f"],
                    ["a\\;b", "c\\'d", "e\\\\f"],
                    ["line1\nline2", "'", "\\"],
                ],
            ),
            (
                SimpleDialect(delimiter="\t", quotechar='"', escapechar=""),
                [
                    ["a\tb", 'c"d', "e,f"],
                    ["line1\nline2", "", "tab\there"],
                ],
            ),
            (
                SimpleDialect(delimiter="|", quotechar='"', escapechar="/"),
                [
                    ["a|b", 'c"d', "e/f"],
                    ["a/|b", 'c/"d', "e//f"],
                ],
            ),
            (
                SimpleDialect(delimiter=",", quotechar="", escapechar="\\"),
                [
                    ['a"b', "p,q", "x\\y"],
                    ["line1\nline2", "line1\r\nline2", "plain"],
                    ["", "a\\,b", '""'],
                ],
            ),
            (
                SimpleDialect(delimiter=",", quotechar="", escapechar=""),
                [
                    ['a"b', "pq", "x\\y"],
                    ["1", "2", "3"],
                ],
            ),
        ]
        for dialect, rows in dialects_and_rows:
            with self.subTest(dialect=dialect):
                self._round_trip(rows, dialect=dialect)

    def test_lineterminators(self) -> None:
        rows: list[list[Any]] = [
            ["a", "b"],
            ["c\nd", "e\r\nf"],
            ["g\rh", "i"],
        ]
        for lineterminator in ("\n", "\r\n"):
            with self.subTest(lineterminator=lineterminator):
                self._round_trip(rows, lineterminator=lineterminator)

    def test_unicode_and_large_fields(self) -> None:
        big = ('abc,def"ghi\n' * 1000) + "end"
        rows: list[list[Any]] = [
            ["café", "naïve", "日本語", "🎉,🎊"],
            [big, "short", 'quote "é" here'],
        ]
        self._round_trip(rows)
        self._round_trip(
            rows,
            dialect=SimpleDialect(
                delimiter=";", quotechar="'", escapechar="\\"
            ),
        )

    def test_dict_round_trip(self) -> None:
        fieldnames = ["name", "bio, notes", 'quote"col']
        records: list[dict[str, Any]] = [
            {
                "name": "Alice",
                "bio, notes": "Hello, world\nLine 2",
                'quote"col': 'She said "hi"',
            },
            {
                "name": "Bob",
                "bio, notes": "",
                'quote"col': "plain",
            },
        ]
        for dialect in (
            "excel",
            SimpleDialect(delimiter=";", quotechar="'", escapechar="\\"),
        ):
            with self.subTest(dialect=dialect):
                buf = io.StringIO(newline="")
                writer = clevercsv.DictWriter(
                    buf, fieldnames=fieldnames, dialect=dialect
                )
                writer.writeheader()
                writer.writerows(records)
                buf.seek(0)
                reader = clevercsv.DictReader(buf, dialect=dialect)
                self.assertEqual(reader.fieldnames, fieldnames)
                self.assertEqual(
                    [dict(row) for row in reader],
                    records,
                )

    def test_idempotence(self) -> None:
        rows: list[list[Any]] = [
            ["a,b", 'c"d', "e\\f"],
            ["line1\nline2", "", "plain"],
            ['"', "\\", ","],
        ]
        dialects: list[Any] = [
            "excel",
            SimpleDialect(delimiter=";", quotechar='"', escapechar="\\"),
            SimpleDialect(delimiter=",", quotechar="", escapechar="\\"),
        ]
        for dialect in dialects:
            with self.subTest(dialect=dialect):
                buf1 = io.StringIO(newline="")
                clevercsv.writer(buf1, dialect=dialect).writerows(rows)
                first_text = buf1.getvalue()

                buf1.seek(0)
                first_rows = list(clevercsv.reader(buf1, dialect=dialect))
                self.assertEqual(first_rows, rows)

                buf2 = io.StringIO(newline="")
                clevercsv.writer(buf2, dialect=dialect).writerows(first_rows)
                second_text = buf2.getvalue()

                self.assertEqual(second_text, first_text)
                buf2.seek(0)
                second_rows = list(clevercsv.reader(buf2, dialect=dialect))
                self.assertEqual(second_rows, rows)

    def test_write_detect_read_round_trip(self) -> None:
        rows: list[list[str]] = [
            ["id", "name", "city", "score"],
            ["1", "Alice", "New York", "95.5"],
            ["2", "Bob, Jr.", "Los Angeles", "88.0"],
            ["3", 'Charlie "C"', "Chicago", "91.2"],
            ["4", "Dana", "San Francisco", "79.8"],
            ["5", "Eve", "Boston", "100.0"],
        ]
        dialects = [
            SimpleDialect(delimiter=",", quotechar='"', escapechar=""),
            SimpleDialect(delimiter=";", quotechar="'", escapechar=""),
            SimpleDialect(delimiter="\t", quotechar='"', escapechar=""),
            SimpleDialect(delimiter="|", quotechar='"', escapechar=""),
        ]
        for dialect in dialects:
            with self.subTest(dialect=dialect):
                buf = io.StringIO(newline="")
                clevercsv.writer(buf, dialect=dialect).writerows(rows)
                data = buf.getvalue()

                detected = clevercsv.Detector().detect(data)
                self.assertIsNotNone(detected)
                assert detected is not None

                buf.seek(0)
                parsed = list(clevercsv.reader(buf, dialect=detected))
                self.assertEqual(parsed, rows)


if __name__ == "__main__":
    unittest.main()
