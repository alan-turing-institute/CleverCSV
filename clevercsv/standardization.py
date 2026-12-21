# -*- coding: utf-8 -*-

"""
Standardization of CSV files to RFC-4180 format.

Author: Gertjan van den Burg

"""

from __future__ import annotations

import os
import shutil
import tempfile

from itertools import zip_longest

from typing import TYPE_CHECKING

from .encoding import get_encoding
from .exceptions import NoDetectionResult
from .read import reader
from .utils import sha1sum
from .wrappers import detect_dialect
from .write import writer

if TYPE_CHECKING:
    from ._types import StrPath
    from ._types import SupportsWrite
    from ._types import _DialectLike


def standardize(
    filename: StrPath,
    output: StrPath | SupportsWrite[str] | None = None,
    *,
    in_place: bool = False,
    dialect: _DialectLike | None = None,
    encoding: str | None = None,
    target_encoding: str | None = None,
    num_chars: int | None = None,
    transpose: bool = False,
    verbose: bool = False,
) -> bool:
    """Convert a CSV file to the RFC-4180 (Excel) dialect with CRLF endings.

    Parameters
    ----------
    filename : str or path-like
        Path to the input CSV file.

    output : str, path-like, or writable text stream, optional
        Destination file path or writable text stream (such as
        :class:`io.StringIO` or :data:`sys.stdout`). Must be provided unless
        ``in_place=True``.

    in_place : bool
        Replace ``filename`` in place only if its contents change. Cannot be
        combined with ``output``.

    dialect : str, SimpleDialect, or csv.Dialect, optional
        Dialect of the input file. If ``None``, it is detected automatically.

    encoding : str, optional
        Encoding of the input file. Detected automatically if omitted.

    target_encoding : str, optional
        Encoding of the output file. Defaults to the input encoding. Only
        applies when writing to a file path or in-place.

    num_chars : int, optional
        Number of characters to use for dialect detection. If ``None``, use
        the entire file. All rows are still written.

    transpose : bool
        Transpose rows and columns in memory before writing. Ragged rows are
        padded with empty strings.

    verbose : bool
        Show dialect detection progress.

    Returns
    -------
    changed : bool
        ``True`` if standardized output was written, or ``False`` when
        ``in_place=True`` and the input file was already in standard format.

    Raises
    ------
    NoDetectionResult
        If dialect detection fails.

    ValueError
        If neither ``output`` nor ``in_place=True`` is specified, if both are
        specified, or if ``output`` points to the same file as ``filename``.

    """
    if output is None and not in_place:
        raise ValueError("Must specify either output or in_place=True.")
    if output is not None:
        if in_place:
            raise ValueError("Cannot specify output with in_place=True.")
        if (
            isinstance(output, (str, os.PathLike))
            and os.path.exists(output)
            and os.path.samefile(filename, output)
        ):
            raise ValueError("Use in_place=True to overwrite the input.")

    encoding = encoding or get_encoding(filename)
    target_encoding = target_encoding or encoding
    if dialect is None:
        dialect = detect_dialect(
            filename,
            num_chars=num_chars,
            encoding=encoding,
            verbose=verbose,
        )
        if dialect is None:
            raise NoDetectionResult()

    def write_rows(stream: SupportsWrite[str]) -> None:
        with open(filename, "r", newline="", encoding=encoding) as fp:
            rows = reader(fp, dialect=dialect)
            writer(stream, dialect="excel").writerows(
                zip_longest(*rows, fillvalue="") if transpose else rows
            )

    if in_place:
        directory = os.path.dirname(os.path.abspath(filename))
        with tempfile.TemporaryDirectory(dir=directory) as tmp:
            path = os.path.join(tmp, "standardized.csv")
            with open(path, "w", newline="", encoding=target_encoding) as fp:
                write_rows(fp)
            if sha1sum(filename) == sha1sum(path):
                return False
            shutil.copymode(filename, path)
            os.replace(path, filename)
        return True

    assert output is not None
    if isinstance(output, (str, os.PathLike)):
        with open(output, "w", newline="", encoding=target_encoding) as fp:
            write_rows(fp)
    else:
        write_rows(output)
    return True
