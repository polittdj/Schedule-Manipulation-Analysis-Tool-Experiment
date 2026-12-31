"""Multi-file loader — ingest up to 20 schedules at once, keyed by format.

The single entry point the app uses to ingest a user's upload set (§6.B required "parse up
to 10 native ``.mpp`` files at once"; the operator later raised the cap to 20). It
dispatches each file to the right importer
by extension — native ``.mpp``/``.mpt`` via MPXJ (M4), MSPDI ``.xml`` and Primavera
``.xer`` directly (M3) — and returns one frozen, UniqueID-keyed
:class:`~schedule_forensics.model.schedule.Schedule` per file (each carrying its own
``source_file`` for citations). Cross-version matching across the returned schedules
is by ``unique_id`` only (the model's invariant); this loader does not merge them.

An unsupported extension, an empty set, or more than ``max_files`` files raises
:class:`ImporterError` (fail loud — never silently skip a requested file).

**XER content under a native name goes to the XER importer (ADR-0559).** MPXJ's universal reader
recognises an XER whatever the file is named and reads it with its own decoder and its own model of
P6 data. Measured with the tracked fixture and Java 21: an XER named ``.mpp`` was accepted with a
byte the ``.xer`` door refuses shown as U+FFFD, a UTF-8 ``Café Ω`` read as ``CafÃ© Î©``, and in
every case another schedule (8 tasks for 5, no logic links for 5, MPXJ's UniqueIDs for the
Activity-ID identity). :func:`is_xer_content` names such bytes, and :func:`load_schedule` parses a
``.mpp``/``.mpt`` path that holds them with :func:`~schedule_forensics.importers.xer.parse_xer`, the
``.xer`` door itself; the upload route does the same with the bytes in hand, before it asks for
Java. Every other name keeps its importer.
"""

from __future__ import annotations

import os
from collections.abc import Callable, Sequence
from pathlib import Path

from schedule_forensics.importers.json_schedule import parse_json
from schedule_forensics.importers.mpp_mpxj import parse_mpp
from schedule_forensics.importers.mspdi import parse_mspdi
from schedule_forensics.importers.xer import _WIDE_CODECS, _XER_BOMS, _XER_HEADERS, parse_xer
from schedule_forensics.model import Schedule
from schedule_forensics.model.source_values import ImporterError

#: Hard cap — at most this many schedules may be loaded in one batch (§6.B required 10; raised
#: to 20, then to 100 at the operator's request — drag-and-drop up to 100 files at once).
MAX_FILES = 100

#: Extension (lower-cased) → importer. ``.xml`` is treated as MSPDI (Primavera uses
#: ``.xer``; ``.pmxml`` P6 XML is a later importer); ``.json`` is the tool's own format.
_PARSERS: dict[str, Callable[[str | os.PathLike[str]], Schedule]] = {
    ".mpp": parse_mpp,
    ".mpt": parse_mpp,
    ".xml": parse_mspdi,
    ".mspdi": parse_mspdi,
    ".xer": parse_xer,
    ".json": parse_json,
}

#: The names MPXJ converts; XER content under them is parsed as XER instead (ADR-0559).
_NATIVE_SUFFIXES = frozenset({".mpp", ".mpt"})

#: How every OLE2 compound file begins: the container every native ``.mpp``/``.mpt`` is.
_OLE2_SIGNATURE = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"

#: The byte-order marks, in the order the XER decoder reads them: UTF-32 before UTF-16.
_MARKS = tuple(mark for mark, _codec in _XER_BOMS)

#: How an XER document begins once its marks are read: ``ERMHDR`` or ``%T``, one byte per
#: character (ASCII, so UTF-8 and Windows-1252 alike) or in a wide codec (ADR-0559).
_XER_STARTS = tuple(
    header.encode(codec) for codec in ("ascii", *_WIDE_CODECS) for header in _XER_HEADERS
)

#: How much of a file that does not begin with a byte-order mark decides it: every start
#: :func:`is_xer_content` reads there ends within it (``ERMHDR`` in UTF-32 is the longest).
_HEAD_BYTES = max(len(start) for start in (_OLE2_SIGNATURE, *_XER_STARTS))


def supported_extensions() -> tuple[str, ...]:
    """The file extensions :func:`load_schedule` can dispatch (sorted)."""
    return tuple(sorted(_PARSERS))


def is_xer_content(data: bytes) -> bool:
    """Whether ``data`` is a Primavera XER document, whatever name it arrived under (ADR-0559).

    True when the bytes are not an OLE2 compound file (no native ``.mpp`` is taken from MPXJ) and,
    after any run of byte-order marks -- each read as the XER decoder reads one, UTF-32 before
    UTF-16 -- begin ``ERMHDR`` or ``%T`` in ASCII/UTF-8 or in UTF-16/UTF-32 (LE or BE). A run, not
    one mark: MPXJ read an XER after two UTF-8 marks, after a UTF-16 mark and a U+FEFF, after a
    UTF-8 mark and a UTF-16 one, and after fifty marks (measured), so a rule that stopped at one
    mark left those files to it. Whether the bytes then DECODE is the XER importer's question; it
    refuses by name what it cannot establish. The scan is linear in the run of marks.
    """
    if data.startswith(_OLE2_SIGNATURE):
        return False
    at = 0
    while True:
        mark = next((m for m in _MARKS if data.startswith(m, at)), b"")
        if not mark:
            return data.startswith(_XER_STARTS, at)
        at += len(mark)


def load_schedule(path: str | os.PathLike[str]) -> Schedule:
    """Parse a single schedule file, dispatching by extension.

    Raises :class:`ImporterError` for an unsupported extension (the underlying
    importer raises for malformed content). A ``.mpp``/``.mpt`` file that holds XER content
    (:func:`is_xer_content`) is parsed by :func:`~schedule_forensics.importers.xer.parse_xer`, the
    ``.xer`` door itself, never by MPXJ (ADR-0559).
    """
    file_path = Path(os.fspath(path))
    suffix = file_path.suffix.lower()
    parser = _PARSERS.get(suffix)
    if parser is None:
        raise ImporterError(
            f"unsupported schedule format {file_path.suffix or '(none)'!r} for {file_path.name} "
            f"(supported: {', '.join(supported_extensions())})"
        )
    if suffix in _NATIVE_SUFFIXES and _holds_xer(file_path):
        return parse_xer(file_path)
    return parser(file_path)


def _holds_xer(file_path: Path) -> bool:
    """Whether the file at ``file_path`` is XER content (:func:`is_xer_content`, ADR-0559).

    A file that does not begin with a byte-order mark is judged on its first :data:`_HEAD_BYTES`,
    so a native ``.mpp`` costs one short read, not a second copy of a file the upload route already
    holds; one that does is read whole, because a run of marks has no length bound. A file that
    cannot be read is not judged here: the MPXJ importer names it in its own words, as it always
    has."""
    try:
        with file_path.open("rb") as handle:
            data = handle.read(_HEAD_BYTES)
            if data.startswith(_MARKS):
                data += handle.read()
    except OSError:
        return False
    return is_xer_content(data)


def load_schedules(
    paths: Sequence[str | os.PathLike[str]], *, max_files: int = MAX_FILES
) -> tuple[Schedule, ...]:
    """Parse a batch of up to ``max_files`` schedules, preserving input order.

    Raises :class:`ImporterError` if no files are given or more than ``max_files``
    are requested (§6.B). Each returned schedule keeps its own ``source_file``.
    """
    items = list(paths)
    if not items:
        raise ImporterError("no schedule files provided")
    if len(items) > max_files:
        raise ImporterError(
            f"too many files: {len(items)} requested, at most {max_files} may be loaded at once"
        )
    return tuple(load_schedule(p) for p in items)
