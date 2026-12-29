"""The program is Marco (ADR-0597): the name a person reads, and the older name where it must stay.

Three claims. (1) Nothing the program shows names LODESTAR but a sentence that dates a version.
(2) The marks a restore looks for inside an export ARE still LODESTAR's: rename one and every file
already exported stops opening — so they are typed here, never read out of the module. (3) A
computer set up for LODESTAR keeps working: its two settings, its Desktop shortcut."""

from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest

from schedule_forensics.lodestar import mpp_bridge, shortcut
from schedule_forensics.reports import pdf, pptx, session_payload
from schedule_forensics.web import lodestar_shell

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src" / "schedule_forensics"
#: The strings that name LODESTAR on purpose, by the file and the words round the name.
ALLOWED = {
    ("lodestar/mpp_bridge.py", "LODESTAR_MPXJ"),  # the older settings, still read
    ("lodestar/mpp_bridge.py", "LODESTAR_JAVA"),
    ("lodestar/shortcut.py", "LODESTAR"),  # the older shortcut's own name
    ("reports/pptx.py", "LODESTAR slide: "),  # the export's marks
    ("reports/pptx.py", "LODESTAR item: "),
    ("reports/session_payload.py", "LODESTAR"),
    ("reports/session_payload.py", "the workbook carries no LODESTAR settings sheet"),
}


def _shown_strings(path: Path) -> list[str]:
    """Every string literal of a module that is no docstring — what the program can say."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    docs = {
        id(n.value)
        for n in ast.walk(tree)
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant)
    }
    return [
        n.value
        for n in ast.walk(tree)
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docs
    ]


def _stale(text: str) -> bool:
    """``LODESTAR`` with no version after it: the program's present name, said wrong."""
    return re.search(r"LODESTAR(?! \d)", text) is not None


def test_nothing_the_program_says_calls_it_lodestar() -> None:
    names = (SRC.parent / "schedule_forensics" / d for d in ("lodestar", "web", "reports"))
    files = [p for d in names for p in sorted(d.glob("*.py"))]
    files = [
        p for p in files if p.parent.name != "web" or p.name.startswith(("lodestar", "onepager"))
    ]
    assert len(files) > 30
    found = {
        (p.relative_to(SRC).as_posix(), s) for p in files for s in _shown_strings(p) if _stale(s)
    }
    assert found == ALLOWED
    # the scripts: a string in code, never a comment
    for js in sorted((SRC / "web" / "static").glob("lodestar_*.js")):
        code = re.sub(r"/\*.*?\*/", "", js.read_text(encoding="utf-8"), flags=re.S)
        code = "\n".join(re.split(r"(?:^|\s)//", line)[0] for line in code.splitlines())
        assert not _stale(code), js.name


def test_the_launchers_and_the_guides_say_marco() -> None:
    kit = ROOT / "marco"
    for name in ("Marco.bat", "Marco.command", "marco.sh"):
        text = (kit / name).read_text(encoding="utf-8")
        assert "LODESTAR" not in text and "Marco.pyz" in text, name
    assert lodestar_shell.NAME == "Marco"
    assert not (ROOT / "lodestar").exists()  # the kit's folder moved whole


def test_the_marks_inside_an_export_keep_their_name() -> None:
    assert (pptx.SETTINGS_DESCR, pptx.ITEM_DESCR) == ("LODESTAR slide: ", "LODESTAR item: ")
    assert pptx.CUSTOM_XML_NS == "urn:lodestar:session"
    assert (session_payload.ROOT, session_payload.SETTINGS_SHEET) == ("lodestar", "LODESTAR")
    assert pdf.ATTACHMENT_NAME == "lodestar-session.json"


def test_the_older_settings_are_read_after_the_new_ones() -> None:
    assert mpp_bridge._MPXJ_PINS == ("MARCO_MPXJ", "LODESTAR_MPXJ", "SF_MPXJ_HOME")
    assert mpp_bridge._JAVA_PINS == ("MARCO_JAVA", "LODESTAR_JAVA", "SF_JAVA")


@pytest.mark.parametrize("suffix", [".lnk", ".desktop", ".app"])
def test_an_older_shortcut_is_named_and_left_alone(tmp_path: Path, suffix: str) -> None:
    made = tmp_path / f"Marco{suffix}"
    assert shortcut._old_shortcut(made) == ""  # none there: nothing to say
    old = tmp_path / f"LODESTAR{suffix}"
    old.write_bytes(b"the older program's")
    said = shortcut._old_shortcut(made)
    assert "“LODESTAR” is still on the Desktop" in said and "delete it when" in said
    assert old.read_bytes() == b"the older program's"
