"""ADR-0562: the upload page names the settings the Java lookup passed over (ADR-0556, decision 5).

ADR-0556 ends the no-Java reason with a naming — ``Passed over: JAVA_HOME (jdk); PATH (bin, an
empty entry, .); LOCALAPPDATA (appdata) — … Give the full path.`` — when a setting names a folder
by a path that is not absolute. The upload page kept only the first 160 characters of a refused
file's reason, and that naming starts at character 445 of a 686-character, one-line reason
(measured on ``main`` + #746), so the operator read the old opening and never the naming.

The contract pinned here:

* each refused file keeps its row: the reason's first line up to the naming, its first 160
  characters, and ``…`` when that text was cut (a cut is marked, never silent);
* the naming is shown whole, in a row of its own, ONCE per upload: the Java lookup is a property of
  the machine, probed once per ingest (ADR-0293), so a folder of ``.mpp`` files does not repeat it;
* the reason's middle — its generic advice — is not dumped onto the page: the row carries the whole
  reason, every line, behind a closed "Show the full reason" disclosure (the house ``.explainer``),
  at the operator's ruling of 2026-12-04 ("do what you recommend and follow best practices").

Seen red first, on ``main`` + #746 before this change: the page held the 160-character opening, no
``…`` and no naming. On ``main`` alone the product names nothing, so the three tests that need a
naming stay red until #746 merges — on purpose: this cannot merge before the reason it shows.

The machine is the one ADR-0556's own tests build: a converter in a checkout, no Java anywhere and
none of this host's ``/usr/lib/jvm``; the lookup is real, the reason is the product's own. The
oracle for the naming is ADR-0556 decision 5's text, written out here — independent of both the
reason's builder and the page.
"""

from __future__ import annotations

import html
import os
import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from schedule_forensics.importers import ImporterError, mpp_mpxj, parse_json_text
from schedule_forensics.web.app import SessionState, create_app

posix_only = pytest.mark.skipif(os.name != "posix", reason="the Java-less machine is POSIX-built")

#: ADR-0556 decision 5's naming for ``JAVA_HOME=jdk``, ``LOCALAPPDATA=appdata`` and a ``PATH`` of
#: ``bin``, one absolute folder, an empty entry, ``.`` and ``bin`` again — written out, not built.
NAMING = (
    "Passed over: JAVA_HOME (jdk); PATH (bin, an empty entry, .); LOCALAPPDATA (appdata) — each "
    "names a folder by a path that is not a full path on this system, which would be read from "
    "whatever folder the tool was started in. Give the full path."
)

#: Said when a test that needs the naming finds none. Two trees fail it, for two reasons: before
#: ADR-0556 (#746) the reason names nothing; before ADR-0562 the page cut the naming off.
NEEDS_746 = (
    "the upload page shows no 'Passed over:' naming: the reason carries one only from "
    "ADR-0556 (#746) on, and the page shows it only from ADR-0562 on — on a tree without #746, "
    "merge it first"
)

_ERR_ROW = re.compile(r'<div class="notice err">(.*?)</div>', re.S)
_DISCLOSURE = re.compile(
    r"<details(?P<open> open)? class=explainer><summary>Show the full reason</summary>"
    r"<p>(?P<text>.*?)</p></details>",
    re.S,
)


@pytest.fixture
def no_java(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A machine with NO Java anywhere, started in ``<T>/started-in``; returns the one absolute
    folder of ``PATH`` (it holds nothing). As ``tests/importers/test_java_search_roots.py`` builds
    it: a checkout with its converter (so the probe gets as far as the Java), no pin, no
    ``JAVA_HOME``, no ``LOCALAPPDATA``, no portable ``jre`` and none of this host's JDKs."""
    for name in ("SF_JAVA", "JAVA_HOME", "LOCALAPPDATA", "SF_MPXJ_HOME", "_JAVA_OPTIONS"):
        monkeypatch.delenv(name, raising=False)
    converter = tmp_path / "repo" / "tools" / "mpxj"
    (converter / "classes").mkdir(parents=True)
    (converter / "classes" / "MpxjToMspdi.class").write_bytes(b"\xca\xfe\xba\xbe")
    (converter / "lib").mkdir()
    (converter / "lib" / "mpxj.jar").write_bytes(b"PK\x05\x06" + b"\x00" * 18)
    (tmp_path / "repo" / "pyproject.toml").write_text("[project]\nname = 'x'\n", encoding="utf-8")
    importers = tmp_path / "repo" / "src" / "schedule_forensics" / "importers"
    importers.mkdir(parents=True)
    monkeypatch.setattr(mpp_mpxj, "__file__", str(importers / "mpp_mpxj.py"))
    nothing = tmp_path / "nothing-on-the-path"
    nothing.mkdir()
    monkeypatch.setenv("PATH", str(nothing))
    monkeypatch.setattr(mpp_mpxj, "_POSIX_JAVA_GLOBS", ())
    started_in = tmp_path / "started-in"
    started_in.mkdir()
    for path in tmp_path.rglob("*"):
        if not path.is_symlink():
            path.chmod(0o755 if path.is_dir() else path.stat().st_mode & 0o7755)
    monkeypatch.chdir(started_in)
    return nothing


def _pass_over(nothing: Path, monkeypatch: pytest.MonkeyPatch, java_home: str = "jdk") -> None:
    """Three settings that name a folder by a relative path, as ADR-0556 decision 5 writes them."""
    monkeypatch.setenv("JAVA_HOME", java_home)
    monkeypatch.setenv("LOCALAPPDATA", "appdata")
    monkeypatch.setenv("PATH", os.pathsep.join(["bin", str(nothing), "", ".", "bin"]))


def _upload(*names: str, data: bytes = b"\x00not a schedule") -> str:
    """POST ``names``, each holding ``data``, to ``/upload`` and return the page it lands on."""
    client = TestClient(create_app(SessionState()))
    files = [("files", (n, data, "application/octet-stream")) for n in names]
    resp = client.post("/upload", files=files)
    assert resp.status_code == 200 and resp.url.path == "/"
    return resp.text


def _err_rows(page: str) -> list[str]:
    """Every error row on the page, as the operator reads it with every disclosure closed."""
    return [html.unescape(_DISCLOSURE.sub("", row)) for row in _ERR_ROW.findall(page)]


def _disclosures(page: str) -> list[tuple[bool, str]]:
    """Each error row's "Show the full reason" disclosure: (open, its text, line breaks kept)."""
    return [
        (bool(m["open"]), html.unescape(m["text"].replace("<br>", "\n")))
        for row in _ERR_ROW.findall(page)
        for m in _DISCLOSURE.finditer(row)
    ]


@posix_only
def test_the_upload_page_names_the_settings_the_java_lookup_passed_over(
    no_java: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The operator's case: one ``.mpp``, no Java, three relative settings. The naming is on the
    page, whole, as a row of its own. Seen red on ``main`` + #746: the row stopped at
    "No admin rights? Extra" and the naming was nowhere."""
    _pass_over(no_java, monkeypatch)
    page = _upload("Plan.mpp")
    rows = _err_rows(page)
    assert NAMING in rows, NEEDS_746
    assert rows == [
        f"Could not import Plan.mpp: {mpp_mpxj._NO_JAVA_REASON[:160]}…",
        NAMING,
    ]
    assert _disclosures(page) == [(False, f"{mpp_mpxj._NO_JAVA_REASON} {NAMING}")]


@posix_only
def test_a_folder_of_mpp_files_is_told_once(no_java: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The class beside the case: a folder of three ``.mpp`` files on that machine. Each file keeps
    its row; the naming — the machine's, probed once for the ingest — is said once, not three
    times."""
    _pass_over(no_java, monkeypatch)
    page = _upload("Plan_v1.mpp", "Plan_v2.mpp", "Plan_v3.mpp")
    rows = _err_rows(page)
    assert rows.count(NAMING) == 1, NEEDS_746
    assert [opened for opened, _text in _disclosures(page)] == [False, False, False]
    files = [row for row in rows if row != NAMING]
    assert [row.split(":", 1)[0] for row in files] == [
        f"Could not import Plan_v{n}.mpp" for n in (1, 2, 3)
    ]
    assert not any("Passed over" in row for row in files)


@posix_only
def test_each_file_keeps_its_row_and_the_reasons_middle_is_not_dumped(
    no_java: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The row is the reason's opening — its first 160 characters, byte for byte what the page
    showed before — and its cut is marked. The middle, the generic advice, is not on the page as
    the operator reads it: it is only behind the row's closed "Show the full reason"."""
    _pass_over(no_java, monkeypatch)
    page = _upload("Plan.mpp")
    row = f"Could not import Plan.mpp: {mpp_mpxj._NO_JAVA_REASON[:160]}…"
    assert row in _err_rows(page)
    [(opened, whole)] = _disclosures(page)
    shown = _DISCLOSURE.sub("", page)
    middle = mpp_mpxj._NO_JAVA_REASON[160:]
    for words in ("aka.ms/download-jdk", "winget install", "no PATH change needed"):
        assert words in middle  # the oracle: each is the reason's own, past the cut
        assert words in whole and not opened
        assert words not in shown


@posix_only
def test_with_nothing_passed_over_nothing_is_named(no_java: Path) -> None:
    """The twin: no relative setting, so the reason is ADR-0556's old text alone. The page names
    nothing — no naming is ever made up — and the file's row is the same marked opening."""
    page = _upload("Plan.mpp")
    assert _err_rows(page) == [f"Could not import Plan.mpp: {mpp_mpxj._NO_JAVA_REASON[:160]}…"]
    assert _disclosures(page) == [(False, mpp_mpxj._NO_JAVA_REASON)]
    assert "Passed over" not in page


def test_a_reason_that_fits_is_shown_whole_and_unmarked() -> None:
    """The other twin: a refusal shorter than the cut is the row, verbatim, with no ``…`` — the
    mark says something was left out, so it appears only when something was."""
    data = b"{ not json"
    with pytest.raises((ImporterError, ValueError)) as refused:
        parse_json_text(data.decode("utf-8-sig"))  # what the upload does with a .json's bytes
    reason = str(refused.value).splitlines()[0]
    assert 0 < len(reason) <= 160  # the twin's premise, measured, not assumed
    page = _upload("broken.json", data=data)
    assert _err_rows(page) == [f"Could not import broken.json: {reason}"]
    assert "<details" not in "".join(_ERR_ROW.findall(page))  # nothing hidden, nothing to show


@posix_only
def test_the_naming_is_escaped_like_every_row(
    no_java: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The naming carries the settings as written, so it is escaped like every other row: markup in
    a ``JAVA_HOME`` is shown as text, never rendered."""
    _pass_over(no_java, monkeypatch, java_home="<b>jdk</b>")
    page = _upload("Plan.mpp")
    assert NAMING.replace("(jdk)", "(<b>jdk</b>)") in _err_rows(page), NEEDS_746
    assert "(&lt;b&gt;jdk&lt;/b&gt;)" in page
    assert "(&lt;b&gt;jdk&lt;/b&gt;)" in "".join(m["text"] for m in _DISCLOSURE.finditer(page))
    assert "<b>jdk</b>" not in page


def _refuse_with(reason: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Every upload is refused with ``reason``, standing in for what an importer might write."""
    from schedule_forensics.web import routes_session

    def refuse(name: str, data: bytes) -> None:
        raise ImporterError(reason)

    monkeypatch.setattr(routes_session, "_parse_upload", refuse)


def test_every_line_of_a_reason_is_behind_its_row(monkeypatch: pytest.MonkeyPatch) -> None:
    """The row reads the first line; the lines after it were dropped without a mark. Now they are
    in the row's disclosure, a line each, escaped."""
    _refuse_with("first line\nsecond <line> & more", monkeypatch)
    page = _upload("plan.xer")
    assert _err_rows(page) == ["Could not import plan.xer: first line"]
    assert _disclosures(page) == [(False, "first line\nsecond <line> & more")]
    assert "first line<br>second &lt;line&gt; &amp; more" in page


def test_a_reason_longer_than_any_measured_is_bounded_and_counted(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The disclosure carries at most 4,000 characters and says how many it left out — never a
    silent cut, never an unbounded message on the page."""
    _refuse_with("y" * 5000, monkeypatch)
    page = _upload("plan.xer")
    assert _err_rows(page) == ["Could not import plan.xer: " + "y" * 160 + "…"]
    assert _disclosures(page) == [(False, "y" * 4000 + "… (1,000 more characters)")]


def test_a_disclosure_is_the_house_one_closed_and_escaped() -> None:
    """The renderer: one ``.explainer`` per row that shows less than its reason, closed, each line
    escaped and kept; none for a row that shows all of it."""
    from schedule_forensics.web.chrome import _flash_html
    from schedule_forensics.web.state import _Flash

    flash = _Flash(errors=("a.mpp: cut…", "b.xer: whole"), disclosed=((0, "cut <b>\nnext"),))
    assert _flash_html(flash) == (
        '<div class="notice err">Could not import a.mpp: cut…'
        "<details class=explainer><summary>Show the full reason</summary>"
        "<p>cut &lt;b&gt;<br>next</p></details></div>"
        '<div class="notice err">Could not import b.xer: whole</div>'
    )


def test_a_flash_that_holds_only_a_naming_still_shows_it() -> None:
    """The renderer's guard names every field it renders, so a flash holding only a naming is
    shown, never dropped in silence. No route builds one today — every naming arrives with its
    file's row — and the guard must not lean on that."""
    from schedule_forensics.web.chrome import _flash_html
    from schedule_forensics.web.state import _Flash

    assert _flash_html(_Flash(passed_over=("Passed over: X (x).",))) == (
        '<div class="notice err">Passed over: X (x).</div>'
    )


@pytest.mark.parametrize(
    ("reason", "row", "naming", "whole"),
    [
        ("", "unreadable file", "", ""),
        ("short reason", "short reason", "", ""),
        ("x" * 160, "x" * 160, "", ""),
        ("x" * 161, "x" * 160 + "…", "", "x" * 161),
        (
            "first line\nPassed over: a later line",
            "first line",
            "",
            "first line\nPassed over: a later line",
        ),
        ("first line\n  \n", "first line", "", ""),
        ("Passed over: all of it", "Passed over: all of it", "", ""),
        ("Java never passed over: lower case", "Java never passed over: lower case", "", ""),
        ("Short. Passed over: A (a) — Give it.", "Short.", "Passed over: A (a) — Give it.", ""),
        (
            "y" * 200 + " Passed over: B (b).",
            "y" * 160 + "…",
            "Passed over: B (b).",
            "y" * 200 + " Passed over: B (b).",
        ),
        ("z" * 160 + " Passed over: C (c).", "z" * 160, "Passed over: C (c).", ""),
        ("w" * 4001, "w" * 160 + "…", "", "w" * 4000 + "… (1 more character)"),
        ("v" * 4000, "v" * 160 + "…", "", "v" * 4000),
    ],
    ids=[
        "empty",
        "fits",
        "exactly_160",
        "161_is_cut",
        "first_line_only",
        "blank_lines_hide_nothing",
        "naming_alone_is_the_row",
        "case_and_colon_matter",
        "short_with_naming",
        "long_with_naming",
        "160_before_naming",
        "4001_is_bounded",
        "4000_is_whole",
    ],
)
def test_the_row_the_naming_and_the_disclosure_split_one_reason(
    reason: str, row: str, naming: str, whole: str
) -> None:
    """Where the split falls, case by case: only the first line is the row, a cut is marked, only
    ``Passed over: `` (that case, that colon) after some text opens a naming, and the disclosure
    holds the whole reason exactly when the row and the naming show less of it."""
    from schedule_forensics.web.routes_session import _refusal_parts

    assert _refusal_parts(reason) == (row, naming, whole)
