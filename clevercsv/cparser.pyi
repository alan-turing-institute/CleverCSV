# -*- coding: utf-8 -*-

from __future__ import annotations

from collections.abc import Iterable

from typing import Final
from typing import Generic
from typing import Literal
from typing import TypeVar
from typing import overload

_T = TypeVar("_T")

class Parser(Generic[_T]):
    _return_quoted: Final[bool]

    @overload
    def __init__(
        self: Parser[list[tuple[str, bool]]],
        delimiter: str | None = "",
        quotechar: str | None = "",
        escapechar: str | None = "",
        field_limit: int | None = 128 * 1024,
        strict: bool | None = False,
        return_quoted: Literal[True] = ...,
    ) -> None: ...
    @overload
    def __init__(
        self: Parser[list[str]],
        delimiter: str | None = "",
        quotechar: str | None = "",
        escapechar: str | None = "",
        field_limit: int | None = 128 * 1024,
        strict: bool | None = False,
        return_quoted: Literal[False] = ...,
    ) -> None: ...
    @overload
    def __init__(
        self,
        data: Iterable[str],
        delimiter: str | None = "",
        quotechar: str | None = "",
        escapechar: str | None = "",
        field_limit: int | None = 128 * 1024,
        strict: bool | None = False,
        return_quoted: bool = ...,
    ) -> None: ...
    def __iter__(self) -> "Parser[_T]": ...
    def __next__(self) -> _T: ...

class Error(Exception): ...
