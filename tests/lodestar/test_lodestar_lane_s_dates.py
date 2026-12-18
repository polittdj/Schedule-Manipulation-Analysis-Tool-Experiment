"""A record's dates are read by their SHAPE first — ``yyyy-mm-dd`` — on every interpreter, then
parsed (LODESTAR 2.5, stage E's fix round, lane S, the lead's ruling R-94).

Measured by lane S's builder (N1): a record whose data date was written ``20250207`` or
``2025-W06-5`` was RESTORED as 2025-02-07 on Python 3.13 and REFUSED by name on Python 3.10 —
``datetime.date.fromisoformat`` reads more ISO 8601 forms from 3.11 on (the basic and the week
forms; measured on 3.13, 3.11 / 3.12 not run here) and only ``yyyy-mm-dd`` before it — and the
window's two dates split the same way. One input must give one answer on every
interpreter the archive supports (LAW 2; the floor is 3.10, the operator's machine may run any
newer one), and on 3.13 the refusal's own words ("not a date written yyyy-mm-dd") were not the
rule applied. Now every date READ FROM A RECORD is checked for the shape
``[0-9]{4}-[0-9]{2}-[0-9]{2}`` first and only then parsed — the one helper the positional reader
already used for a schedule row's dates (``session_payload._iso``), no second rule:

* the DATA DATE: anything else is refused by the name the lane already uses
  (``DATA_DATE_REFUSED``), the session untouched;
* the WINDOW's two dates: anything else is not taken — the restored slide shows all dates, which is
  what Python 3.10 already did with such a window (a window refused BY NAME instead is a question
  put to the lead, not built here).

The record's writer writes no other shape: ``build_payload`` writes ``date.isoformat()`` of a
``datetime.date`` (``%04d-%02d-%02d``, years 1 to 9999), and every pinned population that writes
and restores a record was censused on the untouched tree (lane S's notes) — every value written,
read back from a workbook and handed to a restore by an export was ``yyyy-mm-dd`` or empty.

Red first (lane S, 2026-12-10, Python 3.13): ``20250207`` and ``2025-W06-5`` were restored, here and
through the Timeline's restore form; the mutant "shape check removed" turns them red BY NAME.
"""

from __future__ import annotations

import datetime as dt
import io
import json
import os
import shutil
import socketserver
import subprocess
import sys
import threading
import types
import zipfile
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import pytest
from lodestar_probe import PRIOR_ROWS, ROWS, form, multipart, request, upload

from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.reports import session_payload as sp
from schedule_forensics.web.lodestar_history import capture

TODAY = dt.date(2026, 9, 1)
SRC = Path(sp.__file__).resolve().parents[2]

#: Data dates no record's writer writes, NONE of them ``yyyy-mm-dd``. Python 3.13's
#: ``date.fromisoformat`` reads the first three as 2025-02-07 (the basic form, the extended and the
#: basic week forms) and Python 3.10's reads none of them (measured, lane S's notes); the rest no
#: interpreter here reads — they hold the refusal's other half.
_OTHER_SHAPES = (
    "20250207",
    "2025-W06-5",
    "2025W065",
    "2025-038",
    "2025-02-07T00:00",
    "2025-2-7",
    "46090",
    "2025-02-07 ",
    "\uff12\uff10\uff12\uff15-\uff10\uff12-\uff10\uff17",  # 2025-02-07 in full-width digits
)
#: ... and the ones every interpreter reads alike: the shape, a real day. The two edges are the
#: first and last days a slide can draw (lane R, R-110 N3 — moved BY NAME from 0001-01-01 and
#: 9999-12-31, which a slide cannot draw: those are held below, refused by their own name).
#: Was: {"2025-02-07": …, "0001-01-01": "0001-01-01", "9999-12-31": "9999-12-31"} (R-180 Q16).
_THE_SHAPE = {"2025-02-07": "2025-02-07", "0002-01-01": "0002-01-01", "9998-12-31": "9998-12-31"}
#: The shape, a real day, and NO slide can draw it (R-110 N3, ATTACK-R A-2): the data date is
#: refused by name (``DATA_DATE_UNDRAWN``) and a window holding one is not taken — the same answer
#: on every interpreter. (These were ``_THE_SHAPE``'s two edges before lane R.)
_UNDRAWN = ("0001-01-01", "0001-12-31", "9999-01-01", "9999-12-31")

#: One probe, run by THIS interpreter and by a real Python 3.10 alike: what a restore of a
#: record holding each date does — "R <date>" restored, "X <reason>" refused — and the window.
_PROBE = r"""
import json, sys, types
sys.path.insert(0, sys.argv[1])
from schedule_forensics.reports import session_payload as sp
out = {"today": {}, "window": {}}
for text in json.loads(sys.argv[2]):
    st = types.SimpleNamespace(unclassified=False)
    try:
        sp.restore_payload(st, {"lodestar": {"page": "timeline", "lists": {}, "today": text}})
        got = "R " + str(st.onepager_today)
    except sp.PayloadError as exc:
        got = "X " + str(exc) + (" | touched" if sorted(vars(st)) != ["unclassified"] else "")
    out["today"][text] = got
    st = types.SimpleNamespace(unclassified=False)
    window = [text, "9998-12-31"]  # was "9999-12-31": no slide draws it (lane R, R-180 Q16)
    sp.restore_payload(st, {"lodestar": {"page": "timeline", "lists": {}, "window": window}})
    out["window"][text] = str(st.onepager_window)
print(json.dumps(out, sort_keys=True))
"""
_CASES = [*_OTHER_SHAPES, *_THE_SHAPE, *_UNDRAWN]


def _expected() -> dict[str, dict[str, str]]:
    """The answer, written by hand (never read off the code under test)."""
    today = {t: f"X {sp.DATA_DATE_REFUSED}" for t in _OTHER_SHAPES}
    today.update({t: f"R {d}" for t, d in _THE_SHAPE.items()})
    today.update({t: f"X {sp.DATA_DATE_UNDRAWN}" for t in _UNDRAWN})
    window = {t: "None" for t in (*_OTHER_SHAPES, *_UNDRAWN)}
    window.update(
        {
            t: f"(datetime.date({int(d[:4])}, {int(d[5:7])}, {int(d[8:])}), "
            "datetime.date(9998, 12, 31))"  # was 9999, 12, 31 (the probe's window end, moved)
            for t, d in _THE_SHAPE.items()
        }
    )
    return {"today": today, "window": window}


def _run(python: str) -> dict[str, dict[str, str]]:
    done = subprocess.run(
        [python, "-I", "-c", _PROBE, str(SRC), json.dumps(_CASES)],
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert done.returncode == 0, done.stderr[-2000:]
    got: dict[str, dict[str, str]] = json.loads(done.stdout)
    return got


@pytest.mark.parametrize("text", _OTHER_SHAPES)
def test_a_record_data_date_of_another_shape_is_refused_by_name_and_touches_nothing(
    text: str,
) -> None:
    """R-94: refused by the lane's own words on THIS interpreter (3.13 reads the first three)."""
    st = types.SimpleNamespace(unclassified=True, onepager_today=dt.date(2027, 3, 1))
    before = dict(vars(st))
    record = {sp.ROOT: {"page": "timeline", "lists": {}, "today": text, "marking": "cui"}}
    with pytest.raises(sp.PayloadError) as got:
        sp.restore_payload(st, record)
    assert str(got.value) == sp.DATA_DATE_REFUSED
    assert vars(st) == before  # the marking, the data date: nothing moved


@pytest.mark.parametrize(("text", "day"), sorted(_THE_SHAPE.items()))
def test_a_record_data_date_of_the_shape_is_restored(text: str, day: str) -> None:
    st = types.SimpleNamespace(unclassified=False)
    sp.restore_payload(st, {sp.ROOT: {"page": "timeline", "lists": {}, "today": text}})
    assert st.onepager_today == dt.date(int(day[:4]), int(day[5:7]), int(day[8:]))


@pytest.mark.parametrize("text", _UNDRAWN)
def test_a_record_data_date_no_slide_can_draw_is_refused_by_name_and_touches_nothing(
    text: str,
) -> None:
    """R-110 N3 (ATTACK-R A-2): a data date of the shape that no slide can draw — refused by its
    own name, the session untouched (a data date in 9999 laid the year band into year 10000)."""
    st = types.SimpleNamespace(unclassified=True, onepager_today=dt.date(2027, 3, 1))
    before = dict(vars(st))
    record = {sp.ROOT: {"page": "timeline", "lists": {}, "today": text, "marking": "cui"}}
    with pytest.raises(sp.PayloadError) as got:
        sp.restore_payload(st, record)
    assert str(got.value) == sp.DATA_DATE_UNDRAWN
    assert vars(st) == before


@pytest.mark.parametrize("text", _OTHER_SHAPES)
@pytest.mark.parametrize("side", ["first", "last"])
def test_a_record_window_date_of_another_shape_is_not_taken(text: str, side: str) -> None:
    """R-94: the window's two dates by the same shape rule — a window with either date of another
    shape is not taken (all dates are shown), what Python 3.10 did with it all along."""
    window = [text, "2027-12-31"] if side == "first" else ["2025-01-01", text]
    st = types.SimpleNamespace(unclassified=False)
    sp.restore_payload(st, {sp.ROOT: {"page": "timeline", "lists": {}, "window": window}})
    assert st.onepager_window is None
    sp.restore_payload(st, {sp.ROOT: {"page": "compare", "lists": {}, "window": window}})
    assert st.onepager_compare_window is None


@pytest.mark.parametrize(
    "window",
    [
        ["2027-01-01", "2027-06-30", "2027-12-31"],
        ["2027-01-01", "2027-06-30", "x"],
        ["2027-01-01"],
        [],
    ],
    ids=["three-dates", "two-dates-and-more", "one-date", "none"],
)
def test_a_record_window_of_any_other_length_is_not_taken(window: list[str]) -> None:
    """LS-V2-T8 (M15): a window is exactly TWO dates — a record holding three (or one) is not
    taken, never read by its first two (a mutant that took the first two of three survived)."""
    st = types.SimpleNamespace(unclassified=False)
    sp.restore_payload(st, {sp.ROOT: {"page": "timeline", "lists": {}, "window": window}})
    assert st.onepager_window is None
    sp.restore_payload(st, {sp.ROOT: {"page": "compare", "lists": {}, "window": window}})
    assert st.onepager_compare_window is None


def test_a_record_window_of_the_shape_is_restored() -> None:
    st = types.SimpleNamespace(unclassified=False)
    window = ["2027-01-01", "2027-12-31"]
    sp.restore_payload(st, {sp.ROOT: {"page": "timeline", "lists": {}, "window": window}})
    assert st.onepager_window == (dt.date(2027, 1, 1), dt.date(2027, 12, 31))


def test_this_interpreter_answers_every_case_as_written_by_hand() -> None:
    """The probe the 3.10 runs below, run by THIS interpreter: the hand-written answer."""
    assert _run(sys.executable) == _expected()


def _python310() -> str | None:
    named = os.environ.get("LODESTAR_PYTHON310")
    if named:
        return named
    return shutil.which("python3.10")


def test_python_3_10_gives_the_same_answer_as_this_interpreter() -> None:
    """One input, one answer on every interpreter the archive supports — the 3.10 floor included.
    The 3.10 is found as ``test_lodestar_py310.py`` finds it (``LODESTAR_PYTHON310``, else
    ``python3.10`` on the PATH); with none this test SKIPS — the hand-written test above still
    holds this interpreter to the same answer."""
    python = _python310()
    if python is None:
        pytest.skip("no Python 3.10 here (LODESTAR_PYTHON310 unset, no python3.10 on the PATH)")
    version = subprocess.run(
        [python, "-I", "-c", "import sys; print(sys.version_info[:2])"],
        capture_output=True,
        text=True,
        timeout=60,
        check=True,
    ).stdout.strip()
    assert version == "(3, 10)", version
    assert _run(python) == _expected()


# ── the same through the Timeline's restore form: an export whose date cell was retyped ────────


@dataclass
class Live:
    state: LodestarState
    port: int


@pytest.fixture
def live() -> Iterator[Live]:
    st = LodestarState()
    srv = LodestarServer(0, st, TODAY)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    try:
        yield Live(st, int(srv.server_port))
    finally:
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)


def _export_with_today(port: int, text: str) -> bytes:
    """The Timeline list exported as CUI with a data date, its ``today`` cell retyped as text."""
    assert upload(port, "/onepager/upload", ROWS, "cui list.xlsx").status == 303
    assert form(port, "/marking", {"marking": "cui", "next": "/onepager"}).status == 303
    assert form(port, "/onepager/today", {"today": "2027-03-01", "action": "apply"}).status == 303
    exported = request(port, "GET", "/export/xlsx/onepager").body
    was = b'<c r="B7" s="0" t="inlineStr"><is><t>2027-03-01</t></is></c>'
    now = f'<c r="B7" s="0" t="inlineStr"><is><t>{text}</t></is></c>'.encode()
    out = io.BytesIO()
    hits = 0
    with zipfile.ZipFile(io.BytesIO(exported)) as zin, zipfile.ZipFile(out, "w") as zout:
        for member in zin.namelist():
            data = zin.read(member)
            if b"<t>today</t>" in data:
                hits += data.count(was)
                data = data.replace(was, now)
            zout.writestr(member, data)
    assert hits == 1  # exactly the one cell changed
    return out.getvalue()


@pytest.mark.parametrize("text", ["20250207", "2025-W06-5"])
def test_the_restore_form_refuses_a_retyped_date_of_another_shape(live: Live, text: str) -> None:
    """End to end: the export's date cell retyped in a form Python 3.13 reads — refused by name
    through the plain form, the session holding another list and marked Unclassified unchanged."""
    port, st = live.port, live.state
    data = _export_with_today(port, text)
    assert upload(port, "/onepager/upload", PRIOR_ROWS, "kept list.xlsx").status == 303
    assert form(port, "/marking", {"marking": "unclassified", "next": "/onepager"}).status == 303
    before = (capture(st), [s.label for s in st.history.past])
    body, ctype = multipart({}, "typed.xlsx", data)
    got = request(
        port, "POST", "/onepager/restore/upload", body=body, headers=[("Content-Type", ctype)]
    )
    assert got.status == 303, got.body[:200]
    assert st.onepager_msg == f"Nothing restored from typed.xlsx: {sp.DATA_DATE_REFUSED}."
    assert st.onepager_is_error
    assert (capture(st), [s.label for s in st.history.past]) == before
    assert st.unclassified is True
