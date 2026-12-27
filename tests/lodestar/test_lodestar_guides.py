"""The two guides of the release kit say what the program is (``lodestar/INSTALL.md`` and
``lodestar/MANUAL.md``, printed by ``tools/lodestar/build_kit.py``):

* the version in them is the program's own, everywhere it stands;
* every menu entry they name in bold with ▸ (``**Format ▸ Timescale…**``) is an entry of THAT menu
  on a page the program serves, word for word;
* every picture is there, is a picture, and is used; together they stay under 3 MB;
* the PDFs' reader of Markdown drops no word of either guide.

Red first (2026-12-26): against copies of the guides with one version, one entry or one picture
changed (the ``_red`` tests below keep those cases), and against the tree before the guides.
"""

from __future__ import annotations

import html
import re
import sys
from pathlib import Path

import pytest
from test_lodestar_menus import MENUS, _entries, _menu, act, served, session

from schedule_forensics.web.lodestar_shell import VERSION

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT / "lodestar"
GUIDES = ("INSTALL.md", "MANUAL.md")
_NAMED = re.compile(r"\*\*([A-Z][a-z]+) ▸ (.+?)\*\*")
_PICTURE = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")


def _text(name: str) -> str:
    return (KIT / name).read_text(encoding="utf-8")


def _wrong_versions(text: str) -> list[str]:
    """Every three-part version in ``text`` that is not the program's. An address (127.0.0.1) has
    four parts and an example of Python's version or of its file says Python: neither is
    LODESTAR's."""
    found = re.findall(r"(?<![\d.])(?<!Python )(?<!python-)\d+\.\d+\.\d+(?!\.?\d)", text)
    return [v for v in found if v != VERSION]


def _on_the_page() -> dict[str, set[str]]:
    """``menu -> its entries``, over the sessions that show them all: nothing loaded, a rich
    example, a mapped pair, and that pair with its switches the other way."""
    out: dict[str, set[str]] = {m: set() for m in MENUS}
    turned = session("mapped")
    for page in ("timeline", "compare"):
        assert act(turned, "percent", page, percent="off").label
    assert act(turned, "push", "compare", push="on").label
    assert act(turned, "manual", action="mark", mark="off").label
    for st in (session("empty"), session("rich"), session("mapped"), turned):
        for page in ("timeline", "compare"):
            markup = served(st, page)
            for menu in MENUS:
                out[menu].update(html.unescape(e) for e in _entries(_menu(markup, menu)))
    return out


def _not_on_the_page(text: str, pages: dict[str, set[str]]) -> list[str]:
    named = _NAMED.findall(text)
    return [f"{menu} ▸ {entry}" for menu, entry in named if entry not in pages.get(menu, set())]


def _missing_pictures(text: str, base: Path) -> list[str]:
    starts = (b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff")
    return [
        src
        for src in _PICTURE.findall(text)
        if not (base / src).is_file() or not (base / src).read_bytes().startswith(starts)
    ]


@pytest.mark.parametrize("name", GUIDES)
def test_the_version_in_the_guide_is_the_programs(name: str) -> None:
    text = _text(name)
    assert text.startswith(f"# LODESTAR {VERSION}: ")
    assert _wrong_versions(text) == []
    # the manual's last chapter is about THIS release
    if name == "MANUAL.md":
        assert f"What is new in {VERSION.rsplit('.', 1)[0]}\n" in text


@pytest.mark.parametrize("name", GUIDES)
def test_every_menu_entry_the_guide_names_is_on_the_page(name: str) -> None:
    text = _text(name)
    assert _not_on_the_page(text, _on_the_page()) == []
    if name == "MANUAL.md":  # not vacuous: the manual walks through all six menus
        assert {menu for menu, _entry in _NAMED.findall(text)} == set(MENUS)
    # a ▸ outside the bold form would be an entry this guard cannot see
    assert text.count("▸") == len(_NAMED.findall(text))


def test_every_picture_is_there_and_used() -> None:
    used = [src for name in GUIDES for src in _PICTURE.findall(_text(name))]
    assert [m for name in GUIDES for m in _missing_pictures(_text(name), KIT)] == []
    held = {f"manual/{p.name}": p.stat().st_size for p in (KIT / "manual").iterdir()}
    assert sorted(used) == sorted(held)
    assert sum(held.values()) < 3_000_000


def test_the_checks_go_red_on_a_guide_that_is_wrong() -> None:
    manual = _text("MANUAL.md")
    pages = _on_the_page()
    assert _wrong_versions(manual.replace(f"LODESTAR {VERSION}:", "LODESTAR 2.9.0:")) == ["2.9.0"]
    file = "`python-3.14.11-amd64.exe` and `LODESTAR-2.9.0.zip`"  # Python's file is no fault
    assert _wrong_versions(file) == ["2.9.0"]
    renamed = manual.replace("Format ▸ Timescale…", "Format ▸ Time scale…", 1)
    assert _not_on_the_page(renamed, pages) == ["Format ▸ Time scale…"]
    moved = manual.replace("**Edit ▸ Logic links…**", "**Data ▸ Logic links…**", 1)
    assert _not_on_the_page(moved, pages) == ["Data ▸ Logic links…"]
    gone = manual.replace("manual/page.png", "manual/pages.png")
    assert _missing_pictures(gone, KIT) == ["manual/pages.png"]


@pytest.mark.parametrize("name", GUIDES)
def test_the_printed_guide_loses_no_word(name: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """The kit's own Markdown reader, against the source with its marks taken off."""
    monkeypatch.syspath_prepend(str(ROOT / "tools" / "lodestar"))
    monkeypatch.delitem(sys.modules, "build_kit", raising=False)
    import build_kit

    assert build_kit.version() == VERSION and VERSION in build_kit.DAYS
    body, headings = build_kit.to_html(_text(name), KIT)
    printed = html.unescape(re.sub(r"<[^>]+>", " ", body))
    source = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", _text(name))
    source = re.sub(r"(?m)^(#+ |\d+\. |- |> |\|[-|]+\|$|---$)", "", source)
    marks = str.maketrans("", "", "*`|")
    squeezed = "".join(source.translate(marks).split())
    assert "".join(printed.translate(marks).split()) == squeezed
    anchors = [anchor for _level, _title, anchor in headings]
    assert len(set(anchors)) == len(anchors)
