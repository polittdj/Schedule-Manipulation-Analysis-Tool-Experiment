"""ADR-0559: XER bytes that arrive named ``.mpp`` or ``.mpt`` take the XER door, never MPXJ's.

Both doors -- ``load_schedule`` on a path, the upload route's ``_parse_upload`` on bytes -- sent a
``.mpp``/``.mpt`` file to the vendored MPXJ converter, whose universal reader recognises an XER
whatever the file is named and reads it with its own decoder. Measured on the PR head @
``bb6483e0`` (Java 21) with the tracked fixture from its ``ERMHDR`` line:

* the 0x81 export the ``.xer`` door refuses by name was ACCEPTED, the byte shown as U+FFFD;
* a UTF-8 export's ``Café Ω`` read ``CafÃ© Î©`` (Windows-1252 assumed);
* every accepted reading was another schedule: 8 tasks for the ``.xer`` door's 5 (the three WBS
  rows became summary tasks), no logic links for its 5, MPXJ's own UniqueIDs for the Activity-ID
  identity (ADR-0185), and one duration of 4770 minutes for 4800;
* MPXJ also read an XER after a RUN of byte-order marks (two UTF-8 marks; a UTF-16-LE mark and a
  U+FEFF; a UTF-8 mark then a UTF-16-LE mark; fifty UTF-8 marks) -- so "after one mark" is not
  enough -- while an XER with no mark in UTF-16 or UTF-32, or one that begins ``%T``, was refused
  as "MPXJ could not recognize the file";
* the parse cache is keyed by the bytes alone, so what a ``.mpp`` upload stored was then served to
  the same bytes uploaded as ``.xer``.

What this module holds, through BOTH doors and under both native names:

1. bytes that begin, after any run of byte-order marks, with ``ERMHDR`` or ``%T`` in ASCII/UTF-8
   or in UTF-16/UTF-32 are XER content: they load as exactly the ``.xer`` door's schedule, or are
   refused with exactly its message;
2. the upload door decides before the MPXJ capability probe, so no Java is needed, and the path
   door never calls the MPXJ importer;
3. a real ``.mpp`` -- an OLE2 compound file -- still reaches MPXJ, and every other name keeps its
   own importer.

The oracle is the ``.xer`` door itself -- ``parse_xer`` on the same bytes under a ``.xer`` name --
which ``test_xer_encoding.py`` proves against the text the bytes encode.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path
from typing import Any, BinaryIO

import pytest
from fastapi.testclient import TestClient

import schedule_forensics.importers.loader as loader_module
from schedule_forensics.importers import ImporterError, load_schedule, parse_mpp, parse_xer
from schedule_forensics.importers.mpp_mpxj import MppCapability
from schedule_forensics.model import Schedule
from schedule_forensics.web import routes_session
from schedule_forensics.web.app import SessionState, create_app
from schedule_forensics.web.routes_session import _parse_upload

_TESTS = Path(__file__).resolve().parents[1]
_FIXTURE = _TESTS / "fixtures" / "xer" / "commercial_construction.xer"
#: The smallest tracked native ``.mpp`` (262,656 bytes; non-CUI reference intake, ADR-0152).
_REAL_MPP = _TESTS.parent / "00_REFERENCE_INTAKE" / "mpp" / "Jacked Up Schedule 1.mpp"
#: How every OLE2 compound file -- every native ``.mpp`` -- begins.
_OLE2 = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"

_NATIVE = (".mpp", ".mpt")
NAME = "Café Ω"
_MARK = {
    "utf-8": b"\xef\xbb\xbf",
    "utf-16-le": b"\xff\xfe",
    "utf-16-be": b"\xfe\xff",
    "utf-32-le": b"\xff\xfe\x00\x00",
    "utf-32-be": b"\x00\x00\xfe\xff",
}
_WIDE = ("utf-16-le", "utf-16-be", "utf-32-le", "utf-32-be")


def _export(name: str | None = None) -> str:
    """The tracked fixture as P6 writes an export (from its ``ERMHDR`` line), one task renamed."""
    text = _FIXTURE.read_bytes().decode("ascii")
    text = text[text.index("ERMHDR") :]
    assert text.count("Schematic Design") == 1
    return text if name is None else text.replace("Schematic Design", name)


def _headerless(name: str | None = None) -> str:
    """The same document with no ``ERMHDR`` line: its first line is ``%T<TAB>PROJECT``."""
    text = _export(name)
    return text[text.index("%T\t") :]


def _splice(codec: str, bad: bytes) -> bytes:
    """The export encoded in ``codec``, with ``bad`` (raw bytes) put inside one task's name."""
    encoded = _export("Cafe").encode(codec)
    old = "\tCafe\t".encode(codec)
    assert encoded.count(old) == 1
    return encoded.replace(old, "\tCaf".encode(codec) + bad + "\t".encode(codec))


#: Bytes the ``.xer`` door accepts, and the task name that proves the reading is not vacuous.
_ACCEPTED: dict[str, tuple[bytes, str]] = {
    "ermhdr-ascii": (_export().encode("ascii"), "Schematic Design"),
    "percent-t-ascii": (_headerless().encode("ascii"), "Schematic Design"),
    "ermhdr-utf-8": (_export(NAME).encode("utf-8"), NAME),
    **{f"ermhdr-{c}-mark": (_MARK[c] + _export(NAME).encode(c), NAME) for c in _MARK},
    **{f"ermhdr-{c}-no-mark": (_export(NAME).encode(c), NAME) for c in _WIDE},
    "percent-t-utf-16-le-no-mark": (_headerless(NAME).encode("utf-16-le"), NAME),
}

#: Bytes the ``.xer`` door refuses by name -- each one MPXJ accepted under a native name.
_REFUSED: dict[str, bytes] = {
    "cp1252-0x81": _splice("cp1252", b"\x81"),
    "nul-in-8-bit-text": _splice("utf-8", b"\x00"),
    "utf-16-le-mark-odd-length": _MARK["utf-16-le"] + _export(NAME).encode("utf-16-le") + b"\x00",
    "utf-8-mark-then-utf-16-le-mark": (
        _MARK["utf-8"] + _MARK["utf-16-le"] + _export(NAME).encode("utf-16-le")
    ),
    "utf-16-le-mark-then-utf-16-be-mark": (
        _MARK["utf-16-le"] + _MARK["utf-16-be"] + _export(NAME).encode("utf-16-be")
    ),
    # A RUN of marks: MPXJ read the XER behind every one of these (measured); the .xer door
    # refuses them by name since ADR-0559 (a U+FEFF where no mark can stand), so the native
    # name must be refused with the same words, never handed to MPXJ.
    "two-utf-8-marks": _MARK["utf-8"] * 2 + _export(NAME).encode("utf-8"),
    "utf-16-le-mark-and-feff": _MARK["utf-16-le"] + ("\ufeff" + _export(NAME)).encode("utf-16-le"),
    "fifty-utf-8-marks": _MARK["utf-8"] * 50 + _export(NAME).encode("utf-8"),
}


def _xer_door(tmp_path: Path, data: bytes) -> Schedule:
    """What the ``.xer`` door makes of ``data``: the reference every native door must equal."""
    path = tmp_path / "reference.xer"
    path.write_bytes(data)
    return parse_xer(path)


def _xer_door_refusal(tmp_path: Path, data: bytes) -> str:
    """The message the ``.xer`` door refuses ``data`` with (it must refuse: never vacuous)."""
    path = tmp_path / "reference.xer"
    path.write_bytes(data)
    with pytest.raises(ImporterError) as caught:
        parse_xer(path)
    return str(caught.value)


def _dump(schedule: Schedule) -> dict[str, object]:
    """Everything a schedule holds but the name it was loaded under."""
    return schedule.model_dump(exclude={"source_file"})


@pytest.fixture
def probes(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Every call the upload door makes to the MPXJ capability probe; the real probe still answers.

    Reaching the probe means needing Java, so XER content must be decided before it."""
    calls: list[str] = []
    real = routes_session.mpp_capability

    def recording() -> MppCapability:
        calls.append("mpp_capability")
        return real()

    monkeypatch.setattr(routes_session, "mpp_capability", recording)
    return calls


@pytest.fixture
def mpxj_calls(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Every file the path door hands to the MPXJ importer; the real importer still runs."""
    calls: list[str] = []

    def recording(path: str | os.PathLike[str]) -> Schedule:
        calls.append(Path(path).name)
        return parse_mpp(path)

    for suffix in _NATIVE:
        monkeypatch.setitem(loader_module._PARSERS, suffix, recording)
    return calls


# --- XER content under a native name: exactly the .xer door's schedule -------------------------


@pytest.mark.parametrize("suffix", _NATIVE)
@pytest.mark.parametrize("variant", sorted(_ACCEPTED))
def test_xer_uploaded_under_a_native_name_is_the_xer_doors_schedule(
    variant: str, suffix: str, tmp_path: Path, probes: list[str]
) -> None:
    data, name = _ACCEPTED[variant]
    loaded = _parse_upload(f"case{suffix}", data)
    assert name in [t.name for t in loaded.tasks]
    assert _dump(loaded) == _dump(_xer_door(tmp_path, data))
    assert probes == []  # decided before the MPXJ capability probe: no Java needed


@pytest.mark.parametrize("suffix", _NATIVE)
@pytest.mark.parametrize("variant", sorted(_ACCEPTED))
def test_xer_at_a_native_path_is_the_xer_doors_schedule(
    variant: str, suffix: str, tmp_path: Path, mpxj_calls: list[str]
) -> None:
    data, name = _ACCEPTED[variant]
    path = tmp_path / f"case{suffix}"
    path.write_bytes(data)
    loaded = load_schedule(path)
    assert name in [t.name for t in loaded.tasks]
    assert _dump(loaded) == _dump(_xer_door(tmp_path, data))
    assert loaded.source_file == path.name  # cited under the name it was loaded by
    assert mpxj_calls == []


@pytest.mark.parametrize("suffix", _NATIVE)
@pytest.mark.parametrize("variant", sorted(_REFUSED))
def test_xer_uploaded_under_a_native_name_is_refused_with_the_xer_doors_message(
    variant: str, suffix: str, tmp_path: Path, probes: list[str]
) -> None:
    data = _REFUSED[variant]
    expected = _xer_door_refusal(tmp_path, data)
    with pytest.raises(ImporterError) as caught:
        _parse_upload(f"case{suffix}", data)
    assert str(caught.value) == expected
    assert probes == []


@pytest.mark.parametrize("suffix", _NATIVE)
@pytest.mark.parametrize("variant", sorted(_REFUSED))
def test_xer_at_a_native_path_is_refused_with_the_xer_doors_message(
    variant: str, suffix: str, tmp_path: Path, mpxj_calls: list[str]
) -> None:
    data = _REFUSED[variant]
    expected = _xer_door_refusal(tmp_path, data)
    path = tmp_path / f"case{suffix}"
    path.write_bytes(data)
    with pytest.raises(ImporterError) as caught:
        load_schedule(path)
    assert str(caught.value) == expected
    assert mpxj_calls == []


# --- the parse cache: keyed by the bytes alone, so the doors must agree -------------------------


def _upload(st: SessionState, name: str, data: bytes) -> str:
    """POST one file through the real route into ``st``; the page the operator sees."""
    client = TestClient(create_app(st))
    response = client.post("/upload", files=[("files", (name, data, "application/octet-stream"))])
    assert response.status_code == 200
    return response.text


def test_a_native_named_upload_cannot_seed_the_cache_with_another_reading(
    tmp_path: Path,
) -> None:
    # Two sessions, one process-wide cache: the .xer upload is a cache hit on what the .mpp
    # upload stored, so it can only be the .xer door's schedule if that is what was stored.
    data = _ACCEPTED["ermhdr-ascii"][0]
    reference = _dump(_xer_door(tmp_path, data))
    as_mpp, as_xer = SessionState(), SessionState()
    _upload(as_mpp, "case.mpp", data)
    _upload(as_xer, "case.xer", data)
    assert [_dump(s) for s in as_xer.schedules.values()] == [reference]
    assert [_dump(s) for s in as_mpp.schedules.values()] == [reference]


def test_a_native_named_upload_cannot_seed_the_cache_past_a_refusal() -> None:
    data = _REFUSED["cp1252-0x81"]
    as_mpp, as_xer = SessionState(), SessionState()
    page = _upload(as_mpp, "case.mpp", data)
    _upload(as_xer, "case.xer", data)
    assert not as_xer.schedules  # never served from the cache
    assert not as_mpp.schedules
    assert "not a Windows-1252 character" in page  # refused by name, on the page


# --- what the native door still owns ----------------------------------------------------------


needs_the_real_mpp = pytest.mark.skipif(
    not _REAL_MPP.is_file(), reason="the tracked reference .mpp is not present"
)


@needs_the_real_mpp
@pytest.mark.parametrize("suffix", _NATIVE)
def test_a_real_mpp_still_reaches_mpxj_at_both_doors(
    suffix: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # MPXJ is stubbed at the importer table (no Java needed): what reaches it, and what comes back.
    data = _REAL_MPP.read_bytes()
    assert data.startswith(_OLE2)
    stand_in = parse_xer(_FIXTURE)
    handed: list[bytes] = []

    def mpxj(path: str | os.PathLike[str]) -> Schedule:
        handed.append(Path(path).read_bytes())
        return stand_in

    monkeypatch.setitem(loader_module._PARSERS, suffix, mpxj)
    monkeypatch.setattr(
        routes_session,
        "mpp_capability",
        lambda: MppCapability(mpxj_home=tmp_path, java="java", reason=""),
    )
    path = tmp_path / f"real{suffix}"
    path.write_bytes(data)
    assert load_schedule(path) is stand_in
    assert _parse_upload(f"real{suffix}", data) is stand_in
    assert handed == [data, data]


@needs_the_real_mpp
@pytest.mark.skipif(shutil.which("java") is None, reason="a Java runtime is required")
def test_a_real_mpp_still_converts_through_mpxj_at_both_doors() -> None:
    expected = parse_mpp(_REAL_MPP)
    assert expected.tasks
    assert _dump(load_schedule(_REAL_MPP)) == _dump(expected)
    assert _dump(_parse_upload(_REAL_MPP.name, _REAL_MPP.read_bytes())) == _dump(expected)


@pytest.mark.parametrize("suffix", _NATIVE)
@pytest.mark.parametrize("shape", ["missing", "a-folder"])
def test_an_unreadable_native_path_keeps_the_mpxj_importers_message(
    shape: str, suffix: str, tmp_path: Path
) -> None:
    path = tmp_path / f"case{suffix}"
    if shape == "a-folder":
        path.mkdir()
    with pytest.raises(ImporterError, match=r"cannot read \.mpp file"):
        load_schedule(path)


class _Taken:
    """A file handle that counts the bytes read from it (the real handle underneath)."""

    def __init__(self, handle: BinaryIO) -> None:
        self._handle = handle
        self.taken = 0

    def __enter__(self) -> _Taken:
        return self

    def __exit__(self, *exc: object) -> None:
        self._handle.close()

    def read(self, size: int = -1) -> bytes:
        chunk = self._handle.read(size)
        self.taken += len(chunk)
        return chunk


@pytest.mark.parametrize(
    "variant", ["a-compound-file", "ermhdr-ascii", "ermhdr-utf-32-le-mark", "fifty-utf-8-marks"]
)
def test_only_a_file_that_begins_with_a_mark_is_read_whole_to_be_judged(
    variant: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A native .mpp is judged on its first bytes, never read whole beside the copy the upload route
    # already holds; a run of marks has no length bound, so a file that begins with one is.
    compound = variant == "a-compound-file"
    either = {**{k: v[0] for k, v in _ACCEPTED.items()}, **_REFUSED}
    data = _OLE2 + bytes(1 << 16) if compound else either[variant]
    path = tmp_path / "case.mpp"
    path.write_bytes(data)
    handles: list[_Taken] = []
    real_open = Path.open

    def counting_open(self: Path, *args: Any, **kwargs: Any) -> Any:
        handle = real_open(self, *args, **kwargs)
        if self != path:
            return handle
        handles.append(_Taken(handle))
        return handles[-1]

    monkeypatch.setattr(Path, "open", counting_open)
    assert loader_module._holds_xer(path) is not compound
    whole = data.startswith(tuple(_MARK.values()))
    assert [h.taken for h in handles] == [len(data) if whole else loader_module._HEAD_BYTES]


@pytest.mark.parametrize(
    ("suffix", "message"),
    [
        (".xml", "malformed MSPDI XML"),
        (".mspdi", "malformed MSPDI XML"),
        (".json", "not valid JSON"),
    ],
)
def test_xer_under_any_other_name_keeps_that_names_importer(
    suffix: str, message: str, tmp_path: Path
) -> None:
    # Only the native door is re-routed; every other name's importer still decides (and refuses).
    data = _ACCEPTED["ermhdr-ascii"][0]
    path = tmp_path / f"case{suffix}"
    path.write_bytes(data)
    with pytest.raises(ImporterError, match=message):
        load_schedule(path)
    with pytest.raises(ImporterError, match=message):
        _parse_upload(f"case{suffix}", data)


# --- the predicate itself ------------------------------------------------------------------------


def test_xer_content_is_its_header_after_any_run_of_byte_order_marks() -> None:
    is_xer = loader_module.is_xer_content
    tail = b"\t19.12\r\n"
    accepted: list[bytes] = []
    for codec in ("ascii", *_WIDE):  # no mark: the header's own bytes
        accepted += [header.encode(codec) + tail for header in ("ERMHDR", "%T")]
    for codec, mark in _MARK.items():  # each encoder's mark, once, twice, thrice
        for run in (mark, mark * 2, mark * 3):
            accepted += [run + header.encode(codec) + tail for header in ("ERMHDR", "%T")]
    # the mixed runs MPXJ was measured to read, and a long one (MPXJ read fifty)
    accepted += [
        _MARK["utf-8"] + _MARK["utf-16-le"] + "ERMHDR".encode("utf-16-le"),
        _MARK["utf-16-le"] + _MARK["utf-16-be"] + "ERMHDR".encode("utf-16-be"),
        _MARK["utf-16-be"] + _MARK["utf-8"] + b"ERMHDR",
        _MARK["utf-8"] * 50 + b"ERMHDR",
    ]
    refused = [
        b"",
        b"ERMHD",
        b"ermhdr\t19.12",
        b"%t\tPROJECT",
        b"#ERMHDR",
        b" ERMHDR",
        b"\r\nERMHDR",
        b"\x00ERMHDR",
        _MARK["utf-8"] + b" ERMHDR",
        _MARK["utf-16-le"] + "\r\nERMHDR".encode("utf-16-le"),
        _MARK["utf-8"] * 3,
        b"<?xml version='1.0'?><Project><Name>ERMHDR %T</Name></Project>",
        b"MPX,Microsoft Project for Windows",
        b"PK\x03\x04",
        _OLE2 + b"ERMHDR",
    ]
    assert [data for data in accepted if not is_xer(data)] == []
    assert [data for data in refused if is_xer(data)] == []


def test_a_compound_file_is_never_xer_content_whatever_the_header_list_holds(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # No XER header can begin a compound file, so the OLE2 exclusion is what keeps a real .mpp at
    # MPXJ if the header list ever widens: widen it to a compound file's own first bytes.
    widened = (*loader_module._XER_STARTS, _OLE2[:4])
    monkeypatch.setattr(loader_module, "_XER_STARTS", widened)
    assert loader_module.is_xer_content(_OLE2[:4] + b"\x00")  # the widened list is in force
    assert not loader_module.is_xer_content(_OLE2 + bytes(504))
