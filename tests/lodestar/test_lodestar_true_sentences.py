"""LODESTAR 2.10.1 (ADR-0584): what the page says of a FILE is what the file does.

* **The date window** (LAW 1). Until 2.10.0 the note under the slide said that the tasks outside the
  window "are left off the slide, the PowerPoint, ▦ DATA and the Excel export". The slide and DATA
  do leave them off; every exported file holds them, names and dates: in its record, and in Excel
  on open sheets too. A person who read that could send a file believing those tasks were not in
  it. The note now says that the file holds them, on both pages, for a list and for a schedule.
* **Restore a slide.** The box promised that the slide comes back "as it was exported — its ... data
  date, marking". A file saved as Unclassified never lowers a CUI session (R-105), and an export
  made with no data date set comes back with the computer's date of THAT day.

THE ORACLES are the files, opened here (zip parts, PDF streams), and the session after a real
restore through the program's own doors; the sentences are typed. POLARIS²'s half of the window
note is ``tests/web/test_onepager_window_page.py``'s.

Red first (2026-12-27, on 2.10.0's tree): every test of a sentence failed on the words above (10
cases), and every test of what a file holds or a restore does passed (10), as it must: the program
did not change, only what it says.
"""

from __future__ import annotations

import datetime as dt
import html
import io
import re
import zipfile
import zlib
from collections.abc import Iterator

import pytest
from lodestar_probe import PRIOR_ROWS, ROWS, deck_shapes, upload
from schedule_page import Server, text_of
from test_lodestar_menus import session

PAGES = ("timeline", "compare")
FORMATS = ("pptx", "pdf", "xlsx")
ROUTE = {"timeline": "/onepager", "compare": "/onepager-compare"}
#: ``what is loaded -> (the window, {task outside it: how its dates are written in a file})``.
#: The dates are typed from the inputs (``lodestar_probe.ROWS``; the March and April
#: schedules of ``test_lodestar_menus.session``), never read back from the program.
CASES: dict[str, tuple[tuple[str, str], dict[str, tuple[str, ...]]]] = {
    "a list": (
        ("2027-05-01", "2027-12-31"),
        {"Design Review": ("1/15/2027",), "Build": ("2/1/2027", "4/15/2027")},
    ),
    "a schedule": (
        ("2026-03-05", "2026-03-31"),
        {"Design": ("2026-03-02",), "Build": ("2026-03-03", "2026-03-04")},
    ),
}
_HELD = "An exported file still holds them, with their names and dates:"
_LEFT = "showing 2 of 4 item(s); 2 wholly outside it are left off the slide and"
_LOG = "— the change log keeps every one that changed."
#: ``(page, what is loaded) -> the note, whole``.
NOTE = {
    ("timeline", "a list"): f"Date window 2027-05-01 to 2027-12-31: {_LEFT} ▦ DATA. {_HELD}",
    ("timeline", "a schedule"): f"Date window 2026-03-05 to 2026-03-31: {_LEFT} ▦ DATA. {_HELD}",
    ("compare", "a list"): f"Date window 2027-05-01 to 2027-12-31: {_LEFT} the compared rows of "
    f"▦ DATA {_LOG} {_HELD}",
    ("compare", "a schedule"): f"Date window 2026-03-05 to 2026-03-31: {_LEFT} the compared tasks "
    f"of ▦ DATA {_LOG} {_HELD}",
}
#: The Restore box's first two sentences, and what the first may not promise.
RESTORE = (
    "The slide comes back as it was exported — its lists, title, dates, the data date you set, "
    "logic links and risks — and lands on the page it came from. A file marked CUI marks both "
    "pages CUI; a file marked Unclassified leaves a page marked CUI as it is."
)


def _opened(data: bytes) -> str:
    """Every word a file holds: each part of a zip, each unpacked stream of a PDF."""
    if data.startswith(b"PK"):
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            parts = [zf.read(n).decode("utf-8", "replace") for n in zf.namelist()]
        return "\n".join(html.unescape(html.unescape(p)) for p in parts)
    assert data.startswith(b"%PDF")
    out = []
    for m in re.finditer(rb"stream\n", data):
        try:
            out.append(zlib.decompressobj().decompress(data[m.end() :]).decode("utf-8", "replace"))
        except zlib.error:
            continue
    return "\n".join(out)


def _drawn(deck: bytes) -> set[str]:
    """The names of the tasks a deck's slide draws, by its shapes."""
    kinds = ("Activity: ", "Milestone: ", "Label: ")
    return {k.split(": ", 1)[1] for k in deck_shapes(deck) if k.startswith(kinds)}


def _note(markup: str) -> str:
    """The date window's note as the page shows it (its data, in a script, repeats it)."""
    shown = re.sub(r"<script\b.*?</script>", "", markup, flags=re.S)
    found = re.findall(r">(Date window \d{4}-\d\d-\d\d to [^<]*)<", shown)
    assert len(found) == 1, found
    return html.unescape(str(found[0]))


@pytest.fixture(params=list(CASES))
def windowed(request: pytest.FixtureRequest) -> Iterator[tuple[str, Server]]:
    """A program holding both pages' documents, each page's window set through its own form."""
    which = str(request.param)
    live = Server.start()
    try:
        if which == "a list":
            assert upload(live.port, "/onepager/upload", ROWS, "l.xlsx").status == 303
            for slot, rows in (("prior", PRIOR_ROWS), ("current", ROWS)):
                got = upload(live.port, "/onepager-compare/upload", rows, f"{slot}.xlsx", slot=slot)
                assert got.status == 303
        else:
            live.server.state = live.state = session("mapped")
        start, end = CASES[which][0]
        for page in PAGES:
            live.press(f"{ROUTE[page]}/window", {"start": start, "end": end, "action": "apply"})
        yield which, live
    finally:
        live.close()


@pytest.mark.parametrize("page", PAGES)
def test_every_exported_file_holds_the_tasks_outside_the_window(
    page: str, windowed: tuple[str, Server]
) -> None:
    """The fact the note is about: CONTROL (green before and after)."""
    which, live = windowed
    outside = CASES[which][1]
    for fmt in FORMATS:
        held = _opened(live.export(fmt, page))
        for name, dates in outside.items():
            assert re.search(rf"\b{name}\b", held), (fmt, name)
            assert any(d in held for d in dates), (fmt, name, dates)
    # ... and the window works: no shape of the slide is one of them
    drawn = _drawn(live.export("pptx", page))
    assert drawn == {"Test", "Ship"}


@pytest.mark.parametrize("page", PAGES)
def test_the_date_window_note_says_that_an_exported_file_still_holds_them(
    page: str, windowed: tuple[str, Server]
) -> None:
    which, live = windowed
    said = _note(live.page(page).text)
    assert said == NOTE[page, which]
    # whatever its words become: no file is among the things the tasks are "left off"
    gone = said.partition("left off")[2].partition("An exported file")[0]
    assert re.findall(r"PowerPoint|PDF|Excel|Word|export|file", gone) == []


@pytest.mark.parametrize("which", list(CASES))
@pytest.mark.parametrize("page", PAGES)
def test_a_window_that_holds_no_task_says_it_too(page: str, which: str) -> None:
    """No slide is drawn, so no PowerPoint is made: the Excel export is, and it holds every task."""
    live = Server.start()
    try:
        live.server.state = live.state = session("mapped" if which == "a schedule" else "example")
        live.press(
            f"{ROUTE[page]}/window", {"start": "2031-01-01", "end": "2031-12-31", "action": "apply"}
        )
        said = _note(live.page(page).text)
        assert "showing 0 of" in said
        assert said.endswith("left off the slide and" + NOTE[page, which].partition(_LEFT)[2])
        held = _opened(live.export("xlsx", page))
        docs = [live.state.onepager] if page == "timeline" else [live.state.onepager_current]
        names = [i.name for d in docs if d is not None for i in d.items]
        assert names and [n for n in names if n not in held] == []
    finally:
        live.close()


# ── Restore a slide ───────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("page", PAGES)
def test_the_restore_box_promises_what_a_restore_does(page: str) -> None:
    live = Server.start()
    try:
        markup = live.page(page).block("lsPaneRestore", "div")
    finally:
        live.close()
    text = " ".join(text_of(markup).split())
    assert RESTORE in text
    promised = text.partition("as it was exported — ")[2].partition(" — and lands")[0]
    assert "marking" not in promised and "the data date you set" in promised


@pytest.mark.parametrize("fmt", FORMATS)
@pytest.mark.parametrize("page", PAGES)
def test_what_a_restore_does_to_the_marking_and_the_data_date(page: str, fmt: str) -> None:
    """CONTROL (green before and after): the facts of the box, through the program's doors, eight
    days after the export."""
    exported, restored = dt.date(2027, 3, 1), dt.date(2027, 3, 9)
    for saved_open, session_open, typed in (
        (False, True, None),
        (True, False, None),
        (True, True, dt.date(2027, 2, 14)),
        (False, False, dt.date(2027, 2, 14)),
    ):
        one, two = Server.start(), Server.start()
        try:
            one.server.desk.today, two.server.desk.today = exported, restored
            one.state.unclassified, two.state.unclassified = saved_open, session_open
            assert upload(one.port, "/onepager/upload", ROWS, "l.xlsx").status == 303
            for slot, rows in (("prior", PRIOR_ROWS), ("current", ROWS)):
                upload(one.port, "/onepager-compare/upload", rows, f"{slot}.xlsx", slot=slot)
            if typed is not None:
                one.press("/onepager/today", {"today": typed.isoformat(), "action": "apply"})
            slot = "" if page == "timeline" else "current"
            two.drop(f"saved.{fmt}", one.export(fmt, page), slot, kind="restore")
            # CUI in the file or CUI in the session: both pages are CUI
            assert two.state.unclassified is (saved_open and session_open)
            assert two.state.onepager_today == typed
            assert f"data date is {(typed or restored).isoformat()}" in two.page(page).text
        finally:
            one.close()
            two.close()
