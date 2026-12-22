# -*- coding: utf-8 -*-

"""
Unit tests for the dialect detection.

Author: Gertjan van den Burg

"""

import unittest

from clevercsv.detect import DetectionMethod
from clevercsv.detect import Detector
from clevercsv.dialect import SimpleDialect


class DetectorTestCase(unittest.TestCase):
    # Initially we copy the results from CPython test suite.

    sample1 = """\
Harry's, Arlington Heights, IL, 2/1/03, Kimi Hayes
Shark City, Glendale Heights, IL, 12/28/02, Prezence
Tommy's Place, Blue Island, IL, 12/28/02, Blue Sunday/White Crow
Stonecutters Seafood and Chop House, Lemont, IL, 12/19/02, Week Back
"""
    sample2 = """\
'Harry''s':'Arlington Heights':'IL':'2/1/03':'Kimi Hayes'
'Shark City':'Glendale Heights':'IL':'12/28/02':'Prezence'
'Tommy''s Place':'Blue Island':'IL':'12/28/02':'Blue Sunday/White Crow'
'Stonecutters ''Seafood'' and Chop House':'Lemont':'IL':'12/19/02':'Week Back'
"""
    header1 = """\
"venue","city","state","date","performers"
"""
    sample3 = """\
05/05/03?05/05/03?05/05/03?05/05/03?05/05/03?05/05/03
05/05/03?05/05/03?05/05/03?05/05/03?05/05/03?05/05/03
05/05/03?05/05/03?05/05/03?05/05/03?05/05/03?05/05/03
"""

    sample4 = """\
2147483648;43.0e12;17;abc;def
147483648;43.0e2;17;abc;def
47483648;43.0;170;abc;def
"""

    sample5 = "aaa\tbbb\r\nAAA\t\r\nBBB\t\r\n"
    sample6 = "a|b|c\r\nd|e|f\r\n"
    sample7 = "'a'|'b'|'c'\r\n'd'|e|f\r\n"

    header2 = """\
"venue"+"city"+"state"+"date"+"performers"
"""
    sample8 = """\
Harry's+ Arlington Heights+ IL+ 2/1/03+ Kimi Hayes
Shark City+ Glendale Heights+ IL+ 12/28/02+ Prezence
Tommy's Place+ Blue Island+ IL+ 12/28/02+ Blue Sunday/White Crow
Stonecutters Seafood and Chop House+ Lemont+ IL+ 12/19/02+ Week Back
"""
    # adapted to be not broken
    sample9 = """\
'Harry''s'+ 'Arlington Heights'+ 'IL'+ '2/1/03'+ 'Kimi Hayes'
'Shark City'+ 'Glendale Heights'+' IL'+ '12/28/02'+ 'Prezence'
'Tommy''s Place'+ 'Blue Island'+ 'IL'+ '12/28/02'+ 'Blue Sunday/White Crow'
'Stonecutters ''Seafood'' and Chop House'+ 'Lemont'+ 'IL'+ '12/19/02'+ 'Week Back'
"""

    sample10 = """\
bytearray(b'fake data'),20:53:06,2019-09-01T19:28:21
bytearray(b'fake data'),19:33:15,2005-02-15T19:10:31
bytearray(b'fake data'),10:43:05,1992-10-12T14:49:24
bytearray(b'fake data'),10:36:49,1999-07-18T17:27:55
bytearray(b'fake data'),03:33:35,1982-04-24T17:38:45
bytearray(b'fake data'),14:49:47,1983-01-05T22:17:42
bytearray(b'fake data'),10:35:30,2006-10-27T02:30:45
"""

    sample11 = """\
"{""fake"": ""json"", ""fake2"":""json2""}",13:31:38,06:00:04+01:00
"{""fake"": ""json"", ""fake2"":""json2""}",22:13:29,14:20:11+02:00
"{""fake"": ""json"", ""fake2"":""json2""}",04:37:27,22:04:28+03:00
"{""fake"": ""json"", ""fake2"":""json2""}",04:25:28,23:12:53+01:00
"{""fake"": ""json"", ""fake2"":""json2""}",21:04:15,08:23:58+02:00
"{""fake"": ""json"", ""fake2"":""json2""}",10:37:03,11:06:42+05:30
"{""fake"": ""json"", ""fake2"":""json2""}",10:17:24,23:38:47+06:00
"{""fake"": ""json"", ""fake2"":""json2""}",00:02:51,20:04:45-06:00
"""

    def test_detect(self) -> None:
        # Adapted from CPython
        detector = Detector()
        dialect = detector.detect(self.sample1)
        assert dialect is not None
        self.assertEqual(dialect.delimiter, ",")
        self.assertEqual(dialect.quotechar, "")
        self.assertEqual(dialect.escapechar, "")

        dialect = detector.detect(self.sample2)
        assert dialect is not None
        self.assertEqual(dialect.delimiter, ":")
        self.assertEqual(dialect.quotechar, "'")
        self.assertEqual(dialect.escapechar, "")

    def test_delimiters(self) -> None:
        # Adapted from CPython
        detector = Detector()
        dialect = detector.detect(self.sample3)
        assert dialect is not None
        self.assertIn(dialect.delimiter, self.sample3)
        dialect = detector.detect(self.sample3, delimiters="?,")
        assert dialect is not None
        self.assertEqual(dialect.delimiter, "?")
        dialect = detector.detect(self.sample3, delimiters="/,")
        assert dialect is not None
        self.assertEqual(dialect.delimiter, "/")
        dialect = detector.detect(self.sample4)
        assert dialect is not None
        self.assertEqual(dialect.delimiter, ";")
        dialect = detector.detect(self.sample5)
        assert dialect is not None
        self.assertEqual(dialect.delimiter, "\t")
        dialect = detector.detect(self.sample6)
        assert dialect is not None
        self.assertEqual(dialect.delimiter, "|")
        dialect = detector.detect(self.sample7)
        assert dialect is not None
        self.assertEqual(dialect.delimiter, "|")
        self.assertEqual(dialect.quotechar, "'")
        dialect = detector.detect(self.sample8)
        assert dialect is not None
        self.assertEqual(dialect.delimiter, "+")
        dialect = detector.detect(self.sample9)
        assert dialect is not None
        self.assertEqual(dialect.delimiter, "+")
        self.assertEqual(dialect.quotechar, "'")
        dialect = detector.detect(self.sample10)
        assert dialect is not None
        self.assertEqual(dialect.delimiter, ",")
        self.assertEqual(dialect.quotechar, "")
        dialect = detector.detect(self.sample11)
        assert dialect is not None
        self.assertEqual(dialect.delimiter, ",")
        self.assertEqual(dialect.quotechar, '"')

    def test_has_header(self) -> None:
        detector = Detector()
        self.assertEqual(detector.has_header(self.sample1), False)
        self.assertEqual(
            detector.has_header(self.header1 + self.sample1), True
        )

    def test_has_header_regex_special_delimiter(self) -> None:
        detector = Detector()
        self.assertEqual(detector.has_header(self.sample8), False)
        self.assertEqual(
            detector.has_header(self.header2 + self.sample8), True
        )

    def test_has_header_empty(self) -> None:
        detector = Detector()
        self.assertFalse(detector.has_header(""))

    def test_has_header_single_row(self) -> None:
        detector = Detector()
        self.assertFalse(
            detector.has_header('{"fake": "json", "fake2":"json2"}')
        )
        self.assertFalse(detector.has_header("a,b,c\n"))
        self.assertFalse(detector.has_header("1,2,3\n"))

    def test_has_header_mixed_int_float(self) -> None:
        detector = Detector()
        # Issue #44: float followed by int in the numeric column
        float_then_int = (
            "col1,col2,col3\n"
            'hello,"hello world", 1.2\n'
            'world,"hello world", 1.2\n'
            'test,"hello world 您", 1\n'
        )
        self.assertTrue(detector.has_header(float_then_int))

        # Reverse order: int followed by float in the numeric column
        int_then_float = (
            "col1,col2,col3\n"
            'hello,"hello world", 1\n'
            'world,"hello world", 1\n'
            'test,"hello world 您", 1.2\n'
        )
        self.assertTrue(detector.has_header(int_then_float))

        # Without a header row, mixed int/float should still return False
        no_header = (
            'hello,"hello world", 1\n'
            'world,"hello world", 1.2\n'
            'test,"hello world 您", 2\n'
        )
        self.assertFalse(detector.has_header(no_header))

    def test_detect_method_normal(self) -> None:
        detector = Detector()
        non_normal = "a,b\n1,2,3\n"
        self.assertIsNone(detector.detect(non_normal, method="normal"))
        self.assertEqual(detector.method_, DetectionMethod.NORMAL)

        self.assertIsNone(
            detector.detect(non_normal, method=DetectionMethod.NORMAL)
        )
        self.assertEqual(detector.method_, DetectionMethod.NORMAL)

        self.assertEqual(
            detector.detect(non_normal, method="auto"),
            SimpleDialect(",", "", ""),
        )
        self.assertEqual(detector.method_, DetectionMethod.CONSISTENCY)

        self.assertEqual(
            detector.detect(self.sample4, method="normal"),
            SimpleDialect(";", "", ""),
        )
        self.assertEqual(detector.method_, DetectionMethod.NORMAL)


if __name__ == "__main__":
    unittest.main()
