# -*- coding: utf-8 -*-

"""Functionality to detect file encodings

Author: G.J.J. van den Burg
License: See the LICENSE file

This file is part of CleverCSV.

"""

import codecs

from typing import Any
from typing import Protocol

import chardet

from ._optional import import_optional_dependency
from ._types import _OpenFile

_BLK_SIZE = 65536


class _ReadableBinaryStream(Protocol):
    def read(self, size: int = ..., /) -> bytes: ...
    def seek(self, offset: int, whence: int = ..., /) -> int: ...
    def seekable(self) -> bool: ...


def _detect_stream(
    fid: _ReadableBinaryStream,
    detector: Any,
    start_offset: int = 0,
    blk_size: int = _BLK_SIZE,
) -> tuple[str | None, bytes | None]:
    if fid.seekable():
        fid.seek(start_offset)

    first_chunk: bytes | None = None
    while not detector.done:
        chunk = fid.read(blk_size)
        if not chunk:
            break

        if first_chunk is None:
            first_chunk = chunk
        detector.feed(chunk)

    detector.close()
    encoding: str | None = detector.result.get("encoding", None)
    return encoding, first_chunk


def _find_decode_error_offset(
    fid: _ReadableBinaryStream,
    encoding: str | None,
    blk_size: int = _BLK_SIZE,
) -> int | None:
    """Return byte offset of the first chunk failing to decode, or None."""
    if encoding is None:
        return 0

    try:
        decoder = codecs.getincrementaldecoder(encoding)()
    except LookupError:
        return 0

    fid.seek(0)
    offset = 0
    while True:
        chunk = fid.read(blk_size)
        if not chunk:
            try:
                decoder.decode(b"", final=True)
            except UnicodeDecodeError:
                return max(0, offset - blk_size)
            return None

        try:
            decoder.decode(chunk, final=False)
        except UnicodeDecodeError as exc:
            return offset + exc.start

        offset += len(chunk)


def get_encoding_from_stream(
    fid: _ReadableBinaryStream, try_cchardet: bool = True
) -> str | None:
    """Get the encoding of a binary stream.

    Parameters
    ----------
    fid: IO[bytes]
        Readable binary stream (e.g., an open file in ``"rb"`` mode).

    try_cchardet: bool
        Whether to run detection using cChardet if it is available. This can be
        faster, but may give different results than using chardet.

    Returns
    -------
    encoding: str | None
        Encoding of the stream.
    """
    cchardet = (
        import_optional_dependency("cchardet", raise_on_missing=False)
        if try_cchardet
        else None
    )

    if not fid.seekable():
        detector = (
            cchardet.UniversalDetector()
            if cchardet is not None
            else chardet.UniversalDetector()
        )
        encoding, first_chunk = _detect_stream(fid, detector)
        if (
            cchardet is not None
            and encoding is not None
            and first_chunk is not None
        ):
            try:
                decoder = codecs.getincrementaldecoder(encoding)()
                decoder.decode(first_chunk, final=len(first_chunk) < _BLK_SIZE)
            except (UnicodeDecodeError, LookupError):
                return chardet.detect(first_chunk).get("encoding", None)
        return encoding

    if cchardet is not None:
        enc, _ = _detect_stream(fid, cchardet.UniversalDetector())
        if _find_decode_error_offset(fid, enc) is None:
            return enc

    enc, _ = _detect_stream(fid, chardet.UniversalDetector())
    fail_offset = _find_decode_error_offset(fid, enc)
    if fail_offset is None:
        return enc

    if fail_offset > 0:
        enc2, _ = _detect_stream(
            fid, chardet.UniversalDetector(), start_offset=fail_offset
        )
        if _find_decode_error_offset(fid, enc2) is None:
            return enc2

    return enc


def get_encoding(filename: _OpenFile, try_cchardet: bool = True) -> str | None:
    """Get the encoding of the file

    This function uses the chardet package for detecting the encoding of a
    file.

    Parameters
    ----------
    filename: str
        Path to a file

    try_cchardet: bool
        Whether to run detection using cChardet if it is available. This can be
        faster, but may give different results than using chardet.

    Returns
    -------
    encoding: str
        Encoding of the file.
    """
    with open(filename, "rb") as fid:
        return get_encoding_from_stream(fid, try_cchardet=try_cchardet)
