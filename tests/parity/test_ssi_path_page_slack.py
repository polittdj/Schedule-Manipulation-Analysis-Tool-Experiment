"""The Path Analysis page shows SSI's driving slack, not a truncation of it (ADR-0554).

``/api/driving`` -- the payload the /path grid, its bar tooltips, the Analysis page's trace grid
and the Path Analysis Excel / Word exports are built from -- served
``int(driving_slack_days)``: the engine's two-decimal value truncated toward zero, so 0.63 d
showed as 0, 7.88 d as 7 and -8.64 d as -8. Its "Driving Slack <= x d" Dependency Range compared
that truncation, so a task at 0.36 d sat inside "<= 0 d". The reference tool never truncates:
SSI's Directional Path export writes the full value ("-8.63541666666667 day") and the trace log
SSI writes into the schedule itself -- MS Project's Number field aliased "Driving Slack" beside
the text field "Trace Log Field" -- holds it to two decimals ("0.63", "7.88", "-6.12").

Three oracles, none of them produced by the engine:

1. SSI's exports for focus UID 155, transcribed to 4 dp in ``ssi_hardfile_24h_uid155/case.json``
   (fractional values on both snapshots, six negatives on the 24-hour one; no Java needed);
2. SSI's own "Driving Slack <= 0 d" run on the leveled Large Test File
   (``ssi_uid152_leveled/case.json``: Path 01 = 60 UIDs, Ignore constraints + Ignore leveling
   delay ON as SSI ran it), whose all-dependencies export puts UID 7405 at 0.360416666666667 d;
3. SSI's trace log, read at run time out of the committed intake ``.mpp`` files through the
   product's own MPXJ import (``needs_java``: CI provides Java, and its parity step fails on a
   skip). ``Hard_File_updated2.mpp`` is left out on purpose: its log is byte-identical to
   ``Hard_File_updated.mpp``'s -- SSI was not re-run after that edit, so the log describes
   another file's logic (measured in ADR-0554; the audit's verifier P4 reached the same reading).

The residual, pinned rather than hidden: at an exact half-hundredth the engine rounds half away
from zero (``model/units.py`` ROUND_HALF_UP: -2,940 min / 480 = -6.125 d -> -6.13) where SSI's log
shows -6.12 -- the nine negative rows of the logic-reestablished file, each 0.01 d. Positive ties
agree (300 / 480 = 0.625 -> 0.63 in both). Every other logged row of these five files is SSI's
logged value, digit for digit.
"""

from __future__ import annotations

import gzip
import io
import json
import shutil
import zipfile
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

import pytest
from fastapi.testclient import TestClient

from schedule_forensics.model.schedule import Schedule
from schedule_forensics.web.app import SessionState, create_app

pytestmark = pytest.mark.parity

REPO = Path(__file__).resolve().parents[2]
GOLDEN = REPO / "tests" / "fixtures" / "golden"
INTAKE = REPO / "00_REFERENCE_INTAKE" / "mpp"

#: "The page shows SSI's value to two decimals": half a hundredth of a day, plus the case file's
#: own 4-dp transcription of SSI's full-precision export (at most 0.00005 d), plus float noise.
_TWO_DP = 0.005 + 0.00005 + 1e-9

needs_java = pytest.mark.skipif(
    shutil.which("java") is None, reason="Java runtime not available in this environment"
)


def _client(filename: str, data: bytes) -> tuple[TestClient, str, Schedule]:
    """A fresh app with ONE uploaded schedule: the client, its session key, the parsed schedule."""
    state = SessionState()
    client = TestClient(create_app(state))
    up = client.post("/upload", files={"files": (filename, data, "application/octet-stream")})
    if up.status_code != 200 or len(state.schedules) != 1:
        pytest.fail(f"precondition: uploading {filename} answered {up.status_code}")
    key, sch = next(iter(state.schedules.items()))
    return client, key, sch


def _rows(client: TestClient, url: str) -> dict[int, dict[str, Any]]:
    """The /path grid's payload, by UID."""
    got = client.get(url)
    if got.status_code != 200:
        pytest.fail(f"precondition: {url} answered {got.status_code}")
    return {int(r["unique_id"]): r for r in got.json()["rows"]}


def _xlsx_column(client: TestClient, url: str, header: str) -> dict[int, str]:
    """One column of the Path Analysis Excel export, by UID (zipfile + ElementTree)."""
    got = client.get(url)
    if got.status_code != 200 or got.content[:2] != b"PK":
        pytest.fail(f"precondition: {url} answered {got.status_code}, not an .xlsx")
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    book = zipfile.ZipFile(io.BytesIO(got.content))
    shared = (
        [
            "".join(t.text or "" for t in si.iter(ns + "t"))
            for si in ET.fromstring(book.read("xl/sharedStrings.xml")).iter(ns + "si")
        ]
        if "xl/sharedStrings.xml" in book.namelist()
        else []
    )
    table = []
    for row in ET.fromstring(book.read("xl/worksheets/sheet1.xml")).iter(ns + "row"):
        cells = []
        for c in row.iter(ns + "c"):
            v = c.find(ns + "v")
            if c.get("t") == "s" and v is not None and v.text is not None:
                cells.append(shared[int(v.text)])
            elif c.get("t") == "inlineStr":
                cells.append("".join(t.text or "" for t in c.iter(ns + "t")))
            else:
                cells.append((v.text or "") if v is not None else "")
        table.append(cells)
    if not table or "UID" not in table[0] or header not in table[0]:
        pytest.fail(f"precondition: the export's header lost UID / {header}: {table[:1]}")
    uid, col = table[0].index("UID"), table[0].index(header)
    return {int(r[uid]): (r[col] if len(r) > col else "") for r in table[1:] if r}


def _off_two_dp(shown: dict[int, float | None], ssi: dict[int, float]) -> dict[int, object]:
    """Every UID whose shown figure is NOT SSI's value to two decimals (absent counts as off)."""
    off: dict[int, object] = {}
    for u, want in ssi.items():
        v = shown.get(u)
        if v is None or not abs(v - want) <= _TWO_DP:
            off[u] = (v, want)
    return off


@pytest.mark.parametrize("snapshot", ["Hard_File_updated3", "Hard_File_updated4_24h"])
def test_path_grid_and_excel_show_ssis_driving_slack_to_two_decimals(snapshot: str) -> None:
    """Every predecessor of focus UID 155 shows SSI's Driving Slack to two decimals -- on the
    /path grid's payload and in its Excel export -- fractional and negative values included."""
    case = json.loads((GOLDEN / "ssi_hardfile_24h_uid155" / "case.json").read_text("utf-8"))
    ssi = {int(u): float(d) for u, d in case[snapshot]["driving_slack_days_by_uid"].items()}
    if not any(d != int(d) for d in ssi.values()):
        pytest.fail("precondition: the SSI oracle carries no fractional value to discriminate")
    raw = gzip.decompress(
        (GOLDEN / "ssi_hardfile_24h_uid155" / f"{snapshot}.mspdi.xml.gz").read_bytes()
    )
    client, key, _ = _client(f"{snapshot}.mspdi.xml", raw)
    rows = _rows(client, f"/api/driving/{key}?target=155")
    if not set(ssi) <= set(rows):
        pytest.fail(f"precondition: the trace lost SSI rows {sorted(set(ssi) - set(rows))}")
    grid = {u: rows[u]["driving_slack_days"] for u in ssi}
    sheet = _xlsx_column(client, f"/export/xlsx/path/{key}?target=155", "Driving slack (d)")
    excel = {u: (float(sheet[u]) if sheet.get(u) else None) for u in ssi}
    wrong = {
        name: off
        for name, off in (
            ("/api/driving (the /path grid)", _off_two_dp(grid, ssi)),
            ("/export/xlsx/path 'Driving slack (d)'", _off_two_dp(excel, ssi)),
        )
        if off
    }
    assert not wrong, f"{snapshot}: (shown, SSI) where the page is not SSI to 2 dp: {wrong}"


@pytest.fixture(scope="module")
def leveled() -> tuple[TestClient, str]:
    raw = gzip.decompress(
        (GOLDEN / "ssi_uid152_leveled" / "Large_Test_File_Leveled.mspdi.xml.gz").read_bytes()
    )
    client, key, _ = _client("Large_Test_File_Leveled.mspdi.xml", raw)
    return client, key


@pytest.mark.parametrize(
    "flags", ["&ignore_constraints=1&ignore_leveling=1", ""], ids=["options-on", "options-off"]
)
def test_driving_slack_at_most_0_d_keeps_ssis_own_path_01_run(
    leveled: tuple[TestClient, str], flags: str
) -> None:
    """The Dependency Range "Driving Slack <= 0 d" keeps exactly SSI's own <= 0 d run: the 60
    Path-01 UIDs, and not UID 7405 at 0.36 d (which ``int()`` turned into 0 and kept)."""
    case = json.loads((GOLDEN / "ssi_uid152_leveled" / "case.json").read_text("utf-8"))
    path01 = {int(u) for u in case["critical_path_01_slack_by_uid"]}
    alldeps = {int(u): float(d) for u, d in case["all_dependencies_driving_slack_by_uid"].items()}
    if {u for u, d in alldeps.items() if 0 < d < 1} != {7405}:
        pytest.fail("precondition: SSI's export no longer has exactly one row under one day")
    client, key = leveled
    full = _rows(client, f"/api/driving/{key}?target=152{flags}")
    if 7405 not in full or not path01 < set(full):
        pytest.fail("precondition: the full trace no longer holds SSI's 60 rows and UID 7405")
    ranged = _rows(client, f"/api/driving/{key}?target=152&range_mode=slack&range_days=0{flags}")
    assert set(ranged) == path01, (
        f"'Driving Slack <= 0 d' kept {len(ranged)} rows where SSI's own run kept "
        f"{len(path01)}: extra {sorted(set(ranged) - path01)}, "
        f"missing {sorted(path01 - set(ranged))}"
    )


#: SSI-logged intake file -> the pinned residual {UID: (page, SSI's log)}: the exact
#: half-hundredths the engine rounds away from zero and SSI's log rounds toward +inf.
_LOGGED: dict[str, dict[int, tuple[float, float]]] = {
    "Hard_File.mpp": {},
    "Hard_File_updated.mpp": {},
    "Hard_File_updated3.mpp": {},
    "Hard_File_updated4 24 hour calendar.mpp": {},
    "Hard_File_updated_with_logic_reestablished.mpp": {
        **dict.fromkeys((94, 147, 157, 179, 180), (-6.13, -6.12)),
        **dict.fromkeys((178, 181, 188, 189), (-7.13, -7.12)),
    },
}


@needs_java
@pytest.mark.parametrize("name", sorted(_LOGGED))
def test_path_grid_shows_ssis_own_trace_log_value(name: str) -> None:
    """On every row SSI's trace log carries, the /path grid shows SSI's own two-decimal value --
    except the pinned half-hundredth residual, which is exactly the listed rows."""
    path = INTAKE / name
    if not path.is_file():
        pytest.fail(f"precondition: {path} is not committed")
    client, key, sch = _client(name, path.read_bytes())
    logged: dict[int, tuple[str | None, str]] = {}
    for t in sch.tasks:
        label = t.custom_field("Trace Log Field") or ""
        if label.startswith("Path "):
            logged[t.unique_id] = (t.custom_field("Driving Slack"), label)
    if len(logged) < 80:
        pytest.fail(f"precondition: {name} no longer carries SSI's trace log ({len(logged)} rows)")
    # MS Project does not store a Number field's default 0; SSI leaves it only on its 0-day rows
    blank = {u for u, (raw, label) in logged.items() if raw is None}
    if any(logged[u][1] != "Path 01" for u in blank):
        pytest.fail(f"precondition: a blank logged slack outside Path 01 in {name}")
    ssi = {u: float(raw) if raw is not None else 0.0 for u, (raw, _) in logged.items()}
    feeds = {r.predecessor_id for r in sch.relationships if r.successor_id in ssi}
    if [u for u in ssi if u not in feeds] != [155]:
        pytest.fail(f"precondition: SSI's focus (the log's one sink) is not UID 155 in {name}")
    rows = _rows(client, f"/api/driving/{key}?target=155")
    if not set(ssi) <= set(rows):
        pytest.fail(f"precondition: the trace lost logged rows {sorted(set(ssi) - set(rows))}")
    differ = {
        u: (rows[u]["driving_slack_days"], want)
        for u, want in ssi.items()
        if rows[u]["driving_slack_days"] != want
    }
    assert differ == _LOGGED[name], (
        f"{name}: (page, SSI's log) where the page is not SSI's logged value -- the pinned "
        f"residual is {_LOGGED[name]}, got {differ}"
    )
