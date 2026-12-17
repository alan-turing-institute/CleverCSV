# -*- coding: utf-8 -*-

from collections.abc import Iterable
from collections.abc import Iterator

from typing import Any
from typing import Literal
from typing import overload

from .dialect import SimpleDialect

def field_size_limit(*args: Any, **kwargs: Any) -> int: ...
@overload
def _parse_data(
    data: Iterable[str],
    delimiter: str | None,
    quotechar: str | None,
    escapechar: str | None,
    strict: bool,
    return_quoted: Literal[False] = ...,
) -> Iterator[list[str]]: ...
@overload
def _parse_data(
    data: Iterable[str],
    delimiter: str | None,
    quotechar: str | None,
    escapechar: str | None,
    strict: bool,
    return_quoted: Literal[True],
) -> Iterator[list[tuple[str, bool]]]: ...
@overload
def _parse_data(
    data: Iterable[str],
    delimiter: str | None,
    quotechar: str | None,
    escapechar: str | None,
    strict: bool,
    return_quoted: bool = ...,
) -> Iterator[list[str] | list[tuple[str, bool]]]: ...
def parse_data(
    data: Iterable[str],
    dialect: SimpleDialect | None = None,
    delimiter: str | None = None,
    quotechar: str | None = None,
    escapechar: str | None = None,
    strict: bool | None = None,
    return_quoted: bool = False,
) -> Iterator[list[str] | list[tuple[str, bool]]]: ...
@overload
def parse_string(
    data: str,
    dialect: SimpleDialect,
    return_quoted: Literal[False] = ...,
) -> Iterator[list[str]]: ...
@overload
def parse_string(
    data: str,
    dialect: SimpleDialect,
    return_quoted: Literal[True],
) -> Iterator[list[tuple[str, bool]]]: ...
@overload
def parse_string(
    data: str,
    dialect: SimpleDialect,
    return_quoted: bool = ...,
) -> Iterator[list[str] | list[tuple[str, bool]]]: ...
