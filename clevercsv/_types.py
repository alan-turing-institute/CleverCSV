# -*- coding: utf-8 -*-

from __future__ import annotations

import csv
import os

from collections.abc import Mapping

from typing import TYPE_CHECKING
from typing import Any
from typing import TypeVar

import _csv

from clevercsv.dialect import SimpleDialect

AnyPath = str | bytes | os.PathLike[str] | os.PathLike[bytes]
StrPath = str | os.PathLike[str]
_OpenFile = AnyPath | int
_DictRow = Mapping[str, Any]
_DialectLike = (
    str
    | csv.Dialect
    | type[csv.Dialect]
    | _csv.Dialect
    | type[_csv.Dialect]
    | SimpleDialect
)
_T = TypeVar("_T")

_DictReadMapping = dict


if TYPE_CHECKING:
    from _typeshed import FileDescriptorOrPath  # NOQA
    from _typeshed import SupportsIter  # NOQA
    from _typeshed import SupportsWrite  # NOQA

    __all__ = [
        "SupportsWrite",
        "SupportsIter",
        "FileDescriptorOrPath",
        "AnyPath",
        "_OpenFile",
        "_DictRow",
        "_DialectLike",
        "_DictReadMapping",
    ]
else:
    __all__ = [
        "AnyPath",
        "_OpenFile",
        "_DictRow",
        "_DialectLike",
        "_DictReadMapping",
    ]
