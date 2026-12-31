"""ADR-0558: an MSPDI file's text is UTF-8 or UTF-16 where its bytes establish it, and every
other file is refused by name — never read through replacement characters.

Before ADR-0558 every route that turns MSPDI bytes into text — a file opened (``parse_mspdi``), a
file uploaded (``_parse_upload``, today in ``web/routes_session.py``) and the converter's output
(``parse_mpp``) — decoded them as ``utf-8-sig`` with ``errors="replace"``. Measured on ``main``
@ ``bb33bd23`` with a task named 'Café':

- UTF-16 with no byte-order mark (declared UTF-16, declaring nothing, or with no declaration) was
  READ GARBLED: 'Caf뿯½' little-endian, 'Cafï뾽' big-endian. The decode turned é into U+FFFD and
  left a NUL after every ASCII character; ``pyexpat`` re-encoded that ``str`` as UTF-8 and expat
  re-sniffed the ``00`` among its first two bytes as UTF-16.
- Latin-1 bytes declared ISO-8859-1 and windows-1252 bytes, declared or not, were READ GARBLED
  ('Caf�'): audit finding A0923-IMP-004.
- UTF-16 with a mark and every UTF-32 form were refused only as "malformed ... invalid token".
- UTF-8 bytes declared ISO-8859-1 were read as 'Café', though by their declaration they say 'CafÃ©'.

Now one decoder, :func:`~schedule_forensics.importers.mspdi.decode_mspdi_bytes`, serves all three
routes: a mark decides; with no mark a ``00`` among the first two bytes is UTF-16, read only when
the XML declaration names UTF-16 (XML 1.0 §4.3.3 reads an entity with neither a mark nor an
encoding declaration as UTF-8); otherwise UTF-8, with US-ASCII / ISO-8859-1 read only as the ASCII
on which all three agree; UTF-32, any other declared encoding, a declaration that contradicts the
mark or that XML 1.0's grammar cannot read, and an undecodable byte are refused by name, with the
remedy. :func:`~schedule_forensics.importers.mspdi.parse_mspdi_text` refuses a NUL, the one way a
``str`` makes expat re-sniff it.

The oracle of every read is the Python ``str`` the fixture's bytes were encoded FROM — independent
of the code under test. Every fixture is built in code; no schedule file is committed (the
pre-commit CUI guard sniffs schedule content). Each test names how it was seen red.
"""

from __future__ import annotations

import ast
import gzip
import re
import types
from collections.abc import Callable
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import schedule_forensics.importers as importers
from schedule_forensics.importers import ImporterError, mpp_mpxj, mspdi, parse_mpp
from schedule_forensics.importers.mspdi import parse_mspdi, parse_mspdi_text
from schedule_forensics.model.schedule import Schedule
from schedule_forensics.web.app import SessionState, create_app
from schedule_forensics.web.routes_session import _parse_upload

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "src" / "schedule_forensics"
NS = 'xmlns="http://schemas.microsoft.com/project"'

#: é, Ω, 中, an astral character (two UTF-16 code units) and 'Ã©' — what é's two UTF-8 bytes read
#: as in ISO-8859-1. A read must return this name exactly: never garbled, never "repaired".
NAME = "Caf\u00e9 \u03a9 \u4e2d \U0001f600 \u00c3\u00a9"
#: the same name as an all-ASCII document spells it: numeric character references
NAME_AS_ASCII = "".join(c if c < "\x80" else f"&#{ord(c)};" for c in NAME)
#: a name windows-1252 can encode (audit finding A0923-IMP-004's)
CP1252_NAME = "Caf\u00e9 fa\u00e7ade \u2013 M\u00fcller\u2019s pour"

UTF8_MARK, BE_MARK, LE_MARK = b"\xef\xbb\xbf", b"\xfe\xff", b"\xff\xfe"

#: every refusal ends by telling the analyst what to do
RESAVE = "Save it as XML again from Microsoft Project, which writes UTF-8."


def _document(declaration: str, name: str = NAME) -> str:
    return (
        f"{declaration}<Project {NS}><Title>T</Title><StartDate>2026-03-02T08:00:00</StartDate>"
        f"<Tasks><Task><UID>1</UID><Name>{name}</Name></Task></Tasks></Project>"
    )


def _declared(encoding: str | None) -> str:
    """An XML declaration naming ``encoding`` — for ``None``, one that names no encoding."""
    if encoding is None:
        return '<?xml version="1.0"?>'
    return f'<?xml version="1.0" encoding="{encoding}"?>'


def _decode(data: bytes) -> str:
    """The decoder under test, looked up when called: on the unfixed tree it does not exist, and
    each test that needs it goes red by itself instead of the whole module failing to import."""
    decoder: Callable[[bytes], str] = mspdi.decode_mspdi_bytes  # type: ignore[attr-defined,unused-ignore]
    return decoder(data)


def _ucs4(text: str, order: tuple[int, int, int, int]) -> bytes:
    """``text`` as UCS-4 in one of the unusual octet orders (2143, 3412), which Python has no
    codec for: each big-endian four-byte unit, permuted."""
    big = text.encode("utf-32-be")
    return b"".join(bytes(big[i + j] for j in order) for i in range(0, len(big), 4))


# --- the routes a file's bytes take to the text API ----------------------------------------------

Route = Callable[[bytes, Path, pytest.MonkeyPatch], Schedule]


def _via_file(data: bytes, tmp_path: Path, _monkeypatch: pytest.MonkeyPatch) -> Schedule:
    path = tmp_path / "schedule.xml"
    path.write_bytes(data)
    return parse_mspdi(path)


def _via_upload(data: bytes, _tmp_path: Path, _monkeypatch: pytest.MonkeyPatch) -> Schedule:
    return _parse_upload("schedule.xml", data)


def _via_converter(data: bytes, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Schedule:
    """``parse_mpp`` with the conversion itself faked: the "converter" writes ``data`` as its
    MSPDI output, and what ``parse_mpp`` does with those bytes is what is under test."""

    def _convert(_source: Path, output: Path, _cap: object, _work_dir: Path) -> None:
        Path(output).write_bytes(data)

    available = types.SimpleNamespace(available=True, reason="")
    monkeypatch.setattr(mpp_mpxj, "mpp_capability", lambda: available)
    monkeypatch.setattr(mpp_mpxj, "_convert", _convert)
    source = tmp_path / "schedule.mpp"
    source.write_bytes(b"never read: the conversion is faked")
    return parse_mpp(source)


def _via_decoder(data: bytes, _tmp_path: Path, _monkeypatch: pytest.MonkeyPatch) -> Schedule:
    """The public pair any caller can use: the decoder, then the text API."""
    return parse_mspdi_text(_decode(data))


ROUTES: dict[str, Route] = {
    "file": _via_file,
    "upload": _via_upload,
    "converter": _via_converter,
    "decoder": _via_decoder,
}


# --- what is read, and the text it is read as ----------------------------------------------------


def _read(text: str, codec: str, mark: bytes = b"") -> tuple[bytes, str]:
    """(the file's bytes, the text they must decode to — the ``str`` they were made from)."""
    return mark + text.encode(codec), text


READ: dict[str, tuple[bytes, str]] = {
    "UTF-8, no declaration": _read(_document(""), "utf-8"),
    "UTF-8, a declaration naming no encoding": _read(_document(_declared(None)), "utf-8"),
    "UTF-8, declared UTF-8": _read(_document(_declared("UTF-8")), "utf-8"),
    "UTF-8, declared utf-8": _read(_document(_declared("utf-8")), "utf-8"),
    "UTF-8 with a mark, declared UTF-8": _read(_document(_declared("UTF-8")), "utf-8", UTF8_MARK),
    "UTF-8 with a mark, no declaration": _read(_document(""), "utf-8", UTF8_MARK),
    # expat passes over a second mark, as it did before: the text keeps it, the name is read
    "UTF-8 with two marks": _read("\ufeff" + _document(_declared("UTF-8")), "utf-8", UTF8_MARK),
    "UTF-8, a declaration in single quotes with standalone and odd spacing": _read(
        _document("<?xml  version = '1.0'\tencoding='UTF-8'\r\n standalone='yes' ?>"), "utf-8"
    ),
    "UTF-8 after a processing instruction that is not a declaration": _read(
        _document('<?xml-stylesheet href="s.xsl"?>'), "utf-8"
    ),
    "UTF-16 LE with a mark, declared UTF-16": _read(
        _document(_declared("UTF-16")), "utf-16-le", LE_MARK
    ),
    "UTF-16 BE with a mark, declared UTF-16": _read(
        _document(_declared("UTF-16")), "utf-16-be", BE_MARK
    ),
    "UTF-16 LE with a mark, no declaration": _read(_document(""), "utf-16-le", LE_MARK),
    "UTF-16 BE with a mark, a declaration naming no encoding": _read(
        _document(_declared(None)), "utf-16-be", BE_MARK
    ),
    "UTF-16 LE with a mark, declared UTF-16LE": _read(
        _document(_declared("UTF-16LE")), "utf-16-le", LE_MARK
    ),
    "UTF-16 BE with a mark, declared UTF-16BE": _read(
        _document(_declared("UTF-16BE")), "utf-16-be", BE_MARK
    ),
    "UTF-16 LE, no mark, declared UTF-16": _read(_document(_declared("UTF-16")), "utf-16-le"),
    "UTF-16 BE, no mark, declared UTF-16": _read(_document(_declared("UTF-16")), "utf-16-be"),
    "UTF-16 LE, no mark, declared UTF-16LE": _read(_document(_declared("UTF-16LE")), "utf-16-le"),
    "UTF-16 BE, no mark, declared utf-16be": _read(_document(_declared("utf-16be")), "utf-16-be"),
    "ASCII declared US-ASCII, the name as character references": _read(
        _document(_declared("US-ASCII"), NAME_AS_ASCII), "ascii"
    ),
    "ASCII declared ISO-8859-1, the name as character references": _read(
        _document(_declared("ISO-8859-1"), NAME_AS_ASCII), "ascii"
    ),
}

#: READ cases ``main`` already read correctly — the no-regression pins (UTF-8 and ASCII)
READ_ON_MAIN = {key for key in READ if key.startswith(("UTF-8", "ASCII"))}


@pytest.mark.parametrize("case", list(READ))
def test_the_decoder_returns_exactly_the_text_the_bytes_were_made_from(case: str) -> None:
    """``decode_mspdi_bytes`` gives back the very ``str`` the fixture was encoded from (a mark is
    not part of the text). Seen red on the unfixed tree for every case: the decoder did not
    exist (``AttributeError``)."""
    data, text = READ[case]
    assert _decode(data) == text


@pytest.mark.parametrize("route", list(ROUTES))
@pytest.mark.parametrize("case", list(READ))
def test_a_task_name_is_read_exactly_on_every_route(
    case: str, route: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The name comes back exactly — é, Ω, 中, an astral character, and 'Ã©' unrepaired — on every
    route. Seen red on the unfixed tree, file / upload / converter: the four no-mark UTF-16
    forms GARBLED the name ('Caf뿯½ …' / 'Cafï뾽 …'), the six marked UTF-16 forms were refused as
    "malformed … invalid token"; the UTF-8 and ASCII forms read exactly (no-regression pins).
    Every ``decoder`` case red: the decoder did not exist."""
    data, _text = READ[case]
    schedule = ROUTES[route](data, tmp_path, monkeypatch)
    assert [task.name for task in schedule.tasks] == [NAME]


# --- what is refused, and by what name -----------------------------------------------------------

_UTF32 = re.escape("MSPDI in UTF-32 is refused: this importer reads UTF-8 and UTF-16.")
_NO_MARK = "MSPDI in UTF-16 without a byte-order mark must declare UTF-16"
_UNREADABLE = re.escape("MSPDI whose XML declaration cannot be read is refused.")
#: a declared name longer than a refusal repeats (20 characters), and how a refusal shows it
LONG_NAME = "x-an-encoding-name-forty-characters-long"
LONG_NAME_SHOWN = "x-an-encoding-nam..."


def _no_mark(tail: str) -> str:
    return re.escape(f"{_NO_MARK}{tail}.")


def _declares(name: str, rest: str = " is refused: only UTF-8 and UTF-16 are read.") -> str:
    return re.escape(f"MSPDI declaring the encoding '{name}'{rest}")


def _ascii_only(name: str, data: bytes, byte: int) -> str:
    """The ASCII-only refusal, its offset found independently: the first byte >= 0x80."""
    offset = next(i for i, b in enumerate(data) if b >= 0x80)
    assert data[offset] == byte, "the fixture's first non-ASCII byte is not the one meant"
    rest = f" is read only as ASCII; byte {offset} is 0x{byte:02X}."
    return _declares(name, rest)


def _contradicted(mark: str, name: str) -> str:
    return re.escape(f"MSPDI with a {mark} byte-order mark declaring '{name}' is refused.")


def _invalid(codec: str, offset: int) -> str:
    return re.escape(f"MSPDI is not valid {codec} at byte {offset}.")


def _cp1252(declaration: str) -> bytes:
    return _document(declaration, CP1252_NAME).encode("cp1252")


def _with_bad_utf8_byte() -> bytes:
    return UTF8_MARK + _document(_declared("UTF-8"), "Caf\u00e9").encode("cp1252")


def _with_lone_surrogate() -> tuple[bytes, int]:
    text = _document(_declared("UTF-16"), "Caf\ud800x")
    # every character before the surrogate is in the BMP: two bytes each, after the 2-byte mark
    return LE_MARK + text.encode("utf-16-le", "surrogatepass"), 2 + 2 * text.index("\ud800")


_SURROGATE_DATA, _SURROGATE_AT = _with_lone_surrogate()
_SHORT_BY_A_BYTE = _document(_declared("UTF-16")).encode("utf-16-be") + b"\x00"
_LATIN1 = _document(_declared("ISO-8859-1"), "Caf\u00e9").encode("latin-1")
_UTF8_AS_LATIN1 = _document(_declared("ISO-8859-1")).encode("utf-8")
_UTF8_AS_ASCII = _document(_declared("US-ASCII")).encode("utf-8")

REFUSE: dict[str, tuple[bytes, str]] = {
    "UTF-32 LE with a mark": (
        b"\xff\xfe\x00\x00" + _document(_declared("UTF-32")).encode("utf-32-le"),
        _UTF32,
    ),
    "UTF-32 BE with a mark": (
        b"\x00\x00\xfe\xff" + _document(_declared("UTF-32")).encode("utf-32-be"),
        _UTF32,
    ),
    "UTF-32 LE, no mark": (_document(_declared("UTF-32")).encode("utf-32-le"), _UTF32),
    "UTF-32 BE, no mark": (_document(_declared("UTF-32")).encode("utf-32-be"), _UTF32),
    "UCS-4 in octet order 2143": (_ucs4(_document(""), (1, 0, 3, 2)), _UTF32),
    "UCS-4 in octet order 3412": (_ucs4(_document(""), (2, 3, 0, 1)), _UTF32),
    "UTF-16 LE, no mark, no declaration": (
        _document("").encode("utf-16-le"),
        _no_mark("; it has no XML declaration"),
    ),
    "UTF-16 BE, no mark, no declaration": (
        _document("").encode("utf-16-be"),
        _no_mark("; it has no XML declaration"),
    ),
    "UTF-16 LE, no mark, a declaration naming no encoding": (
        _document(_declared(None)).encode("utf-16-le"),
        _no_mark("; it declares no encoding"),
    ),
    "UTF-16 BE, no mark, a declaration naming no encoding": (
        _document(_declared(None)).encode("utf-16-be"),
        _no_mark("; it declares no encoding"),
    ),
    "UTF-16 BE, no mark, declared UTF-8": (
        _document(_declared("UTF-8")).encode("utf-16-be"),
        _no_mark(", not 'UTF-8'"),
    ),
    "UTF-16 LE, no mark, declared UTF-16BE": (
        _document(_declared("UTF-16BE")).encode("utf-16-le"),
        _no_mark("; 'UTF-16BE' is the wrong order"),
    ),
    "UTF-16 BE, no mark, declared UTF-16LE": (
        _document(_declared("UTF-16LE")).encode("utf-16-be"),
        _no_mark("; 'UTF-16LE' is the wrong order"),
    ),
    "windows-1252 bytes, declared windows-1252": (
        _cp1252(_declared("windows-1252")),
        _declares("windows-1252"),
    ),
    "ASCII bytes, declared windows-1252": (
        _document(_declared("windows-1252"), "Cafe").encode("ascii"),
        _declares("windows-1252"),
    ),
    "Shift_JIS bytes, declared Shift_JIS": (
        _document(_declared("Shift_JIS"), "\u4e2d").encode("shift_jis"),
        _declares("Shift_JIS"),
    ),
    "ASCII bytes, declared UTF-7": (  # +AOk- is UTF-7 for é
        _document(_declared("UTF-7"), "Caf+AOk-").encode("ascii"),
        _declares("UTF-7"),
    ),
    "UTF-8 bytes, declared UTF-16": (
        _document(_declared("UTF-16")).encode("utf-8"),
        _declares("UTF-16", " is refused: its bytes are not UTF-16."),
    ),
    "UTF-8 bytes, declared UTF-32": (
        _document(_declared("UTF-32")).encode("utf-8"),
        _declares("UTF-32"),
    ),
    "Latin-1 bytes, declared ISO-8859-1": (_LATIN1, _ascii_only("ISO-8859-1", _LATIN1, 0xE9)),
    "UTF-8 bytes, declared ISO-8859-1": (  # its two bytes for é read as Ã©
        _UTF8_AS_LATIN1,
        _ascii_only("ISO-8859-1", _UTF8_AS_LATIN1, 0xC3),
    ),
    "UTF-8 bytes, declared US-ASCII": (
        _UTF8_AS_ASCII,
        _ascii_only("US-ASCII", _UTF8_AS_ASCII, 0xC3),
    ),
    "UTF-8 mark, declared windows-1252": (
        UTF8_MARK + _document(_declared("windows-1252")).encode("utf-8"),
        _contradicted("UTF-8", "windows-1252"),
    ),
    "UTF-8 mark, declared ISO-8859-1": (
        UTF8_MARK + _document(_declared("ISO-8859-1")).encode("utf-8"),
        _contradicted("UTF-8", "ISO-8859-1"),
    ),
    "UTF-8 mark, declared UTF-16": (
        UTF8_MARK + _document(_declared("UTF-16")).encode("utf-8"),
        _contradicted("UTF-8", "UTF-16"),
    ),
    "UTF-8 with two marks, declared windows-1252": (
        UTF8_MARK + UTF8_MARK + _document(_declared("windows-1252")).encode("utf-8"),
        _contradicted("UTF-8", "windows-1252"),
    ),
    "UTF-16 LE mark, declared UTF-8": (
        LE_MARK + _document(_declared("UTF-8")).encode("utf-16-le"),
        _contradicted("UTF-16 little-endian", "UTF-8"),
    ),
    "UTF-16 BE mark, declared UTF-16LE": (
        BE_MARK + _document(_declared("UTF-16LE")).encode("utf-16-be"),
        _contradicted("UTF-16 big-endian", "UTF-16LE"),
    ),
    "windows-1252 bytes, no declaration": (
        _cp1252(""),
        _invalid("UTF-8", _cp1252("").index(b"\xe9")),
    ),
    "windows-1252 bytes, declared UTF-8 (A0923-IMP-004's sibling)": (
        _cp1252(_declared("UTF-8")),
        _invalid("UTF-8", _cp1252(_declared("UTF-8")).index(b"\xe9")),
    ),
    "UTF-8 mark, then a byte UTF-8 cannot decode": (
        _with_bad_utf8_byte(),
        _invalid("UTF-8", _with_bad_utf8_byte().index(b"\xe9")),
    ),
    "UTF-16 LE mark, a lone surrogate": (
        _SURROGATE_DATA,
        _invalid("UTF-16 little-endian", _SURROGATE_AT),
    ),
    "UTF-16 BE, no mark, declared UTF-16, a byte short": (
        _SHORT_BY_A_BYTE,
        _invalid("UTF-16 big-endian", len(_SHORT_BY_A_BYTE) - 1),
    ),
    "a declared name too long to repeat whole": (
        _document(_declared(LONG_NAME)).encode("utf-8"),
        _declares(LONG_NAME_SHOWN),
    ),
    "UTF-16 LE mark, a declared name too long to repeat whole": (
        LE_MARK + _document(_declared(LONG_NAME)).encode("utf-16-le"),
        _contradicted("UTF-16 little-endian", LONG_NAME_SHOWN),
    ),
    "UTF-16 BE, no mark, a declared name too long to repeat whole": (
        _document(_declared(LONG_NAME)).encode("utf-16-be"),
        _no_mark(f", not '{LONG_NAME_SHOWN}'"),
    ),
    "a declaration whose encoding is not quoted": (
        _document('<?xml version="1.0" encoding=UTF-8?>').encode("utf-8"),
        _UNREADABLE,
    ),
    "a declaration with the encoding before the version": (
        _document('<?xml encoding="UTF-8" version="1.0"?>').encode("utf-8"),
        _UNREADABLE,
    ),
    "a declaration of version 2.0": (
        _document('<?xml version="2.0" encoding="UTF-8"?>').encode("utf-8"),
        _UNREADABLE,
    ),
    "a declaration never closed": (
        _document('<?xml version="1.0" encoding="UTF-8"').encode("utf-8"),
        _UNREADABLE,
    ),
    "a declaration with nothing in it": (_document("<?xml?>").encode("utf-8"), _UNREADABLE),
    "a declaration with mismatched quotes": (
        _document("<?xml version='1.0\" ?>").encode("utf-8"),
        _UNREADABLE,
    ),
    "a declaration with standalone='maybe'": (
        _document('<?xml version="1.0" standalone="maybe"?>').encode("utf-8"),
        _UNREADABLE,
    ),
    "a declaration whose encoding name starts with a digit": (
        _document('<?xml version="1.0" encoding="8859-1"?>').encode("utf-8"),
        _UNREADABLE,
    ),
    "an unreadable declaration in UTF-16 with a mark": (
        LE_MARK + _document('<?xml version="1.0" encoding=UTF-16?>').encode("utf-16-le"),
        _UNREADABLE,
    ),
    "an unreadable declaration in UTF-16 without a mark": (
        _document('<?xml version="1.0" encoding=UTF-16?>').encode("utf-16-be"),
        _UNREADABLE,
    ),
}


@pytest.mark.parametrize("case", list(REFUSE))
def test_the_decoder_refuses_by_name(case: str) -> None:
    """Each situation by its own words, then the remedy. Seen red on the unfixed tree for every
    case: the decoder did not exist (``AttributeError``)."""
    data, phrase = REFUSE[case]
    with pytest.raises(ImporterError, match=f"^{phrase} {re.escape(RESAVE)}$"):
        _decode(data)


@pytest.mark.parametrize("route", list(ROUTES))
@pytest.mark.parametrize("case", list(REFUSE))
def test_a_file_is_refused_by_name_on_every_route(
    case: str, route: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Every route refuses by the same name. Seen red on the unfixed tree, file / upload /
    converter alike, for all 46 cases: 14 were READ GARBLED (UTF-16 without a mark,
    windows-1252, Latin-1, Shift_JIS, an undecodable byte), 11 were READ as UTF-8 with the
    declaration ignored, 21 were refused by expat as "malformed …" — none by its name. Every
    ``decoder`` case red: the decoder did not exist."""
    data, phrase = REFUSE[case]
    with pytest.raises(ImporterError, match=f"^{phrase} {re.escape(RESAVE)}$"):
        ROUTES[route](data, tmp_path, monkeypatch)


def test_an_upload_named_mspdi_is_decoded_alike() -> None:
    """``_parse_upload`` takes ``.mspdi`` as well as ``.xml``. Seen red on the unfixed tree:
    refused as "malformed … invalid token" (the mark decoded as two U+FFFD)."""
    data = LE_MARK + _document(_declared("UTF-16")).encode("utf-16-le")
    assert [task.name for task in _parse_upload("schedule.mspdi", data).tasks] == [NAME]


@pytest.mark.parametrize("case", list(REFUSE))
def test_every_refusal_is_one_line_the_upload_notice_shows_whole(case: str) -> None:
    """The upload's notice shows a refusal's first line, cut at 160 characters (the upload loop of
    ``web/routes_session.py``): every encoding refusal is one line that fits — a declared name is
    repeated to 20 characters at most — so the analyst always reads the remedy. Seen red on the
    unfixed tree (no decoder), and on the first draft of the fix for the three long-name cases (it
    repeated a declared name whole: 1,100+ characters for a 1,000-character name)."""
    data, _phrase = REFUSE[case]
    with pytest.raises(ImporterError) as caught:
        _decode(data)
    message = str(caught.value)
    assert "\n" not in message
    assert len(message) <= 160, (len(message), message)


@pytest.mark.parametrize(
    ("case", "length"),
    [
        ("a declared name too long to repeat whole", 160),
        ("UTF-16 LE mark, a declared name too long to repeat whole", 159),
        ("UTF-16 BE, no mark, a declared name too long to repeat whole", 155),
    ],
)
def test_the_upload_notice_shows_the_whole_refusal(case: str, length: int) -> None:
    """End to end: the longest refusals (160, 159 and 155 characters) reach the analyst whole,
    remedy and all, through ``POST /upload``, and nothing is loaded — the 160-character one
    pins the notice's cut to the limit the one-line test holds every refusal to. Seen red on
    the unfixed tree: the first and third files were LOADED (no notice named them: the
    declaration was ignored, the third's name garbled); the second's notice read
    "schedule.xml: malformed MSPDI XML: not well-formed (invalid token): line 1, column 0"."""
    data, phrase = REFUSE[case]
    state = SessionState()
    client = TestClient(create_app(state))
    client.post(
        "/upload", files={"files": ("schedule.xml", data, "text/xml")}, follow_redirects=False
    )
    notices = [e for e in (state.flash.errors if state.flash else ()) if "schedule.xml" in e]
    assert len(notices) == 1, (notices, list(state.schedules))
    assert re.fullmatch(rf"schedule\.xml: {phrase} {re.escape(RESAVE)}", notices[0]), notices
    assert len(notices[0]) == len("schedule.xml: ") + length
    assert not state.schedules


# --- the text API: no NUL ------------------------------------------------------------------------

_NUL_TEXTS = {
    # the very ``str`` the routes handed the text API before ADR-0558
    "UTF-16 LE, decoded as UTF-8": _document(_declared("UTF-16")).encode("utf-16-le"),
    "UTF-16 BE, decoded as UTF-8": _document(_declared("UTF-16")).encode("utf-16-be"),
    "UTF-32 LE, decoded as UTF-8": _document(_declared("UTF-32")).encode("utf-32-le"),
    "UTF-8 with a NUL in a task name": _document(_declared("UTF-8"), "Caf\x00e").encode("utf-8"),
}


@pytest.mark.parametrize("case", list(_NUL_TEXTS))
def test_the_text_api_refuses_a_nul_by_name(case: str) -> None:
    """No XML document can hold U+0000, and a ``str`` that does is the one way expat re-sniffs
    the text as UTF-16. Seen red on the unfixed tree: both UTF-16 texts were READ GARBLED (the
    re-sniff), the UTF-32 text and the NUL in a name were refused only as "malformed … invalid
    token"."""
    text = _NUL_TEXTS[case].decode("utf-8-sig", errors="replace")
    at = text.index("\x00")
    phrase = f"MSPDI that holds a NUL character (U+0000) at character {at} is refused."
    with pytest.raises(ImporterError, match=f"^{re.escape(phrase)} {re.escape(RESAVE)}$"):
        parse_mspdi_text(text)


@pytest.mark.parametrize("route", list(ROUTES))
@pytest.mark.parametrize(
    "data",
    [
        _document(_declared("UTF-8"), "Caf\x00e").encode("utf-8"),
        LE_MARK + _document(_declared("UTF-16"), "Caf\x00e").encode("utf-16-le"),
    ],
    ids=["UTF-8", "UTF-16 LE with a mark"],
)
def test_a_file_holding_a_nul_is_refused_by_name_on_every_route(
    data: bytes, route: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A NUL that decodes correctly is still no XML character. Seen red on the unfixed tree,
    file / upload / converter: both refused only as "malformed … (invalid token)"; every
    ``decoder`` case red: no decoder."""
    with pytest.raises(ImporterError, match=re.escape("holds a NUL character (U+0000) at")):
        ROUTES[route](data, tmp_path, monkeypatch)


# --- the routes agree, UTF-8 reads as before, and the decoder is public --------------------------

_SAME_BYTES = {
    "UTF-8 with CR LF and a lone CR in a name": _document(
        _declared("UTF-8") + "\r\n", "a\r\nb\rc"
    ).encode("utf-8"),
    "UTF-16 LE, no mark, declared UTF-16": READ["UTF-16 LE, no mark, declared UTF-16"][0],
    "UTF-16 BE with a mark, declared UTF-16": READ["UTF-16 BE with a mark, declared UTF-16"][0],
    "windows-1252 bytes, declared windows-1252": REFUSE[
        "windows-1252 bytes, declared windows-1252"
    ][0],
    "UTF-16 LE, no mark, no declaration": REFUSE["UTF-16 LE, no mark, no declaration"][0],
}


@pytest.mark.parametrize("case", list(_SAME_BYTES))
def test_the_three_routes_read_the_same_bytes_alike(
    case: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A file opened, uploaded or converted is read — or refused — identically (all but the
    source file's name). Green on the unfixed tree by construction (all three shared one
    decode, wrong alike); its teeth are the mutation that sends ONE route back to the old decode
    (ADR-0558, impl notes). The CR LF case pins that the converter's move from ``read_text``
    (which translated line ends) to bytes changes nothing: XML 1.0 §2.11 normalises line ends
    in the parser, so the name is 'a\\nb\\nc' either way."""
    data = _SAME_BYTES[case]
    outcomes: list[tuple[str, object]] = []
    for route in (_via_file, _via_upload, _via_converter):
        try:
            schedule = route(data, tmp_path, monkeypatch)
        except ImporterError as exc:
            outcomes.append(("refused", str(exc)))
        else:
            outcomes.append(("read", schedule.model_dump(exclude={"source_file"})))
    assert outcomes[0] == outcomes[1] == outcomes[2]
    if case.startswith("UTF-8 with CR LF"):
        assert outcomes[0][0] == "read"
        assert [t["name"] for t in outcomes[0][1]["tasks"]] == ["a\nb\nc"]  # type: ignore[index]


_TRACKED_XML = sorted(
    p
    for top in ("tests/fixtures", "00_REFERENCE_INTAKE")
    for p in (REPO / top).rglob("*")
    if p.name.lower().endswith((".xml", ".xml.gz"))
)


def test_every_tracked_xml_decodes_to_the_text_it_always_had() -> None:
    """Law 2 for the decode: on every XML document in the repository — the 43 MSPDI among them,
    the four 23 MB golden conversions included — the decoder gives exactly the text the old
    ``utf-8-sig`` decode gave (all are strict UTF-8, so replacement never fired on them;
    measured before the first edit: 46 documents, 0 differences). Seen red on the unfixed tree:
    the decoder did not exist."""
    assert len(_TRACKED_XML) >= 40, "the corpus moved; re-count what this test compares"
    for path in _TRACKED_XML:
        raw = path.read_bytes()
        data = gzip.decompress(raw) if path.name.lower().endswith(".gz") else raw
        assert _decode(data) == data.decode("utf-8-sig", errors="replace"), path.name


def test_the_decoder_is_part_of_the_importers_public_api() -> None:
    """Exported beside ``decode_xer_bytes``. Seen red on the unfixed tree: absent."""
    assert importers.decode_mspdi_bytes is mspdi.decode_mspdi_bytes  # type: ignore[attr-defined,unused-ignore]
    assert "decode_mspdi_bytes" in importers.__all__


# --- the census: every feeder of the text API decodes with the one decoder ----------------------

#: the functions in ``src/`` that hand ``parse_mspdi_text`` a text made from a file's bytes
FEEDERS = {
    "importers/mspdi.py::parse_mspdi",
    "importers/mpp_mpxj.py::parse_mpp",
    "web/routes_session.py::_parse_upload",
}


def _called(call: ast.Call) -> str | None:
    func = call.func
    if isinstance(func, ast.Name):
        return func.id
    return func.attr if isinstance(func, ast.Attribute) else None


#: Python's error handlers other than "strict": each turns an undecodable byte into something
#: the file never said (or into nothing)
_LOSSY = {
    "replace",
    "ignore",
    "backslashreplace",
    "surrogateescape",
    "surrogatepass",
    "xmlcharrefreplace",
    "namereplace",
}


def _lossy(call: ast.Call) -> str | None:
    """The error handler ``call`` decodes with when it is not "strict": an ``errors=`` keyword of
    any other value (a value that is not a constant counts: it cannot be shown strict), or a
    positional argument naming a lossy handler (``data.decode("utf-8", "replace")``) in any call
    but ``str.replace``."""
    for keyword in call.keywords:
        if keyword.arg == "errors":
            value = keyword.value
            handler = value.value if isinstance(value, ast.Constant) else "<computed>"
            if handler != "strict":
                return str(handler)
    for arg in call.args:
        if isinstance(arg, ast.Constant) and arg.value in _LOSSY and _called(call) != "replace":
            return str(arg.value)
    return None


def _decoded_names(function: ast.FunctionDef | ast.AsyncFunctionDef) -> set[str]:
    """The names in ``function`` bound ONLY to ``decode_mspdi_bytes(...)`` (by ``=``, ``: T =``
    or ``:=``). A name also bound any other way — a parameter, a loop or ``with`` target, a second
    assignment of another value — is not: its text may not be the decoder's."""
    made: set[int] = set()
    for node in ast.walk(function):
        if isinstance(node, ast.Assign | ast.AnnAssign | ast.NamedExpr):
            value = node.value
            if isinstance(value, ast.Call) and _called(value) == "decode_mspdi_bytes":
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                made.update(id(target) for target in targets if isinstance(target, ast.Name))
    stores = [
        node
        for node in ast.walk(function)
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store)
    ]
    parameters = {arg.arg for arg in ast.walk(function.args) if isinstance(arg, ast.arg)}
    return {
        store.id
        for store in stores
        if store.id not in parameters
        and all(id(other) in made for other in stores if other.id == store.id)
    }


def _census(src: Path) -> tuple[set[str], list[str]]:
    """(every function under ``src`` that calls ``parse_mspdi_text``, every violation): a feeder
    must hand it a text ``decode_mspdi_bytes`` made — the call itself, or a name bound only to
    it in the same function — and nothing in a feeder, or anywhere in ``importers/mspdi.py``, may
    decode with an error handler other than "strict"."""
    feeders: set[str] = set()
    problems: list[str] = []
    for path in sorted(src.rglob("*.py")):
        rel = path.relative_to(src).as_posix()
        tree = ast.parse(path.read_text(encoding="utf-8"))
        functions = [
            node
            for node in ast.walk(tree)
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef)
        ]
        inside = {id(n) for f in functions for n in ast.walk(f) if isinstance(n, ast.Call)}
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call) or id(node) in inside:
                continue
            if _called(node) == "parse_mspdi_text":
                problems.append(f"{rel}:{node.lineno}: parse_mspdi_text fed outside a function")
        if rel == "importers/mspdi.py":
            problems.extend(
                f"{rel}:{node.lineno}: decodes with errors={_lossy(node)!r}"
                for node in ast.walk(tree)
                if isinstance(node, ast.Call) and _lossy(node)
            )
        for function in functions:
            calls = [n for n in ast.walk(function) if isinstance(n, ast.Call)]
            feeds = [c for c in calls if _called(c) == "parse_mspdi_text"]
            if not feeds:
                continue
            where = f"{rel}::{function.name}"
            feeders.add(where)
            decoded = _decoded_names(function)
            for call in feeds:
                first = call.args[0] if call.args else None
                made = (isinstance(first, ast.Call) and _called(first) == "decode_mspdi_bytes") or (
                    isinstance(first, ast.Name) and first.id in decoded
                )
                if not made:
                    problems.append(f"{where}:{call.lineno}: fed a text the decoder did not make")
            if rel != "importers/mspdi.py":
                problems.extend(
                    f"{where}:{call.lineno}: decodes with errors={_lossy(call)!r}"
                    for call in calls
                    if _lossy(call)
                )
    return feeders, problems


def test_every_route_to_the_text_api_decodes_with_the_one_decoder() -> None:
    """The three routes, and only they, feed ``parse_mspdi_text`` — each with the decoder's
    text, none with a lossy error handler. Seen red on the unfixed tree with six violations: all
    three fed a ``utf-8-sig``/``errors="replace"`` text (``mspdi.py:138``, ``app.py:8047``,
    ``mpp_mpxj.py:1092``)."""
    feeders, problems = _census(SRC)
    assert feeders == FEEDERS
    assert problems == []


def test_the_census_can_fail(tmp_path: Path) -> None:
    """The census is an instrument, so it is shown failing on every shape it exists to catch —
    the old decode, a positional or computed or "ignore" handler, a text decoded elsewhere, a
    name rebound after the decoder made it, a parameter, a module-level call — and passing the
    shapes it must allow. Green on the unfixed tree (it is self-contained)."""
    (tmp_path / "importers").mkdir()
    (tmp_path / "importers" / "mspdi.py").write_text(
        "def decode_mspdi_bytes(d):\n    return d.decode('utf-8', 'replace')\n"
        "def helper(p, h):\n    return p.read_text(encoding='utf-8', errors=h)\n"
        "def fine(d, s):\n"
        "    return d.decode('utf-8', errors='strict') + s.replace('a', 'ignore')\n",
        encoding="utf-8",
    )
    (tmp_path / "old.py").write_text(
        "def route(data):\n"
        "    return parse_mspdi_text(data.decode('utf-8-sig', errors='replace'))\n",
        encoding="utf-8",
    )
    (tmp_path / "elsewhere.py").write_text(
        "def route(data):\n    text = data.decode('utf-8')\n    return parse_mspdi_text(text)\n"
        "def ignoring(path):\n"
        "    return parse_mspdi_text(decode_mspdi_bytes(path.read_text(errors='ignore')))\n"
        "def rebound(data):\n    text = decode_mspdi_bytes(data)\n    text = data.decode('utf-8')\n"
        "    return parse_mspdi_text(text)\n"
        "def given(text):\n    return parse_mspdi_text(text)\n",
        encoding="utf-8",
    )
    (tmp_path / "toplevel.py").write_text("SCHEDULE = parse_mspdi_text(TEXT)\n", encoding="utf-8")
    (tmp_path / "good.py").write_text(
        "def direct(data):\n    return parse_mspdi_text(decode_mspdi_bytes(data))\n"
        "def named(data):\n    text: str = decode_mspdi_bytes(data)\n"
        "    return parse_mspdi_text(text)\n",
        encoding="utf-8",
    )
    feeders, problems = _census(tmp_path)
    assert feeders == {
        "old.py::route",
        "elsewhere.py::route",
        "elsewhere.py::ignoring",
        "elsewhere.py::rebound",
        "elsewhere.py::given",
        "good.py::direct",
        "good.py::named",
    }
    assert sorted(problems) == sorted(
        [
            "elsewhere.py::given:11: fed a text the decoder did not make",
            "elsewhere.py::ignoring:5: decodes with errors='ignore'",
            "elsewhere.py::rebound:9: fed a text the decoder did not make",
            "elsewhere.py::route:3: fed a text the decoder did not make",
            "importers/mspdi.py:2: decodes with errors='replace'",
            "importers/mspdi.py:4: decodes with errors='<computed>'",
            "old.py::route:2: decodes with errors='replace'",
            "old.py::route:2: fed a text the decoder did not make",
            "toplevel.py:1: parse_mspdi_text fed outside a function",
        ]
    )
