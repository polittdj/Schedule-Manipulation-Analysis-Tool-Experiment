"""ADR-0557: the XER decoder establishes the file's encoding or refuses the file by name.

An XER carries no encoding declaration. Until ADR-0557 ``decode_xer_bytes`` tried a UTF-16
byte-order mark, then strict UTF-8, then Windows-1252 with ``errors="replace"``. Measured on
``main`` @ ``bb33bd23`` through both doors (``parse_xer`` and the upload route's ``_parse_upload``):

* UTF-16 without a byte-order mark, and UTF-32 with or without one, were refused as "XER has no
  PROJECT table" -- a false statement about the file -- because the parser was handed text with a
  NUL after every character (UTF-32-LE's mark was taken for UTF-16-LE's, the first two bytes of it);
* a UTF-16 file with a mark and an odd length escaped as a raw ``UnicodeDecodeError``;
* a Windows-1252 file holding one of the five bytes that code page leaves undefined was ACCEPTED,
  the byte shown as U+FFFD -- a name that is not the file's text;
* a NUL byte inside an otherwise 8-bit file was ACCEPTED, the NUL shown inside the name;
* a UTF-8 byte-order mark in front of a document whose first line is a ``%T`` line glued itself
  to that line, and the table vanished from an accepted file.

What this module holds, every case through BOTH doors:

1. a byte-order mark establishes the encoding -- UTF-32 checked before UTF-16 -- and the text
   after the mark must decode strictly;
2. with no mark, a NUL byte means the file is not 8-bit text, and only the header's NUL
   pattern -- ``ERMHDR`` or ``%T`` in exactly one of UTF-16-LE/BE or UTF-32-LE/BE -- establishes
   the encoding; anything else is refused by name;
3. with neither, strict UTF-8, then strict Windows-1252 (the deliberate legacy fallback for
   Windows-ANSI P6 exports); the five bytes Windows-1252 leaves undefined are refused by name;
4. whatever the route, decoded text that holds U+0000 is refused.

The oracle for an accepted file is independent of the decoder: ``parse_xer_text`` run on the
Python string the test encoded. The property test's oracle needs no decoder internals either:
every text the decoder returns must re-encode, under one candidate encoding, to the exact bytes.
"""

from __future__ import annotations

import contextlib
import random
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from schedule_forensics.importers import ImporterError, decode_xer_bytes, parse_xer, parse_xer_text
from schedule_forensics.importers import xer as xer_module
from schedule_forensics.model import Schedule
from schedule_forensics.web.app import SessionState, _parse_upload, create_app

_FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "xer" / "commercial_construction.xer"

#: é is in Windows-1252; Ω is not; 🚧 is outside the BMP (UTF-16 carries it as a surrogate pair).
NAME = "Café Ω 🚧"
#: A name Windows-1252 can hold, with bytes from its 0x80-0x9F block (€ is 0x80, ‰ is 0x89).
NAME_1252 = "Café Ü€‰"

_BOM = {
    "utf-8": b"\xef\xbb\xbf",
    "utf-16-le": b"\xff\xfe",
    "utf-16-be": b"\xfe\xff",
    "utf-32-le": b"\xff\xfe\x00\x00",
    "utf-32-be": b"\x00\x00\xfe\xff",
}
_WIDE = ("utf-16-le", "utf-16-be", "utf-32-le", "utf-32-be")
_UNDEFINED_1252 = (0x81, 0x8D, 0x8F, 0x90, 0x9D)

DOORS = pytest.mark.parametrize("door", ["file", "upload"])


def _export(name: str = NAME) -> str:
    """The tracked fixture as P6 writes an export (from its ``ERMHDR`` line), one task renamed."""
    text = _FIXTURE.read_bytes().decode("ascii")
    text = text[text.index("ERMHDR") :]
    assert text.count("Schematic Design") == 1
    return text.replace("Schematic Design", name)


def _headerless(name: str = NAME) -> str:
    """The same document with no ``ERMHDR`` line: its first line is ``%T<TAB>PROJECT``."""
    text = _export(name)
    return text[text.index("%T\t") :]


def _load(door: str, tmp_path: Path, data: bytes) -> Schedule:
    if door == "file":
        path = tmp_path / "case.xer"
        path.write_bytes(data)
        return parse_xer(path)
    return _parse_upload("case.xer", data)


def _assert_is_the_files_text(loaded: Schedule, text: str, name: str) -> None:
    """``loaded`` is what the file's own text parses to: every name, WBS, resource and link."""
    assert name in [t.name for t in loaded.tasks]  # never vacuous: the renamed task is there
    expected = parse_xer_text(text)
    assert loaded.model_dump(exclude={"source_file"}) == expected.model_dump(
        exclude={"source_file"}
    )


def _splice(codec: str, bad: bytes) -> bytes:
    """The export encoded in ``codec``, with ``bad`` (raw bytes) put inside one task's name."""
    encoded = _export("Cafe").encode(codec)
    old = "\tCafe\t".encode(codec)
    assert encoded.count(old) == 1
    return encoded.replace(old, "\tCaf".encode(codec) + bad + "\t".encode(codec))


# --- accepted: the bytes establish the encoding, and the name is the file's text ---------------


@DOORS
@pytest.mark.parametrize("codec", _WIDE)
@pytest.mark.parametrize("shape", ["export", "headerless"])
def test_a_wide_encoding_without_a_byte_order_mark_is_established_by_its_header(
    door: str, codec: str, shape: str, tmp_path: Path
) -> None:
    text = _export() if shape == "export" else _headerless()
    _assert_is_the_files_text(_load(door, tmp_path, text.encode(codec)), text, NAME)


@DOORS
@pytest.mark.parametrize("codec", sorted(_BOM))
@pytest.mark.parametrize("shape", ["export", "headerless"])
def test_a_byte_order_mark_establishes_the_encoding(
    door: str, codec: str, shape: str, tmp_path: Path
) -> None:
    text = _export() if shape == "export" else _headerless()
    data = _BOM[codec] + text.encode(codec)
    _assert_is_the_files_text(_load(door, tmp_path, data), text, NAME)


@DOORS
def test_a_utf8_byte_order_mark_does_not_eat_the_first_table(door: str, tmp_path: Path) -> None:
    # PROJWBS first: on main the mark glued itself to that ``%T`` line, the table vanished, and
    # the file was still accepted -- every task's WBS gone.
    tables = ["%T\t" + block for block in _headerless().split("%T\t")[1:]]
    assert [t.split("\r\n")[0] for t in tables[:2]] == ["%T\tPROJECT", "%T\tPROJWBS"]
    text = "".join([tables[1], tables[0], *tables[2:]])
    loaded = _load(door, tmp_path, _BOM["utf-8"] + text.encode("utf-8"))
    _assert_is_the_files_text(loaded, text, NAME)
    assert {t.wbs for t in loaded.tasks if t.name == NAME} == {"CC.DESIGN"}


@DOORS
@pytest.mark.parametrize(("codec", "name"), [("utf-8", NAME), ("cp1252", NAME_1252)])
def test_8bit_exports_decode_as_before(door: str, codec: str, name: str, tmp_path: Path) -> None:
    text = _export(name)
    _assert_is_the_files_text(_load(door, tmp_path, text.encode(codec)), text, name)


@DOORS
def test_the_tracked_fixture_parses_as_its_own_text(door: str, tmp_path: Path) -> None:
    # The one real XER in the tracked tree (ADR-0557's census): ASCII, CRLF, two '#' lines first.
    data = _FIXTURE.read_bytes()
    loaded = _load(door, tmp_path, data)
    expected = parse_xer_text(data.decode("ascii"))
    assert loaded.model_dump(exclude={"source_file"}) == expected.model_dump(
        exclude={"source_file"}
    )


def test_every_character_windows_1252_defines_still_decodes() -> None:
    high = bytes(b for b in range(0x80, 0x100) if b not in _UNDEFINED_1252)
    assert len(high) == 123
    data = _export("X").encode("ascii")
    assert data.count(b"\tX\t") == 1
    data = data.replace(b"\tX\t", b"\t" + high + b"\t")
    assert decode_xer_bytes(data) == data.decode("cp1252")


def test_exactly_one_wide_layout_matches_each_header() -> None:
    # The premise of rule 2: a header pattern names ONE encoding, never two.
    assert set(xer_module._WIDE_CODECS) == set(_WIDE)
    for header in xer_module._XER_HEADERS:
        for codec in _WIDE:
            data = (header + "\tX\r\n").encode(codec)
            matched = [
                other
                for other in xer_module._WIDE_CODECS
                if any(data.startswith(h.encode(other)) for h in xer_module._XER_HEADERS)
            ]
            assert matched == [codec], (header, codec)


# --- refused by name: the encoding cannot be established, or the bytes break it ----------------


@DOORS
@pytest.mark.parametrize("byte", _UNDEFINED_1252, ids=lambda b: f"0x{b:02X}")
def test_a_byte_windows_1252_leaves_undefined_is_refused_by_name(
    door: str, byte: int, tmp_path: Path
) -> None:
    data = _splice("cp1252", bytes([byte]))
    with pytest.raises(ImporterError) as caught:
        _load(door, tmp_path, data)
    message = str(caught.value)
    assert "not a Windows-1252 character" in message
    assert f"0x{byte:02X}" in message


@DOORS
@pytest.mark.parametrize(
    "case",
    ["utf16le_comment_first", "utf32le_comment_first", "utf16be_blank_line_first", "nul_in_8bit"],
)
def test_nul_bytes_with_no_established_encoding_are_refused_by_name(
    door: str, case: str, tmp_path: Path
) -> None:
    fixture = _FIXTURE.read_bytes().decode("ascii")  # its first lines are '#' comments
    data = {
        "utf16le_comment_first": fixture.encode("utf-16-le"),
        "utf32le_comment_first": fixture.encode("utf-32-le"),
        "utf16be_blank_line_first": ("\r\n" + _export()).encode("utf-16-be"),
        "nul_in_8bit": _splice("utf-8", b"\x00"),
    }[case]
    with pytest.raises(ImporterError, match="encoding cannot be established"):
        _load(door, tmp_path, data)


@DOORS
@pytest.mark.parametrize(
    ("data", "label"),
    [
        pytest.param(
            _BOM["utf-16-le"] + _export().encode("utf-16-le") + b"\x00",
            "UTF-16-LE",
            id="bom_utf16le_odd_length",
        ),
        pytest.param(
            _splice("utf-16-le", b"\x3d\xd8"), "UTF-16-LE", id="utf16le_lone_high_surrogate"
        ),
        pytest.param(
            _splice("utf-16-be", b"\xdc\x00"), "UTF-16-BE", id="utf16be_lone_low_surrogate"
        ),
        pytest.param(
            _BOM["utf-32-le"] + _splice("utf-32-le", (0x110000).to_bytes(4, "little")),
            "UTF-32-LE",
            id="bom_utf32le_beyond_unicode",
        ),
        pytest.param(
            _BOM["utf-8"] + _splice("utf-8", b"\xc0\xaf"), "UTF-8", id="bom_utf8_overlong"
        ),
    ],
)
def test_malformed_text_in_an_established_encoding_is_refused_by_name(
    door: str, data: bytes, label: str, tmp_path: Path
) -> None:
    with pytest.raises(ImporterError, match=f"not valid {label} at byte offset"):
        _load(door, tmp_path, data)


@DOORS
def test_a_refusal_names_the_files_own_byte_offset(door: str, tmp_path: Path) -> None:
    # The operator is told where to look: the offset is the FILE's, the byte-order mark included.
    data = _splice("cp1252", b"\x81")
    where = data.index(b"\x81")
    with pytest.raises(ImporterError, match=f"0x81 at offset {where} is not"):
        _load(door, tmp_path, data)
    odd = _BOM["utf-16-le"] + _export().encode("utf-16-le") + b"\x00"
    with pytest.raises(ImporterError, match=f"UTF-16-LE at byte offset {len(odd) - 1} "):
        _load(door, tmp_path, odd)
    nul = _splice("utf-8", b"\x00")
    with pytest.raises(ImporterError, match=f"NUL byte at offset {nul.index(0)},"):
        _load(door, tmp_path, nul)


@DOORS
@pytest.mark.parametrize("codec", ["utf-8", "utf-16-le", "utf-32-be"])
def test_a_nul_character_in_the_decoded_text_is_refused(
    door: str, codec: str, tmp_path: Path
) -> None:
    data = _BOM[codec] + _export("Ca\x00fe").encode(codec)
    with pytest.raises(ImporterError, match="NUL character"):
        _load(door, tmp_path, data)


def test_the_operator_sees_the_refusal_by_name_on_the_page() -> None:
    st = SessionState()
    client = TestClient(create_app(st))
    data = _splice("cp1252", b"\x81")
    resp = client.post("/upload", files=[("files", ("case.xer", data, "application/octet-stream"))])
    assert resp.status_code == 200
    assert "not a Windows-1252 character" in resp.text
    assert not st.schedules


# --- the property: whatever the product accepts is the file's text -------------------------------

_CANDIDATES: tuple[tuple[bytes, str], ...] = (
    (b"", "utf-8"),
    (b"", "cp1252"),
    *((b"", codec) for codec in _WIDE),
    *((bom, codec) for codec, bom in _BOM.items()),
)


def _corpus(seed: int = 557, n: int = 3000) -> list[bytes]:
    """Byte strings around every route: raw bytes under every prefix, and real text encoded."""
    rng = random.Random(seed)
    pieces = [bytes([b]) for b in b"E%T\ta\x00\xe9\x81\x9d\xd8\xdc\xff\xfe\x80"]
    pieces += [b"\r\n", b"\xc3\xa9", b"\xef\xbb\xbf", "Ω".encode(), "🚧".encode()]
    prefixes = [b"", b"ERMHDR", *_BOM.values()]
    prefixes += [h.encode(c) for h in ("ERMHDR", "%T") for c in _WIDE]
    chars = ["E", "R", "%", "T", "\t", "\r\n", "a", "é", "Ω", "🚧", "€", "\x00", "\x81"]
    out: list[bytes] = []
    for _ in range(n):
        body = b"".join(rng.choice(pieces) for _ in range(rng.randrange(0, 24)))
        out.append(rng.choice(prefixes) + body)
        text = rng.choice(["ERMHDR\t", "%T\t", ""]) + "".join(
            rng.choice(chars) for _ in range(rng.randrange(0, 24))
        )
        codec = rng.choice(["utf-8", "cp1252", *_WIDE])
        try:
            encoded = text.encode(codec)
        except UnicodeEncodeError:
            continue
        out.append((_BOM.get(codec, b"") if rng.random() < 0.5 else b"") + encoded)
    return out


def test_every_accepted_byte_string_is_the_files_text() -> None:
    accepted_by: set[tuple[bytes, str]] = set()
    refused = 0
    for data in _corpus():
        try:
            text = decode_xer_bytes(data)
        except ImporterError:
            refused += 1
            continue  # any other exception type fails the test: refusals are by name
        assert "\x00" not in text, data
        routes = []
        for bom, codec in _CANDIDATES:
            try:
                if bom + text.encode(codec) == data:
                    routes.append((bom, codec))
            except UnicodeEncodeError:
                continue
        assert routes, data  # no substituted character: some encoding gives back the exact bytes
        if not data.startswith(tuple(_BOM.values())) and b"\x00" not in data:
            with contextlib.suppress(UnicodeDecodeError):
                assert text == data.decode("utf-8"), data  # valid UTF-8 always reads as UTF-8
        accepted_by.update(routes)
    # never vacuous: every route was exercised, and both outcomes occurred
    assert {codec for bom, codec in accepted_by if not bom} >= {"utf-8", "cp1252", *_WIDE}
    assert {codec for bom, codec in accepted_by if bom} == set(_BOM)
    assert refused > 100
