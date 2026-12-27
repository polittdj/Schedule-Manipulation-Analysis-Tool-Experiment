"""E-08-F2 (lead rulings R-89, R-177): an MS Project XML file whose text is not UTF-8 — or that
DECLARES another encoding — is refused by name; it is never read with a replaced letter.

Before (f197e16, measured through the archive's upload door on 3.13 and 3.10): a windows-1252,
ISO-8859-1, Latin-1-under-a-UTF-8-declaration or undeclared Latin-1 schedule answered "Read
Schedule.xml: 16 tasks." and drew its accented names with U+FFFD in them — the product's reading
(``errors="replace"``), silent. Now ``reports/schedule_read._parse_document`` decodes STRICTLY and
hands expat's own reading of the XML declaration to ``_refuse_other_encoding``.

The fixtures are built here, in code, from ``schedule_page.schedule()`` (its task 1 renamed
"Café señal") — never a file under ``tests/fixtures``. The sentences are typed here, never read
off the module. The witnesses:

* W1 — the four garbling forms refused by the exact NOT-UTF-8 sentence; a declaration of any
  encoding but UTF-8 (ASCII bytes declared US-ASCII or ISO-8859-1 — they would read right, the
  ruled cost of Q1; ``UTF8`` with no hyphen, Q2; UTF-16 over UTF-8 bytes; a byte-order mark then
  ISO-8859-1) refused by the exact OTHER-ENCODING sentence — the reader, and the intake (sniff +
  reader) the upload door calls;
* W2 — the same through the REAL upload door (an in-process server): the page says the sentence,
  and the session is untouched;
* W3 — the over-refusal guard: UTF-8 in any case of its name, no declaration, a declaration with
  no encoding, spaces round the name, a byte-order mark — each READ, the accented name right
  (green before the change too);
* W4 — every tracked MSPDI (``<Project>`` root, under ``tests/fixtures`` and
  ``00_REFERENCE_INTAKE``) still reads.

Seen red on f197e16: W1 and W2 (each read); mutants (each in a copy, red BY NAME): E8-M1
``errors="replace"`` back (W1/W2 garbling cases); E8-M2 the declaration handler not set (W1's
declared cases); E8-M3 a case-sensitive compare (W3's ``utf-8``); E8-M4 ``startswith("UTF")``
(W1's ``UTF8`` and ``UTF-16``).
"""

from __future__ import annotations

from pathlib import Path

import pytest
import schedule_page as sp

from schedule_forensics.lodestar import intake
from schedule_forensics.reports.schedule_read import ScheduleError, read_mspdi
from schedule_forensics.web.lodestar_history import capture

#: The two sentences, typed from DESIGN-R-v2 §1 (default words, the operator's to change).
NOT_UTF8 = (
    "The file's bytes are not UTF-8 text, so its letters cannot be read as written; an MS "
    "Project XML file is read as UTF-8 only. Save it as XML again from MS Project, which "
    "writes UTF-8."
)
OTHER_ENCODING = (
    "The file declares a text encoding other than UTF-8; an MS Project XML file is read as "
    "UTF-8 only. Save it as XML again from MS Project, which writes UTF-8."
)
NAME = "Café señal"
_DECL = '<?xml version="1.0" encoding="UTF-8"?>'
_BOM = b"\xef\xbb\xbf"


def _body(name: str = NAME) -> str:
    """The synthetic schedule after its XML declaration, task 1 renamed ``name``."""
    text = sp.schedule().decode("utf-8")
    assert text.startswith(_DECL) and text.count("<Name>Design</Name>") == 1
    return text[len(_DECL) :].replace("<Name>Design</Name>", f"<Name>{name}</Name>")


def _declared(encoding: str) -> str:
    return f'<?xml version="1.0" encoding="{encoding}"?>'


#: Bytes that are not UTF-8 text: each the product reads with U+FFFD in its names.
GARBLING: dict[str, bytes] = {
    "cp1252 declared windows-1252": (_declared("windows-1252") + _body()).encode("cp1252"),
    "Latin-1 declared ISO-8859-1": (_declared("ISO-8859-1") + _body()).encode("latin-1"),
    "Latin-1 bytes declared UTF-8": (_DECL + _body()).encode("latin-1"),
    "Latin-1 bytes, no declaration": _body().encode("latin-1"),
}
#: UTF-8 (or all-ASCII) bytes whose declaration names another encoding.
DECLARED_OTHER: dict[str, bytes] = {
    "ASCII declared US-ASCII": (_declared("US-ASCII") + _body("Cafe senal")).encode("ascii"),
    "ASCII declared ISO-8859-1": (_declared("ISO-8859-1") + _body("Cafe senal")).encode("ascii"),
    "ASCII declared windows-1252": (_declared("windows-1252") + _body("Cafe")).encode("ascii"),
    "UTF-8 declared UTF8": (_declared("UTF8") + _body()).encode("utf-8"),
    "UTF-8 declared utf8": (_declared("utf8") + _body()).encode("utf-8"),
    "UTF-8 declared UTF-16": (_declared("UTF-16") + _body()).encode("utf-8"),
    "UTF-8 declared no-such-code": (_declared("no-such-code") + _body()).encode("utf-8"),
    # R12-V2 T-C (R-189): names that END or START like UTF-8 — the 606-name population has none,
    # so an "ends with UTF-8" compare (S6c) passed every test; only the name UTF-8 is read
    "UTF-8 declared xUTF-8": (_declared("xUTF-8") + _body()).encode("utf-8"),
    "UTF-8 declared UTF-8x": (_declared("UTF-8x") + _body()).encode("utf-8"),
    "UTF-8 declared UTF-80": (_declared("UTF-80") + _body()).encode("utf-8"),
    "UTF-8 declared UTF.8": (_declared("UTF.8") + _body()).encode("utf-8"),
    "a byte-order mark, then ISO-8859-1 declared": _BOM
    + (_declared("ISO-8859-1") + _body()).encode("utf-8"),
}
#: UTF-8 forms that read, the accented name right (the over-refusal guard).
READ: dict[str, bytes] = {
    "declared UTF-8": (_DECL + _body()).encode("utf-8"),
    "declared utf-8": (_declared("utf-8") + _body()).encode("utf-8"),
    "declared Utf-8": (_declared("Utf-8") + _body()).encode("utf-8"),
    "no declaration": _body().encode("utf-8"),
    "a declaration naming no encoding": ('<?xml version="1.0"?>' + _body()).encode("utf-8"),
    "spaces round the name": ('<?xml version="1.0" encoding = "UTF-8" ?>' + _body()).encode(),
    "a byte-order mark, declared UTF-8": _BOM + (_DECL + _body()).encode("utf-8"),
    "a byte-order mark, no declaration": _BOM + _body().encode("utf-8"),
    "standalone, as the converter writes it": (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' + _body()
    ).encode("utf-8"),
}
REFUSED = {**{k: (v, NOT_UTF8) for k, v in GARBLING.items()}}
REFUSED.update({k: (v, OTHER_ENCODING) for k, v in DECLARED_OTHER.items()})


def _clean(sentence: str) -> None:
    """LAW 1: a refusal quotes nothing of the file."""
    for piece in ("Caf", "señal", "senal", "Design", "windows-1252", "ISO-8859-1", "no-such-code"):
        assert piece not in sentence.replace("UTF-8", ""), (piece, sentence)


@pytest.mark.parametrize("case", list(REFUSED))
def test_w1_text_that_is_not_utf_8_is_refused_by_name_by_the_reader_and_the_intake(
    case: str,
) -> None:
    data, sentence = REFUSED[case]
    with pytest.raises(ScheduleError) as refusal:
        read_mspdi(data, "Schedule.xml")
    assert str(refusal.value) == sentence
    got = intake.take(data, "Schedule.xml")
    assert got.schedule is None and got.refusal == sentence, got
    _clean(str(refusal.value))


def _codec_names() -> list[str]:
    """R12-FIX1 T3 (R-184): the POPULATION — every name Python's ``encodings`` package knows a
    codec by (its alias table's keys and values, its module names), each also spelled with
    hyphens for underscores, minus the ones spelled UTF-8 in any case (Q2: ``UTF8`` and ``utf_8``
    are refused; only ``UTF-8`` is the name)."""
    import encodings
    import encodings.aliases
    import pkgutil

    names = set(encodings.aliases.aliases) | set(encodings.aliases.aliases.values())
    names |= {m.name for m in pkgutil.iter_modules(encodings.__path__)}
    names |= {n.replace("_", "-") for n in names}
    names = {n for n in names if n and n.isascii() and n[0].isalpha() and n.upper() != "UTF-8"}
    return sorted(names)


def test_w1_every_codec_name_python_knows_that_is_not_spelled_utf_8_is_refused() -> None:
    """A mutant that lets one more name through (cp1252, latin-1, iso-8859-15 ...) was never
    sampled by W1's eight; here the whole alias table is the sample (R12-V1 T3, E13)."""
    names = _codec_names()
    assert len(names) > 400, len(names)  # the population is large, not a stray few
    assert {"cp1252", "latin-1", "iso-8859-15", "utf8", "utf_8", "u8", "utf-8-sig"} <= set(names)
    body = _body("Cafe senal")
    let_through = []
    for name in names:
        data = (_declared(name) + body).encode("ascii")
        try:
            read_mspdi(data, "Schedule.xml")
        except ScheduleError as refusal:
            if str(refusal) != OTHER_ENCODING:
                let_through.append((name, "another sentence"))
        else:
            let_through.append((name, "read"))
    assert not let_through, let_through[:10]


@pytest.mark.parametrize("case", list(READ))
def test_w3_utf_8_in_every_form_is_read_and_its_names_are_right(case: str) -> None:
    control = read_mspdi(READ["declared UTF-8"], "Schedule.xml")
    got = read_mspdi(READ[case], "Schedule.xml")
    assert len(got.tasks) == len(control.tasks) == 16
    names = [t.name for t in got.tasks]
    assert NAME in names and names == [t.name for t in control.tasks]
    assert not any("\ufffd" in (n or "") for n in names)
    assert intake.take(READ[case], "Schedule.xml").schedule is not None


def test_w2_the_upload_door_says_the_sentence_and_leaves_the_session_untouched() -> None:
    """Through the real route (``/onepager/upload``, in process): a schedule already loaded and
    mapped, then each refused file dropped on the same slot — the page's banner says the exact
    sentence, and the session (every slot, the history) is as it was."""
    s = sp.Server.start()
    try:
        s.drop("Good.xml", READ["declared UTF-8"])
        sp.map_slot(s, "list")
        before, steps = capture(s.state), s.log()
        for case, (data, sentence) in REFUSED.items():
            s.drop("Schedule.xml", data)
            banner = s.page("timeline").banner()
            assert sentence in banner, (case, banner)
            assert capture(s.state) == before and s.log() == steps, case
            _clean(banner.replace("Schedule.xml", ""))
        page = s.page("timeline").text
        assert NAME in page and "\ufffd" not in page
    finally:
        s.close()


def _tracked_mspdi() -> dict[str, bytes]:
    """Every MSPDI tracked under ``tests/fixtures`` and ``00_REFERENCE_INTAKE`` — any name, gzip
    opened — whose root element is ``<Project>`` (test_schedule_read's population)."""
    from reports.test_schedule_read import _tracked_schedules

    return _tracked_schedules()


def test_w4_every_tracked_mspdi_still_reads() -> None:
    found = _tracked_mspdi()
    assert len(found) >= 42, len(found)
    for name, data in found.items():
        assert read_mspdi(data, Path(name).name).tasks, name
