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
4. whatever the route, decoded text that holds U+0000 is refused;
5. a byte-order mark where no mark can stand -- at the start of the text after the mark, or right
   after a CR or LF (a doubled mark, or two marked files joined) -- is refused by name, and so is a
   UTF-16/UTF-32 mark that a header in a different wide layout contradicts;
6. a run of NUL padding after the final ``%E`` record is outside the document and is not read
   (``main`` read the 8-bit and UTF-8/UTF-16-marked ones exactly); any other NUL keeps its refusal;
7. every refusal names the file's own byte offset, the byte-order mark included;
8. a record the parser would read under the wrong columns is refused by name: a ``%R`` row holding
   a non-empty value beyond its ``%F`` columns (a tab inside a field), a ``%F`` line naming one
   column twice, and, inside the tables, a line that is no record (a line break inside a field).

The oracle for an accepted file is independent of the decoder: ``parse_xer_text`` run on the
Python string the test encoded. The property test's oracle needs no decoder internals either:
every text the decoder returns must re-encode, under one candidate encoding, to the exact bytes
(rule 6's padded files, which re-encode to the bytes before their padding, are tested on their own).
"""

from __future__ import annotations

import random
import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from schedule_forensics.importers import ImporterError, decode_xer_bytes, parse_xer, parse_xer_text
from schedule_forensics.importers import xer as xer_module
from schedule_forensics.model import Schedule
from schedule_forensics.web.app import SessionState, create_app
from schedule_forensics.web.routes_session import _parse_upload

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
    assert xer_module._XER_HEADERS  # an empty list would make this loop prove nothing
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
        pytest.param(
            _BOM["utf-8"] + _splice("utf-8", b"\xed\xa0\x80"), "UTF-8", id="bom_utf8_surrogate"
        ),
        pytest.param(
            _BOM["utf-32-le"] + _splice("utf-32-le", (0xD83D).to_bytes(4, "little")),
            "UTF-32-LE",
            id="bom_utf32le_surrogate",
        ),
        pytest.param(
            _splice("utf-32-be", (0xDC00).to_bytes(4, "big")),
            "UTF-32-BE",
            id="utf32be_surrogate_no_mark",
        ),
        pytest.param(
            _BOM["utf-16-be"] + _splice("utf-16-be", b"\xdc\x00\xd8\x3d"),
            "UTF-16-BE",
            id="bom_utf16be_pair_reversed",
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
    # A NUL character, a misplaced mark and a contradicted mark name the byte offset too, never a
    # character index: the PR head said "at character 880" of a NUL that stands at byte 883.
    before, after = _export("Ca\x00fe").split("\x00")
    for codec in ("utf-8", "utf-16-le", "utf-32-be"):
        where = len(_BOM[codec] + before.encode(codec))
        data = _BOM[codec] + (before + "\x00" + after).encode(codec)
        with pytest.raises(ImporterError, match=re.escape(f"(U+0000) at byte offset {where}:")):
            _load(door, tmp_path, data)
    one = _BOM["utf-8"] + _export().encode("utf-8")  # NAME's letters take two to four bytes each
    mark = re.escape(f"(U+FEFF) starting a line at byte offset {len(one)}:")
    with pytest.raises(ImporterError, match=mark):
        _load(door, tmp_path, one + one)
    with pytest.raises(ImporterError, match=re.escape("its header at byte offset 2 is UTF-16-BE")):
        _load(door, tmp_path, _BOM["utf-16-le"] + _export().encode("utf-16-be"))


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


#: Characters a decoder could plausibly drop, fold or rewrite: every C0 control except NUL (CR and
#: LF included -- the decoder splits nothing), DEL, NEL, the Unicode line and paragraph separators,
#: NBSP, a combining accent, compatibility characters, U+FFFD itself and a character beyond the BMP.
_TRICKY = (
    "".join(map(chr, range(1, 0x20)))
    + "\x7f\x85\u2028\u2029\xa0e\u0301\ufb01\u2460\uff21\ufffd\U0001f6a7"
)


@pytest.mark.parametrize(
    ("mark", "codec"),
    [(b"", "utf-8"), *((b"", c) for c in _WIDE), *((bom, c) for c, bom in _BOM.items())],
    ids=lambda v: v.hex() if isinstance(v, bytes) else v,
)
def test_the_decoder_hands_back_every_character_unchanged(mark: bytes, codec: str) -> None:
    # The oracle is the string itself: no parser, no candidate list.
    text = "ERMHDR\t" + _TRICKY + "\r\n%T\tTASK\r\n%E\r\n"
    assert decode_xer_bytes(mark + text.encode(codec)) == text


def test_the_windows_1252_route_hands_back_every_character_it_holds_unchanged() -> None:
    held = "".join(ch for ch in _TRICKY if ch.encode("cp1252", errors="ignore"))
    assert len(held) >= 31 + 2  # the C0 controls, DEL and NBSP at least
    text = "ERMHDR\t" + held + " \xe9\r\n%E\r\n"  # 0xE9 alone is not UTF-8: this is the 1252 route
    data = text.encode("cp1252")
    with pytest.raises(UnicodeDecodeError):
        data.decode("utf-8")
    assert decode_xer_bytes(data) == text


# --- the property: whatever the product accepts is the file's text -------------------------------


def _corpus(seed: int = 557, n: int = 3000) -> list[bytes]:
    """Byte strings around every route: raw bytes under every prefix, and real text encoded."""
    rng = random.Random(seed)
    pieces = [bytes([b]) for b in b"E%T\ta\x00\xe9\x81\x9d\xd8\xdc\xff\xfe\x80"]
    pieces += [b"\r\n", b"\xc3\xa9", b"\xef\xbb\xbf", "Ω".encode(), "🚧".encode()]
    pieces += [bytes([b]) for b in range(256)]  # every byte value, not only the chosen few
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


def _route_the_bytes_name(data: bytes) -> tuple[bytes, str] | None:
    """The (mark, codec) the bytes themselves name, worked out here from the rules' text alone --
    not by the decoder -- or None where they name none. Longest marks first."""
    for codec in ("utf-32-le", "utf-32-be", "utf-8", "utf-16-le", "utf-16-be"):
        if data.startswith(_BOM[codec]):
            return _BOM[codec], codec
    if b"\x00" in data:
        named = {c for c in _WIDE for h in ("ERMHDR", "%T") if data.startswith(h.encode(c))}
        return (b"", named.pop()) if len(named) == 1 else None
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        return b"", "cp1252"
    return b"", "utf-8"


def test_every_accepted_byte_string_is_the_files_text() -> None:
    accepted: set[tuple[bytes, str]] = set()
    refused = 0
    for data in _corpus():
        try:
            text = decode_xer_bytes(data)
        except ImporterError:
            refused += 1
            continue  # any other exception type fails the test: refusals are by name
        assert "\x00" not in text, data
        route = _route_the_bytes_name(data)
        if route is None:  # only trailing NUL padding after a final %E may be accepted here
            body = data.rstrip(b"\x00")
            assert b"\x00" not in body and text == decode_xer_bytes(body), data
            continue
        mark, codec = route
        # the round trip under THE encoding the bytes name -- no other candidate may stand in
        assert mark + text.encode(codec) == data, (route, data)
        if len(data) > len(mark):
            accepted.add(route)
    # never vacuous: every route accepted a non-empty body, and refusals happened too
    assert {c for m, c in accepted if not m} == {"utf-8", "cp1252", *_WIDE}, accepted
    assert {c for m, c in accepted if m} == set(_BOM), accepted
    assert refused > 100


# --- the line splitter: a record ends at CR LF, LF or CR, and nowhere else ---------------------


def _line_ends_beyond_cr_lf() -> list[str]:
    """Every character ``str.splitlines()`` ends a line at besides CR and LF, asked of Python."""
    return [
        ch
        for ch in map(chr, range(0x110000))
        if not 0xD800 <= ord(ch) <= 0xDFFF and ch not in "\r\n" and len(f"a{ch}b".splitlines()) > 1
    ]


@DOORS
def test_a_line_separator_inside_a_field_neither_cuts_the_name_nor_drops_the_row(
    door: str, tmp_path: Path
) -> None:
    # On main str.splitlines() cut a %R row at any of these: the name stopped there and every later
    # field of the row was lost (the task's 80 h duration read 0), on an accepted file.
    separators = _line_ends_beyond_cr_lf()
    assert set(separators) >= {
        "\x0b",
        "\x0c",
        "\x1c",
        "\x1d",
        "\x1e",
        "\x85",
        chr(0x2028),
        chr(0x2029),
    }
    # The oracle: the same export with a plain character where the separator stands.
    expected = parse_xer_text(_export("Schematic_Design")).model_dump(exclude={"source_file"})
    tried = 0
    for sep in separators:
        name = f"Schematic{sep}Design"
        for codec in ("utf-8", "utf-16-le", "cp1252"):
            try:
                data = _export(name).encode(codec)
            except UnicodeEncodeError:
                continue  # Windows-1252 holds no NEL, U+2028 or U+2029
            loaded = _load(door, tmp_path, data)
            assert name in [t.name for t in loaded.tasks], (hex(ord(sep)), codec)
            got = loaded.model_dump(exclude={"source_file"})
            for task in got["tasks"]:
                if task["name"] == name:
                    task["name"] = "Schematic_Design"
            assert got == expected, (hex(ord(sep)), codec)
            tried += 1
    assert tried >= 8 * 2 + 5  # every separator in UTF-8 and UTF-16, the five C0 ones in 1252 too


@DOORS
@pytest.mark.parametrize("ending", ["\n", "\r"], ids=["lf", "cr"])
def test_records_end_at_crlf_lf_or_cr_alike(door: str, ending: str, tmp_path: Path) -> None:
    text = _export()
    assert text.count("\r\n") > 30
    other = text.replace("\r\n", ending)
    loaded = _load(door, tmp_path, other.encode("utf-8"))
    _assert_is_the_files_text(loaded, text, NAME)


# --- a byte-order mark where no mark can stand: doubled, or two files joined (ADR-0559) --------


def _taskpred_first() -> str:
    """The header-less document with its TASKPRED table first: its five links hang on that line."""
    tables = ["%T\t" + block for block in _headerless().split("%T\t")[1:]]
    first = [t.split("\r\n")[0] for t in tables].index("%T\tTASKPRED")
    return "".join([tables[first], *tables[:first], *tables[first + 1 :]])


def _mark_refusal(offset: int) -> str:
    return re.escape(f"byte-order mark (U+FEFF) starting a line at byte offset {offset}:")


@DOORS
@pytest.mark.parametrize("codec", sorted(_BOM))
def test_a_doubled_byte_order_mark_is_refused_by_name(
    door: str, codec: str, tmp_path: Path
) -> None:
    # On the PR head the second mark (UTF-8's own, or U+FEFF after a UTF-16/32 mark) glued itself
    # to the first line's %T tag: TASKPRED vanished from an ACCEPTED file, its 5 links read 0.
    text = _taskpred_first()
    control = _load(door, tmp_path, _BOM[codec] + text.encode(codec))
    _assert_is_the_files_text(control, text, NAME)  # one mark: the unmarked document's own parse
    assert len(control.relationships) == 5
    with pytest.raises(ImporterError, match=_mark_refusal(len(_BOM[codec]))):
        _load(door, tmp_path, _BOM[codec] * 2 + text.encode(codec))


@DOORS
@pytest.mark.parametrize("codec", sorted(_BOM))
@pytest.mark.parametrize("ending", ["\r\n", "\r"], ids=["crlf", "cr"])
def test_two_marked_exports_joined_are_refused_by_name(
    door: str, codec: str, ending: str, tmp_path: Path
) -> None:
    # The second export's mark stands right after the first one's final line break (LF, or CR).
    text = _export().replace("\r\n", ending)
    one = _BOM[codec] + text.encode(codec)
    _assert_is_the_files_text(_load(door, tmp_path, one), text, NAME)  # the control
    with pytest.raises(ImporterError, match=_mark_refusal(len(one))):
        _load(door, tmp_path, one + one)


# --- a byte-order mark that its own header contradicts (ADR-0559) -------------------------------

#: Every (mark, header layout) pair of two different wide encodings, but one: UTF-16-LE's mark
#: before a UTF-32-BE header begins ``FF FE 00 00``, which IS UTF-32-LE's mark.
_CONTRADICTED = [
    (mark, layout)
    for mark in _WIDE
    for layout in _WIDE
    if mark != layout and (mark, layout) != ("utf-16-le", "utf-32-be")
]


@DOORS
@pytest.mark.parametrize(("mark", "layout"), _CONTRADICTED)
@pytest.mark.parametrize("shape", ["export", "headerless"])
def test_a_mark_its_header_contradicts_is_refused_by_name(
    door: str, mark: str, layout: str, shape: str, tmp_path: Path
) -> None:
    # On the PR head: "XER has no PROJECT table" (false), a NUL character, or a code point out of
    # range -- never the cause, which is that the mark and the header disagree.
    text = _export() if shape == "export" else _headerless()
    data = _BOM[mark] + text.encode(layout)
    assert not any(data.startswith(b) for b in _BOM.values() if len(b) > len(_BOM[mark]))
    cause = (
        f"XER's byte-order mark says {mark.upper()} but its header at byte offset "
        f"{len(_BOM[mark])} is {layout.upper()} - refused rather than guessed"
    )
    with pytest.raises(ImporterError, match="^" + re.escape(cause)):
        _load(door, tmp_path, data)


@DOORS
@pytest.mark.parametrize("codec", sorted(_BOM))
def test_a_mark_before_a_comment_first_document_still_establishes_it(
    door: str, codec: str, tmp_path: Path
) -> None:
    # A '#' line is no layout's header: the mark alone names the encoding, as before.
    text = _FIXTURE.read_bytes().decode("ascii").replace("Schematic Design", NAME)
    _assert_is_the_files_text(_load(door, tmp_path, _BOM[codec] + text.encode(codec)), text, NAME)


# --- NUL padding after the final %E record is outside the document (ADR-0559) ------------------

_ROUTES: tuple[tuple[bytes, str], ...] = (
    (b"", "utf-8"),
    (b"", "cp1252"),
    *((b"", codec) for codec in _WIDE),
    *((bom, codec) for codec, bom in sorted(_BOM.items())),
)


@DOORS
@pytest.mark.parametrize(
    ("mark", "codec"), _ROUTES, ids=[f"{'mark-' if m else ''}{c}" for m, c in _ROUTES]
)
@pytest.mark.parametrize("end", ["%E\r\n", "%E", "%E\r\n\r\n"], ids=["crlf", "bare", "blank"])
def test_nul_padding_after_the_end_record_is_not_read(
    door: str, mark: bytes, codec: str, end: str, tmp_path: Path
) -> None:
    # main @ bb33bd23 read the 8-bit ones and those with a UTF-8 or UTF-16 mark exactly (its parser
    # stops at %E; it read no BOM-less wide or UTF-32 file at all); the PR head refused every one,
    # an 8-bit one with the false cause "encoding cannot be established".
    name = NAME_1252 if codec == "cp1252" else NAME
    text = _export(name)
    assert text.endswith("\r\n%E\r\n")
    text = text[: -len("%E\r\n")] + end
    padded = mark + text.encode(codec) + b"\x00" * 8  # whole code units in every layout
    _assert_is_the_files_text(_load(door, tmp_path, padded), text, name)


def _without_end(text: str) -> str:
    assert text.endswith("\r\n%E\r\n")
    return text[: -len("%E\r\n")]


def _nul_padding_refusals() -> list[tuple[bytes, str]]:
    """Inputs whose NUL bytes are not padding after the final %E record, and today's refusal."""
    no_end = _without_end(_export())
    tag_mid_line = no_end[: -len("\r\n")] + "%E\r\n"  # '%E' ends a record; it starts no line
    inner_nul = _export("Ca\x00fe")
    head = inner_nul[: inner_nul.index("\x00")]
    bom = _BOM["utf-16-le"]

    def wide(text: str) -> int:  # the byte offset where ``text`` ends, the mark included
        return len(bom + text.encode("utf-16-le"))

    nul_byte = "XER encoding cannot be established: a NUL byte at offset {}, no byte-order mark"
    nul_char = "XER read as UTF-16-LE holds a NUL character (U+0000) at byte offset {}:"
    eight = b"\x00" * 8
    return [
        (no_end.encode() + eight, nul_byte.format(len(no_end.encode()))),
        (tag_mid_line.encode() + eight, nul_byte.format(len(tag_mid_line.encode()))),
        (inner_nul.encode() + eight, nul_byte.format(len(head.encode()))),
        (_export().encode() + eight + b"x", nul_byte.format(len(_export().encode()))),
        (bom + no_end.encode("utf-16-le") + eight, nul_char.format(wide(no_end))),
        (bom + tag_mid_line.encode("utf-16-le") + eight, nul_char.format(wide(tag_mid_line))),
        (bom + inner_nul.encode("utf-16-le") + eight, nul_char.format(wide(head))),
        (  # 3 bytes: one U+0000 and half a code unit -- the decode fails before any padding rule
            bom + _export().encode("utf-16-le") + b"\x00" * 3,
            f"XER is not valid UTF-16-LE at byte offset {wide(_export()) + 2} (truncated data)",
        ),
    ]


@DOORS
@pytest.mark.parametrize(
    ("data", "cause"),
    _nul_padding_refusals(),
    ids=[
        "8bit_no_end_record",
        "8bit_end_tag_mid_line",
        "8bit_nul_before_padding",
        "8bit_text_after_padding",
        "wide_no_end_record",
        "wide_end_tag_mid_line",
        "wide_nul_before_padding",
        "wide_partial_code_unit",
    ],
)
def test_any_other_nul_keeps_its_refusal(
    door: str, data: bytes, cause: str, tmp_path: Path
) -> None:
    with pytest.raises(ImporterError, match="^" + re.escape(cause)):
        _load(door, tmp_path, data)


# --- a record the parser would read under the wrong columns is refused by name (ADR-0559) ------


def _task_row_number(text: str, needle: str) -> int:
    """The 1-based number, within the TASK table, of the ``%R`` row that holds ``needle``."""
    block = text.split("%T\tTASK\r\n", 1)[1].split("%T\t", 1)[0]
    rows = [line for line in block.split("\r\n") if line.startswith("%R\t")]
    return next(number for number, row in enumerate(rows, start=1) if needle in row)


@DOORS
@pytest.mark.parametrize("codec", ["utf-8", "utf-16-le", "cp1252"])
@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("\tSchematic Design\t", "\tSchematic\tDesign\t"),
        ("\tConstruction\tTT_Task\t", "\tConstruc\ttion\tTT_Task\t"),
    ],
    ids=["first_row", "third_row"],
)
def test_a_tab_inside_a_field_is_refused_by_name_not_read_shifted(
    door: str, codec: str, old: str, new: str, tmp_path: Path
) -> None:
    # On the PR head the first row's shift was ACCEPTED -- the name cut at the tab ("Schematic"),
    # every later column read one place to the right -- and the third row's was refused with a
    # cause that is not the file's ("unparseable number: 'CP_Phys'").
    text = _export("Schematic Design")
    assert text.count(old) == 1
    shifted = text.replace(old, new)
    number = _task_row_number(shifted, "\t" + new.split("\t")[1] + "\t")
    cause = f"XER table TASK row {number} holds a value beyond the 18 columns its %F line names"
    with pytest.raises(ImporterError, match="^" + re.escape(cause)):
        _load(door, tmp_path, shifted.encode(codec))


@DOORS
@pytest.mark.xfail(strict=True, raises=pytest.fail.Exception, reason="residual, ADR-0559")
def test_a_tab_inside_a_field_of_a_row_ending_in_empty_values_is_not_yet_refused(
    door: str, tmp_path: Path
) -> None:
    # The residual of the rule above, measured: a row whose last values are empty pushes only an
    # empty value past its columns, which reads exactly like a trailing tab -- so this rule ACCEPTS
    # it, shifted: the name "Permit", the remaining duration 960 -> 2400 minutes, the constraint
    # MSO -> ASAP, 40 % complete -> 100 %. Strict: once a rule refuses it, the mark must come off.
    shifted = _export().replace("\tPermitting\t", "\tPermit\tting\t")
    with pytest.raises(ImporterError):
        _load(door, tmp_path, shifted.encode("utf-8"))


@DOORS
def test_trailing_empty_values_beyond_the_columns_are_read_as_nothing(
    door: str, tmp_path: Path
) -> None:
    # A trailing tab adds an empty value past the last column: no value moves, nothing is lost.
    text = _export()
    padded = "\r\n".join(
        line + "\t\t" if line.startswith("%R\t") else line for line in text.split("\r\n")
    )
    assert padded.count("\t\t\r\n") > 20
    _assert_is_the_files_text(_load(door, tmp_path, padded.encode("utf-8")), text, NAME)


@DOORS
def test_a_column_named_twice_is_refused_by_name(door: str, tmp_path: Path) -> None:
    # On the PR head the later column won: every task's name read its duration ("80", "40", ...)
    # on an ACCEPTED file.
    text = _export()
    assert text.count("\ttarget_drtn_hr_cnt\t") == 1
    twice = text.replace("\ttarget_drtn_hr_cnt\t", "\ttask_name\t")
    cause = "XER table TASK names the column 'task_name' more than once in its %F line"
    with pytest.raises(ImporterError, match="^" + re.escape(cause)):
        _load(door, tmp_path, twice.encode("utf-8"))


def _line_number(text: str, at: int) -> int:
    """The 1-based line of ``text`` that character ``at`` stands on (CR LF, LF and CR end one)."""
    return 1 + text[:at].replace("\r\n", "\n").replace("\r", "\n").count("\n")


@DOORS
@pytest.mark.parametrize(
    "name",
    ["Schematic\nDesign", "Schematic\rDesign", "Schematic\r\nDesign", "Schematic Design\n"],
    ids=["lf", "cr", "crlf", "lf_ending_the_field"],
)
def test_a_line_break_inside_a_field_is_refused_by_name_not_read_cut(
    door: str, name: str, tmp_path: Path
) -> None:
    # On the PR head this was ACCEPTED: the record cut at the break -- the name read "Schematic"
    # (the whole name when the break ends the field), the rest of the row padded with blanks, the
    # 80 h duration read 0.
    text = _export(name)
    rest = text.index(name) + max(name.rfind("\r"), name.rfind("\n")) + 1  # what the break cut off
    number = _line_number(text, rest)
    cause = f"XER line {number} (table TASK) is not a %T, %F, %R or %E record"
    with pytest.raises(ImporterError, match="^" + re.escape(cause)):
        _load(door, tmp_path, text.encode("utf-8"))


@DOORS
def test_a_line_that_is_no_record_inside_the_tables_is_refused_by_name(
    door: str, tmp_path: Path
) -> None:
    text = _export()
    at = text.index("%T\tTASK\r\n")
    noted = text[:at] + "# a note\r\n" + text[at:]
    cause = f"XER line {_line_number(noted, at)} (table RSRC) is not a %T, %F, %R or %E record"
    with pytest.raises(ImporterError, match="^" + re.escape(cause)):
        _load(door, tmp_path, noted.encode("utf-8"))


@DOORS
def test_blank_lines_between_records_are_still_skipped(door: str, tmp_path: Path) -> None:
    text = _export()
    doubled = text.replace("\r\n", "\r\n\r\n")
    _assert_is_the_files_text(_load(door, tmp_path, doubled.encode("utf-8")), text, NAME)


@DOORS
def test_nothing_after_the_end_record_is_read(door: str, tmp_path: Path) -> None:
    text = _export()
    after = text + "not a record\r\n%R\t1\r\n"
    _assert_is_the_files_text(_load(door, tmp_path, after.encode("utf-8")), text, NAME)


# --- each new refusal reaches the operator by name (the page shows 160 characters) -------------


def _page_cases() -> list[tuple[bytes, str]]:
    bom16 = _BOM["utf-16-le"]
    inner = _export("Ca\x00fe")
    head = inner[: inner.index("\x00")]
    return [
        (_BOM["utf-8"] * 2 + _export().encode(), "byte-order mark (U+FEFF) starting a line"),
        (bom16 + _export().encode("utf-16-be"), "byte-order mark says UTF-16-LE but its header"),
        (
            bom16 + inner.encode("utf-16-le"),
            f"NUL character (U+0000) at byte offset {len(bom16 + head.encode('utf-16-le'))}",
        ),
        (
            _export("Schematic\tDesign").encode(),
            "XER table TASK row 1 holds a value beyond the 18 columns its %F line names",
        ),
        (
            _export().replace("\ttarget_drtn_hr_cnt\t", "\ttask_name\t").encode(),
            "XER table TASK names the column",
        ),
        (
            _export("Schematic\nDesign").encode(),
            "(table TASK) is not a %T, %F, %R or %E record",
        ),
    ]


@pytest.mark.parametrize(
    ("data", "cause"),
    _page_cases(),
    ids=["doubled_mark", "mark_contradicted", "nul_offset", "tab", "column_twice", "line_break"],
)
def test_each_new_refusal_reaches_the_page_by_name(data: bytes, cause: str) -> None:
    st = SessionState()
    client = TestClient(create_app(st))
    resp = client.post("/upload", files=[("files", ("case.xer", data, "application/octet-stream"))])
    assert resp.status_code == 200
    assert cause in resp.text
    assert not st.schedules
