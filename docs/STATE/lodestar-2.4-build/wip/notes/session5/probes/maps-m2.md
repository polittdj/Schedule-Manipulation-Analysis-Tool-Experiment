# Probe scripts from `maps/m2/` (session 5, scratch-only until now)

Kept verbatim so a later session can re-run them; paths inside them name this session's scratchpad (`/tmp/claude-0/s/681654402863/scratchpad/...`) and must be re-rooted. Testimony, not evidence: re-run before trusting.

## `cmp_fixtures.py` (7743 bytes, sha256 8b8834a0a9335693)

```text
"""M2 comparator probe, part 2 (ruling 6): the committed MSPDI fixtures.

For each fixture and a sample of targets: the Path page's OWN rows (web.driving._driving_data,
what /api/driving serves) against LODESTAR's replica (schedule_slack.driving_slack on
schedule_read.read_mspdi's Schedule) — the figure each would SHOW for every task of the trace.
The page's figure is json.dumps(row value) run through path.js's own fmt() in node; LODESTAR's
is format_days(SlackTable.days(uid)).
"""

from __future__ import annotations

import gzip
import io
import json
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from decimal import Decimal
from pathlib import Path

from schedule_forensics.engine.cpm import compute_cpm
from schedule_forensics.engine.driving_slack import compute_driving_slack
from schedule_forensics.importers.mspdi import parse_mspdi_text
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports import schedule_slack as ss
from schedule_forensics.web import driving as web_driving

ROOT = Path("/home/user/Schedule-Manipulation-Analysis-Tool-Experiment")
FIXTURES = ROOT / "tests" / "fixtures"
STATIC = ROOT / "src/schedule_forensics/web/static"
OUT = Path(__file__).resolve().parent
GOLDEN_TARGETS = {67, 145, 152, 155}
PER_FILE = int(sys.argv[1]) if len(sys.argv) > 1 else 12
BUDGET_S = float(sys.argv[2]) if len(sys.argv) > 2 else 420.0

# ── red before green: a mutant on either side must be SEEN (M2_MUTANT=even | int) ──
import os
from decimal import ROUND_HALF_EVEN

_MUTANT = os.environ.get("M2_MUTANT", "")
if _MUTANT == "even":  # LODESTAR rounding half to even
    def _even(self, uid):
        minutes = self.of(uid)
        if minutes is None:
            return None
        return (Decimal(minutes) / Decimal(self.per_day)).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_EVEN
        )
    ss.SlackTable.days = _even
elif _MUTANT == "int":  # the page as G23's text describes it: int() of the engine's days
    web_driving._shown_days = lambda days: float(int(days))
print(f"MUTANT: {_MUTANT or 'none'}")

t0 = time.time()


def root_tag(data: bytes) -> str:
    try:
        for _event, element in ET.iterparse(io.BytesIO(data), events=("start",)):
            return str(element.tag).rpartition("}")[2]
    except ET.ParseError:
        pass
    return ""


def load(relative: str) -> bytes:
    data = (FIXTURES / relative).read_bytes()
    return gzip.decompress(data) if relative.endswith(".gz") else data


corpus = []
for path in sorted(FIXTURES.rglob("*")):
    if path.name.endswith((".xml", ".xml.gz")) and path.is_file():
        rel = path.relative_to(FIXTURES).as_posix()
        if root_tag(load(rel)) == "Project":
            corpus.append(rel)
# small files first, so a time budget cuts only the large ones
corpus.sort(key=lambda rel: (FIXTURES / rel).stat().st_size)

records: list[dict] = []  # one per (fixture, target, uid)
per_file: list[str] = []
skipped: list[str] = []
refused: list[str] = []
trace_diffs: list[str] = []
for rel in corpus:
    if time.time() - t0 > BUDGET_S:
        skipped.append(rel)
        continue
    t1 = time.time()
    data = load(rel)
    product = parse_mspdi_text(data.decode("utf-8-sig", errors="replace"), source_file=rel)
    mine = sr.read_mspdi(data, rel)
    cpm = compute_cpm(product)
    scheduled = sorted(t.unique_id for t in product.tasks if not t.is_summary and t.is_active)
    step = max(1, len(scheduled) // PER_FILE)
    targets = sorted(set(scheduled[::step][:PER_FILE]) | (GOLDEN_TARGETS & set(scheduled)))
    n = 0
    for target in targets:
        payload = web_driving._driving_data(product, cpm, target, 10, 20)
        rows = {row["unique_id"]: row["driving_slack_days"] for row in payload["rows"]}
        engine = compute_driving_slack(product, target_uid=target, cpm_result=cpm)
        try:
            table = ss.driving_slack(mine, target)
        except ss.SlackUnavailable as unavailable:
            refused.append(f"{rel} target {target}: {unavailable.kind}")
            continue
        ours = dict(table.minutes)
        if set(ours) != set(rows):
            trace_diffs.append(f"{rel} target {target}: {sorted(set(ours) ^ set(rows))[:6]}")
            continue
        for uid, value in rows.items():
            records.append(
                {
                    "file": rel,
                    "target": target,
                    "uid": uid,
                    "page_json": json.dumps(value),
                    "lodestar": ss.format_days(table.days(uid)),
                    "minutes": engine[uid].driving_slack_minutes,
                    "ours_minutes": ours[uid],
                    "per_day": product.calendar.working_minutes_per_day,
                    "ours_per_day": table.per_day,
                }
            )
            n += 1
    per_file.append(f"{rel}: {len(targets)} targets, {n} values, {time.time() - t1:.1f} s")

gantt = (STATIC / "gantt.js").read_text(encoding="utf-8")
path_js = (STATIC / "path.js").read_text(encoding="utf-8")
fmt_mdy = re.search(r"  function fmtMDY\(iso\) \{.*?\n  \}\n", gantt, re.S)
fmt = re.search(r"  function fmt\(v\) \{.*?\n  \}\n", path_js, re.S)
assert fmt_mdy and fmt
node_src = (
    "var fs = require('fs');\n"
    + fmt_mdy.group(0)
    + "var SFGantt = { fmtMDY: fmtMDY };\n"
    + fmt.group(0)
    + "var rows = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));\n"
    + "fs.writeFileSync(process.argv[3], JSON.stringify(rows.map(fmt)));\n"
)
(OUT / "cmpf_fmt.js").write_text(node_src, encoding="utf-8")
(OUT / "cmpf_in.json").write_text(
    "[" + ",".join(r["page_json"] for r in records) + "]", encoding="utf-8"
)
subprocess.run(
    ["node", str(OUT / "cmpf_fmt.js"), str(OUT / "cmpf_in.json"), str(OUT / "cmpf_out.json")],
    check=True,
)
pages = json.loads((OUT / "cmpf_out.json").read_text(encoding="utf-8"))
assert len(pages) == len(records)

different_number = []
different_minutes = []
text_same = 0
frac = neg = ties = 0
kinds: dict[str, int] = {}
for record, page in zip(records, pages, strict=True):
    figure = record["lodestar"].removesuffix(" d")
    if Decimal(page) != Decimal(figure):
        different_number.append((record, page))
    if record["minutes"] != record["ours_minutes"] or record["per_day"] != record["ours_per_day"]:
        different_minutes.append(record)
    m, p = record["minutes"], record["per_day"]
    if m % p:
        frac += 1
    if m < 0:
        neg += 1
    if (1000 * m) % p == 0 and abs(1000 * m // p) % 10 == 5:
        ties += 1
    if page == figure:
        text_same += 1
    else:
        kind = "zero" if Decimal(figure) == 0 else "whole" if "." not in page else "one decimal"
        kinds[kind] = kinds.get(kind, 0) + 1

print("\n".join(per_file))
print(f"fixtures in the corpus: {len(corpus)}; read: {len(per_file)}; skipped for time: {skipped}")
print(f"refused by LODESTAR's replica: {refused[:5]} ({len(refused)})")
print(f"trace differs: {trace_diffs[:5]} ({len(trace_diffs)})")
print(f"values compared: {len(records):,} — not a whole day: {frac:,}; negative: {neg:,}; "
      f"exact ties (x.xx5): {ties:,}")
print(f"  minutes or per-day differ: {len(different_minutes)} {different_minutes[:3]}")
print(f"  a DIFFERENT NUMBER shown: {len(different_number)} {different_number[:3]}")
print(f"  same text: {text_same:,}; text differs only as {kinds}")
print(f"day lengths met: {sorted({r['per_day'] for r in records})}")
print(f"total {time.time() - t0:.0f} s")
(OUT / "cmp_fixtures_records.json").write_text(
    json.dumps({"per_file": per_file, "n": len(records), "skipped": skipped}), encoding="utf-8"
)
sys.exit(1 if different_number or different_minutes or trace_diffs else 0)
```

## `cmp_sweep.py` (7308 bytes, sha256 573e9b1a44f473e6)

```text
"""M2 comparator probe, part 1 (ruling 6): a synthetic sweep.

PRODUCT   : model.units.minutes_to_days (what DrivingSlackResult.driving_slack_days is), then the
            Path page's own _shown_days (web/driving.py) -> json.dumps -> path.js's own fmt()
            (the function TEXT is cut out of the shipped scripts and run in node).
LODESTAR  : schedule_slack.SlackTable.days, then format_days.

Finds an input (minutes, minutes-per-day) on which the two would show different FIGURES, or
counts how many it tried. Red-before-green: two mutant comparators (half-to-even, float round)
must be SEEN to differ on the same population, or the sweep proves nothing.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from decimal import ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal
from pathlib import Path

from schedule_forensics.model.units import minutes_to_days
from schedule_forensics.reports import schedule_slack as ss
from schedule_forensics.web import driving as web_driving

ROOT = Path("/home/user/Schedule-Manipulation-Analysis-Tool-Experiment")
STATIC = ROOT / "src/schedule_forensics/web/static"
OUT = Path(__file__).resolve().parent

t0 = time.time()


def is_tie(m: int, p: int) -> bool:
    """m / p has EXACTLY a 5 in the third decimal and nothing after it."""
    return (1000 * m) % p == 0 and abs(1000 * m // p) % 10 == 5


def lodestar_table(ms: list[int], p: int) -> ss.SlackTable:
    return ss.SlackTable(1, tuple(enumerate(ms)), p, ())


pairs = 0
ties = 0
decimal_diffs: list[tuple[int, int, str, str]] = []
mut_even = 0  # pairs where a half-to-even comparator WOULD differ from the product
mut_float = 0  # pairs where round(m / p, 2) on floats WOULD differ from the product
tie_dirs = {"away": 0, "other": 0}
shown: dict[str, tuple[int, int]] = {}  # product Decimal text -> first (m, p) that gave it


def sweep(ps: list[int], lo: int, hi: int) -> None:
    global pairs, ties, mut_even, mut_float
    ms = list(range(lo, hi + 1))
    for p in ps:
        table = lodestar_table(ms, p)
        dp = Decimal(p)
        for i, m in enumerate(ms):
            product = minutes_to_days(m, minutes_per_day=p)
            ours = table.days(i)
            pairs += 1
            if ours != product or str(ours) != str(product):
                decimal_diffs.append((m, p, str(product), str(ours)))
            exact = Decimal(m) / dp
            if exact.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN) != product:
                mut_even += 1
            if Decimal(repr(round(m / p, 2))) != product:
                mut_float += 1
            if is_tie(m, p):
                ties += 1
                # half UP in decimal's sense = away from zero
                away = abs(product) > abs(exact)
                tie_dirs["away" if away else "other"] += 1
            shown.setdefault(str(product), (m, p))


# A: every day length from 1 to 1500 minutes, every minute from -1500 to 1500
sweep(list(range(1, 1501)), -1500, 1500)
a_pairs = pairs
# B: the day lengths a calendar really has, far out (+-150,000 minutes = +-312 eight-hour days)
REAL = [360, 420, 450, 480, 510, 540, 600, 720, 1440]
sweep(REAL, -150_000, 150_000)
# C: a few huge slacks (a schedule decades long): +-10^7 minutes around ties of an 8-hour day
for p in (480, 600, 1440):
    ms = [k * p + d for k in (10_000, 20_833, -10_000, -20_833) for d in range(-700, 701)]
    table = lodestar_table(ms, p)
    for i, m in enumerate(ms):
        product = minutes_to_days(m, minutes_per_day=p)
        ours = table.days(i)
        pairs += 1
        if ours != product or str(ours) != str(product):
            decimal_diffs.append((m, p, str(product), str(ours)))
        if is_tie(m, p):
            ties += 1
        shown.setdefault(str(product), (m, p))

print(f"pairs compared: {pairs:,} (A {a_pairs:,}); exact ties among them: {ties:,}")
print(f"tie direction on the product: {tie_dirs}")
print(f"Decimal or str() differences LODESTAR vs product: {len(decimal_diffs)} {decimal_diffs[:5]}")
print(f"MUTANT half-to-even would differ on {mut_even:,} pairs; MUTANT float round on {mut_float:,}")
print(f"distinct two-decimal values reached: {len(shown):,}; sweep took {time.time() - t0:.0f} s")

# ── what each side SHOWS for every distinct value ─────────────────────────────────────────────
values = sorted(shown, key=Decimal)
product_json = [json.dumps(web_driving._shown_days(Decimal(v))) for v in values]
lodestar_text = [ss.format_days(Decimal(v)) for v in values]

gantt = (STATIC / "gantt.js").read_text(encoding="utf-8")
path_js = (STATIC / "path.js").read_text(encoding="utf-8")
fmt_mdy = re.search(r"  function fmtMDY\(iso\) \{.*?\n  \}\n", gantt, re.S)
fmt = re.search(r"  function fmt\(v\) \{.*?\n  \}\n", path_js, re.S)
assert fmt_mdy and fmt, "the shipped formatters were not found"
node_src = (
    "var fs = require('fs');\n"
    + fmt_mdy.group(0)
    + "var SFGantt = { fmtMDY: fmtMDY };\n"
    + fmt.group(0)
    + "var rows = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));\n"
    + "var tip = rows.map(function (v) { return ' — slack ' + v + 'd'; });\n"  # path.js:585
    + "fs.writeFileSync(process.argv[3], JSON.stringify({grid: rows.map(fmt), tip: tip}));\n"
)
(OUT / "cmp_fmt.js").write_text(node_src, encoding="utf-8")
(OUT / "cmp_in.json").write_text("[" + ",".join(product_json) + "]", encoding="utf-8")
subprocess.run(
    ["node", str(OUT / "cmp_fmt.js"), str(OUT / "cmp_in.json"), str(OUT / "cmp_out.json")],
    check=True,
)
got = json.loads((OUT / "cmp_out.json").read_text(encoding="utf-8"))
grid, tip = got["grid"], got["tip"]
assert len(grid) == len(values) == len(tip)

numeric_diffs = []
literal_same = 0
kinds: dict[str, int] = {}
for v, page, ours, hint in zip(values, grid, lodestar_text, tip, strict=True):
    figure = ours.removesuffix(" d")
    try:
        same_number = Decimal(page) == Decimal(figure)
    except Exception:  # an exponent, a date, a dash: not a figure at all
        same_number = False
    if not same_number:
        numeric_diffs.append((shown[v], v, page, ours))
    if page == figure:
        literal_same += 1
    else:
        if Decimal(v) == 0:
            kind = "zero: page 0, LODESTAR 0.00"
        elif "." not in page:
            kind = "whole number: page drops .00"
        elif len(page.split(".")[1]) == 1:
            kind = "one decimal: page drops the trailing 0"
        else:
            kind = "OTHER"
        kinds[kind] = kinds.get(kind, 0) + 1
    assert hint == " — slack " + page + "d"

print(f"shown figures compared (page's fmt() in node vs format_days): {len(values):,}")
print(f"  the SAME NUMBER on both: {len(values) - len(numeric_diffs):,}; a different number: "
      f"{len(numeric_diffs)} {numeric_diffs[:5]}")
print(f"  the same TEXT on both: {literal_same:,}; text differs only as: {kinds}")
for sample in ("0.63", "7.88", "-8.64", "12.00", "7.50", "0.00", "-0.00", "0.01", "-0.01", "0.13"):
    if sample in shown:
        i = values.index(sample)
        print(f"  engine {sample!s:>7}: page shows {grid[i]!r:>8}  LODESTAR shows {lodestar_text[i]!r}")
print(f"total {time.time() - t0:.0f} s")
sys.exit(1 if decimal_diffs or numeric_diffs else 0)
```

## `m2_census.py` (2568 bytes, sha256 8c121651b2acdba2)

```text
"""M2's census plugin (scratch only): which EXISTING tests upload what KIND OF BYTES to
LODESTAR's upload door. It wraps ``lodestar_actions.perform`` in memory — every call goes
through to the real function unchanged — and writes what it saw beside this file.

G31 will sniff a list upload's first bytes; a test that today posts something that is neither a
zip, an OLE2 file nor XML to a list route pins a sentence G31 changes. This finds them by
execution instead of by reading 12 test files.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

OUT = Path(__file__).with_name("census_uploads.json")
_OLE2 = bytes.fromhex("d0cf11e0a1b11ae1")
_BOMS = (b"\xef\xbb\xbf", b"\xff\xfe\x00\x00", b"\x00\x00\xfe\xff", b"\xff\xfe", b"\xfe\xff")
records: list[dict[str, Any]] = []


def kind_of(data: bytes) -> str:
    if not data:
        return "empty"
    if data[:4] == b"PK\x03\x04":
        return "zip"
    if data[:2] == b"PK":
        return "zip-other-PK"
    if data[:8] == _OLE2:
        return "ole2"
    probe = data
    for bom in _BOMS:
        if probe.startswith(bom):
            probe = probe[len(bom) :]
            break
    if probe[:256].replace(b"\x00", b"").lstrip(b" \t\r\n")[:1] == b"<":
        return "xml-ish"
    if data.count(b"\x00") == len(data):
        return "all-zero"
    return "other"


def pytest_configure(config: Any) -> None:
    from schedule_forensics.web import lodestar_actions

    real = lodestar_actions.perform

    def perform(st: Any, history: Any, action: str, params: Any, **kw: Any) -> Any:
        outcome = real(st, history, action, params, **kw)
        if action == "upload" and kw.get("upload") is not None:
            name, data = kw["upload"]
            records.append(
                {
                    "test": os.environ.get("PYTEST_CURRENT_TEST", "").split(" (")[0],
                    "kind": (params.get("kind") or "list"),
                    "page": params.get("page"),
                    "slot": params.get("slot"),
                    "bytes": kind_of(data),
                    "size": len(data),
                    "name": name,
                    "label": outcome.label,
                    "status": outcome.status,
                    "toast": (outcome.toast or "")[:160],
                }
            )
        return outcome

    lodestar_actions.perform = perform


def pytest_sessionfinish(session: Any, exitstatus: int) -> None:
    OUT.write_text(json.dumps(records, indent=0, ensure_ascii=False), encoding="utf-8")
```

## `m2_mutant_state.py` (615 bytes, sha256 bd6efce9047b533c)

```text
"""M2 scratch plugin: LodestarState with ONE extra field (what a slot generation number or an
upload gate kept on the session would be), in memory, before the tests are collected."""
from __future__ import annotations

import dataclasses
import os


def pytest_configure(config):  # noqa: ANN001, ANN201
    if os.environ.get("M2_MUTANT_FIELD") != "1":
        return
    from schedule_forensics.lodestar import server

    @dataclasses.dataclass
    class Mutant(server.LodestarState):
        slot_generation: int = 0

    Mutant.__name__ = Mutant.__qualname__ = "LodestarState"
    server.LodestarState = Mutant
```

## `probe_bridge.py` (8610 bytes, sha256 926272f2196ffe5f)

```text
"""M2 probes of lodestar/mpp_bridge.py (G31, G33, D7) — in-memory patches only, own temp folder.

Each section prints FACT lines. Nothing in the repository is written; the temp folder is this
probe's own (tempfile.tempdir is pointed at it, so the bridge's sweep looks nowhere else).
"""

from __future__ import annotations

import inspect
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
TMP = HERE / "tmp_bridge"
shutil.rmtree(TMP, ignore_errors=True)
TMP.mkdir()
tempfile.tempdir = str(TMP)

from schedule_forensics.lodestar import mpp_bridge  # noqa: E402
from schedule_forensics.web.lodestar_shell import stopped_page  # noqa: E402

OLE2 = bytes.fromhex("d0cf11e0a1b11ae1")
MPP = OLE2 + b"\0" * 600


def fresh() -> None:
    mpp_bridge._LIVE.clear()
    mpp_bridge._STOPPED = threading.Event()


def fake_java(body: str) -> str:
    """An executable that stands where java stands: argv[-2] is the input, argv[-1] the output."""
    path = TMP / f"fakejava_{abs(hash(body)) % 10**8}.py"
    path.write_text("#!" + sys.executable + "\nimport sys, time, os\n" + body, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IXUSR)
    return str(path)


def cap_with(java: str) -> mock._patch:
    mpxj = TMP / "mpxj"
    (mpxj / "classes").mkdir(parents=True, exist_ok=True)
    (mpxj / "lib").mkdir(parents=True, exist_ok=True)
    return mock.patch.object(
        mpp_bridge, "capability", lambda: mpp_bridge.Capability(True, java, mpxj, "")
    )


# ── S1 (G33): stop() returns None and never looks after _remove ────────────────────────────
print("== S1 stop() and a removal that fails")
print("FACT stop annotation:", inspect.signature(mpp_bridge.stop).return_annotation)
for label, rmtree in (("control (rmtree real)", shutil.rmtree), ("rmtree a no-op", None)):
    fresh()
    stranded = TMP / f"lodestar-mpp-s1{'a' if rmtree else 'b'}_x1"
    stranded.mkdir()
    (stranded / "input.mpp").write_bytes(MPP)
    mpp_bridge._LIVE[str(stranded)] = None  # a conversion whose thread never comes back
    noop = (lambda *a, **k: None) if rmtree is None else rmtree
    with mock.patch.object(mpp_bridge, "STOP_WAIT_S", 0.2), mock.patch.object(
        mpp_bridge.shutil, "rmtree", noop
    ):
        returned = mpp_bridge.stop()
    page = stopped_page()
    print(
        f"FACT {label}: stop() returned {returned!r}; folder still on disk: {stranded.exists()}; "
        f"copy of the schedule still there: {(stranded / 'input.mpp').exists()}; "
        f"stopped page says 'in memory and is gone': {'was in memory and is gone' in page}; "
        f"page names the folder: {stranded.name in page}"
    )
    shutil.rmtree(stranded, ignore_errors=True)

# ── S2 (G33): _STOPPED stays set for the life of the process ──────────────────────────────────
print("== S2 after stop(), every later conversion of this process")
fresh()
mpp_bridge.stop()
with cap_with(fake_java("open(sys.argv[-1], 'wb').write(b'<Project/>')\n")):
    try:
        mpp_bridge.convert(MPP, "Plan.mpp")
        said = "(converted)"
    except mpp_bridge.BridgeError as exc:
        said = str(exc)
print(f"FACT convert() after stop(): {said!r}; _STOPPED set: {mpp_bridge._STOPPED.is_set()}")
src = Path(mpp_bridge.__file__).read_text(encoding="utf-8")
print("FACT '_STOPPED.clear' in the module's source:", "_STOPPED.clear" in src)
fresh()
with cap_with(fake_java("open(sys.argv[-1], 'wb').write(b'<Project/>')\n")):
    print("FACT control, a fresh _STOPPED: convert() returns", mpp_bridge.convert(MPP, "Plan.mpp"))

# ── S5 (G31): the size is read only after the JVM exits ───────────────────────────────────────
print("== S5 an output past the cap, written at once, by a converter that then lingers")
fresh()
stamp = TMP / "s5_written_at.txt"
linger = 3.0
java = fake_java(
    "open(sys.argv[-1], 'wb').write(b'x' * 5000)\n"
    f"open({str(stamp)!r}, 'w').write(repr(time.time()))\n"
    f"time.sleep({linger})\n"
)
with cap_with(java), mock.patch.object(mpp_bridge, "MAX_SCHEDULE_BYTES", 1000):
    t0 = time.time()
    try:
        mpp_bridge.convert(MPP, "Plan.mpp")
        said = "(converted)"
    except mpp_bridge.BridgeError as exc:
        said = str(exc)
    took = time.time() - t0
past_cap_at = float(stamp.read_text()) - t0
print(f"FACT refused {took:.2f} s after the call; the output was past the cap after "
      f"{past_cap_at:.2f} s; the converter lingered {linger} s; sentence: {said!r}")
print("FACT timeouts:", mpp_bridge.CONVERT_TIMEOUT_S, mpp_bridge.VERSION_TIMEOUT_S,
      "STOP_WAIT_S", mpp_bridge.STOP_WAIT_S, "HEAP_MB", mpp_bridge.HEAP_MB)

# ── S6 (G31): convert() takes no lock — two conversions run at once ──────────────────────────
print("== S6 two convert() calls at the same time")
fresh()
java = fake_java("time.sleep(2.0)\nopen(sys.argv[-1], 'wb').write(b'<Project/>')\n")
live_seen: list[int] = []
out: list[object] = []


def one(name: str) -> None:
    try:
        out.append(mpp_bridge.convert(MPP, name))
    except BaseException as exc:  # noqa: BLE001
        out.append(exc)


with cap_with(java):
    t0 = time.time()
    threads = [threading.Thread(target=one, args=(f"P{i}.mpp",)) for i in range(2)]
    for t in threads:
        t.start()
    time.sleep(1.0)
    with mpp_bridge._LIVE_CHANGED:
        live_seen.append(len(mpp_bridge._LIVE))
        folders = list(mpp_bridge._LIVE)
    on_disk = [(Path(f) / "input.mpp").exists() for f in folders]
    for t in threads:
        t.join()
    took = time.time() - t0
print(f"FACT live conversions seen at t=1 s: {live_seen}; each with its input.mpp on disk: "
      f"{on_disk}; both done after {took:.2f} s (one alone sleeps 2.0 s); results: {out}")

# ── S6b: a conversion that stop() kills — what its request is told ───────────────────────────
print("== S6b a conversion killed by stop()")
fresh()
java = fake_java("time.sleep(30)\n")
told: list[str] = []


def victim() -> None:
    try:
        mpp_bridge.convert(MPP, "Victim.mpp")
        told.append("(converted)")
    except mpp_bridge.BridgeError as exc:
        told.append(str(exc))


with cap_with(java):
    t = threading.Thread(target=victim)
    t.start()
    time.sleep(1.0)
    t0 = time.time()
    r = mpp_bridge.stop()
    stop_took = time.time() - t0
    t.join(timeout=15)
left = [p.name for p in TMP.iterdir() if p.name.startswith("lodestar-mpp-")]
print(f"FACT stop() took {stop_took:.2f} s and returned {r!r}; the killed conversion's request "
      f"is told: {told}; private folders left: {left}")

# ── S7 (G31): capability() asks a JVM every time it is called ────────────────────────────────
print("== S7 capability(), twice, on this machine")
fresh()
calls: list[list[str]] = []
real_run = subprocess.run


def spy(argv, *a, **k):  # type: ignore[no-untyped-def]
    calls.append(list(argv))
    return real_run(argv, *a, **k)


with mock.patch.object(mpp_bridge.subprocess, "run", spy):
    t0 = time.time()
    first = mpp_bridge.capability()
    second = mpp_bridge.capability()
    took = time.time() - t0
print(f"FACT available: {first.available}; java: {first.java}; mpxj: {first.mpxj}; reason: "
      f"{first.reason[:160]!r}")
print(f"FACT processes started by two capability() calls: {len(calls)} "
      f"({[' '.join(c[-1:]) for c in calls]}) in {took:.2f} s; same answer: {first == second}")

# ── S7b (R10 site): a relative pin with the working folder gone ──────────────────────────────
print("== S7b capability() docstring says 'Never raises'")
gone = TMP / "gone"
gone.mkdir()
keep = os.getcwd()
os.chdir(gone)
gone.rmdir()
try:
    with mock.patch.dict(os.environ, {"LODESTAR_MPXJ": "relative/mpxj"}):
        try:
            got = mpp_bridge.capability()
            print("FACT capability() with a relative LODESTAR_MPXJ and no working folder:",
                  repr(got.reason[:200]))
        except BaseException as exc:  # noqa: BLE001
            print(f"FACT capability() RAISED {type(exc).__name__}: {exc}")
finally:
    os.chdir(keep)

shutil.rmtree(TMP, ignore_errors=True)
print("done")
```

## `probe_caps.py` (3992 bytes, sha256 a8e6f60b8c92960d)

```text
"""M2 probes S21 and S22.

S21 (G31's task and element caps; the contract's UNVERIFIED "400,000 minimal tasks (16.7 MB) read
     in 7.3 s at a 343 MB peak" and "a crafted <Project> of tiny elements about 26x" — "the
     attack's probes; not re-run"): each re-run here through read_mspdi, one case per process.
S22 (G36's "MPXJ's XML is not known to be deterministic"): the reference .mpp converted twice
     here and compared, byte for byte, with the committed fixture an earlier session converted.
"""

from __future__ import annotations

import gzip
import hashlib
import os
import resource
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path("/home/user/Schedule-Manipulation-Analysis-Tool-Experiment")
MB = 1024 * 1024
NS = 'xmlns="http://schemas.microsoft.com/project"'
HEAD = f'<?xml version="1.0" encoding="UTF-8"?><Project {NS}><StartDate>2026-01-05T08:00:00</StartDate>'


def crafted(kind: str) -> bytes:
    if kind == "tasks":
        body = "".join(f"<Task><UID>{i}</UID><Name>t</Name></Task>" for i in range(1, 400_001))
        return (HEAD + "<Tasks>" + body + "</Tasks></Project>").encode()
    if kind == "tiny16":
        return (HEAD + "<a/>" * (16 * MB // 4) + "</Project>").encode()
    if kind == "tiny64":
        return (HEAD + "<a/>" * ((64 * MB - 400) // 4) + "</Project>").encode()
    raise SystemExit(kind)


def one(kind: str) -> None:
    from schedule_forensics.reports import schedule_read as sr

    data = crafted(kind)
    before = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    t0 = time.monotonic()
    try:
        got = sr.read_mspdi(data, "Plan.xml")
        out = f"READ {len(got.tasks):,} tasks"
    except sr.ScheduleError as exc:
        out = f"REFUSED: {str(exc)[:110]}"
    took = time.monotonic() - t0
    after = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    print(f"FACT {kind}: {len(data) / MB:.1f} MB ({len(data):,} bytes) -> {out}; {took:.1f} s; "
          f"high-water memory {before:.0f} MB before, {after:.0f} MB after: +{after - before:.0f} "
          f"MB = {(after - before) / (len(data) / MB):.1f}x the bytes")


def twice() -> None:
    tmp = HERE / "tmp_caps"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir()
    tempfile.tempdir = str(tmp)
    from schedule_forensics.lodestar import mpp_bridge

    source = ROOT / "00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp"
    data = source.read_bytes()
    committed = gzip.decompress(
        (ROOT / "tests/fixtures/golden/ssi_uid152/Large_Test_File.mspdi.xml.gz").read_bytes())
    shas = []
    for _ in range(2):
        xml = mpp_bridge.convert(data, source.name)
        shas.append(hashlib.sha256(xml).hexdigest())
    want = hashlib.sha256(committed).hexdigest()
    print(f"FACT two conversions of {source.name} here: identical bytes: {shas[0] == shas[1]} "
          f"({len(xml):,} bytes); identical to the committed fixture ({len(committed):,} bytes): "
          f"{shas[0] == want}")
    if shas[0] != want and len(xml) == len(committed):
        diff = [i for i, (a, b) in enumerate(zip(xml, committed)) if a != b]
        print(f"FACT bytes that differ from the fixture: {len(diff)}; first at offset {diff[0]}: "
              f"{len(xml[max(0, diff[0] - 40):diff[0] + 40])} bytes around it not printed "
              "(sizes only)")
    shutil.rmtree(tmp, ignore_errors=True)


if len(sys.argv) > 1:
    twice() if sys.argv[1] == "twice" else one(sys.argv[1])
else:
    for kind in ("tasks", "tiny16", "tiny64", "twice"):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        out = subprocess.run([sys.executable, "-u", __file__, kind], capture_output=True,
                             text=True, timeout=500, env=env, check=False)
        print((out.stdout.strip() or f"FACT {kind}: NO RESULT (exit {out.returncode})") +
              (f"\n   stderr: {out.stderr.strip()[-300:]}" if out.returncode else ""))
```

## `probe_last.py` (10039 bytes, sha256 aa084a69f98e0723)

```text
"""M2's last probes. In-memory patches and this probe's own temp folder only.

S15 (D7, Law 1)  what a bridge error message carries: the converter's own text? the path of the
                 operator's file? and how private the folder and its files are while it runs.
S16 (G31)        read_mspdi's refusals, each run: DOCTYPE, a root that is not Project, the wide
                 encodings with and without a mark, and what is not XML at all.
S17 (G31)        the server's body cap is chosen by `path.endswith("/upload")`, before the route
                 is known to exist: what an UNKNOWN .../upload path gets today.
S18 (G31, G36)   which actions replace a slot's document (identity), beyond the four G31 names.
"""

from __future__ import annotations

import contextlib
import json
import shutil
import stat
import sys
import tempfile
import threading
import time
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
ROOT = Path("/home/user/Schedule-Manipulation-Analysis-Tool-Experiment")
TMP = HERE / "tmp_last"
shutil.rmtree(TMP, ignore_errors=True)
TMP.mkdir()
tempfile.tempdir = str(TMP)
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tests" / "lodestar")]

from lodestar_probe import multipart, raw_exchange, request  # noqa: E402

from schedule_forensics.lodestar import mpp_bridge  # noqa: E402
from schedule_forensics.lodestar import server as server_mod  # noqa: E402
from schedule_forensics.lodestar.server import LodestarState, serve  # noqa: E402
from schedule_forensics.reports import schedule_read as sr  # noqa: E402
from schedule_forensics.reports.onepager import OnePagerDoc  # noqa: E402
from schedule_forensics.web import lodestar_actions, lodestar_history  # noqa: E402

MPP = bytes.fromhex("d0cf11e0a1b11ae1") + b"\0" * 600
mpxj = TMP / "mpxj"
(mpxj / "classes").mkdir(parents=True)
(mpxj / "lib").mkdir()


def fake(name: str, body: str) -> str:
    path = TMP / name
    path.write_text("#!" + sys.executable + "\nimport sys, time\n" + body, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IXUSR)
    return str(path)


def convert_with(java: str, name: str = "Plan.mpp") -> str:
    mpp_bridge._LIVE.clear()
    mpp_bridge._STOPPED = threading.Event()
    cap = mpp_bridge.Capability(True, java, mpxj, "")
    with mock.patch.object(mpp_bridge, "capability", lambda: cap):
        try:
            out = mpp_bridge.convert(MPP, name)
            return f"(converted, {len(out)} bytes)"
        except mpp_bridge.BridgeError as exc:
            return str(exc)


print("== S15 what a bridge error message carries")
SECRETS = ("ALPHA-TASK-NAME", "BETA-TASK-NAME", "GAMMA-TASK-NAME", "com.secret.DeltaName")
loud = fake("loud.py", (
    "sys.stdout.write('GAMMA-TASK-NAME on stdout\\n')\n"
    "sys.stderr.write('Exception in thread \"main\" org.mpxj.MPXJException: ALPHA-TASK-NAME\\n"
    "\\tat org.mpxj.X(X.java:1)\\nCaused by: java.lang.RuntimeException: BETA-TASK-NAME\\n"
    "Caused by: com.secret.DeltaName: x\\n')\nsys.exit(1)\n"))
said = convert_with(loud)
print(f"FACT a converter that exits 1 shouting four made-up secrets -> {said!r}")
print(f"FACT secrets in that message: {[s for s in SECRETS if s in said]}")
silent = fake("silent.py", "sys.exit(0)\n")
print(f"FACT a converter that exits 0 and writes nothing -> {convert_with(silent)!r}")
named = convert_with(loud, "C:\\Users\\jdoe\\Top Secret Program\\Plan\x07 A.mpp")
print(f"FACT a name with a Windows path and a control character is shown as: "
      f"{named.split(' (exit')[0]!r}; path parts in the message: "
      f"{[s for s in ('jdoe', 'Top Secret Program', 'Users') if s in named]}")
slow = fake("slow.py", "time.sleep(0.8)\nopen(sys.argv[-1], 'wb').write(b'<Project/>')\n")
seen: dict[str, str] = {}


def watch() -> None:
    for _ in range(100):
        with mpp_bridge._LIVE_CHANGED:
            live_now = list(mpp_bridge._LIVE)
        for folder in live_now:
            try:
                seen["folder"] = oct(stat.S_IMODE(Path(folder).stat().st_mode))
                for item in Path(folder).iterdir():
                    seen[item.name] = oct(stat.S_IMODE(item.stat().st_mode))
            except OSError:
                pass
        time.sleep(0.02)


watcher = threading.Thread(target=watch, daemon=True)
watcher.start()
print(f"FACT (a slow fake converter) -> {convert_with(slow)}")
watcher.join()
print(f"FACT permission bits seen while it ran (POSIX): {seen}")

print("== S16 read_mspdi's own refusals")
NS = 'xmlns="http://schemas.microsoft.com/project"'
GOOD = f'<?xml version="1.0" encoding="UTF-8"?><Project {NS}><Name>x</Name></Project>'
WIDE = GOOD.replace('encoding="UTF-8"', 'encoding="UTF-16"')
CASES: list[tuple[str, bytes]] = [
    ("a minimal UTF-8 Project", GOOD.encode()),
    ("UTF-8 with a mark (EF BB BF)", b"\xef\xbb\xbf" + GOOD.encode()),
    ("white space, then the document", b"  \r\n\t" + GOOD.encode()),
    ("a DOCTYPE", (f'<?xml version="1.0"?><!DOCTYPE Project [<!ENTITY a "b">]>'
                   f"<Project {NS}/>").encode()),
    ("a root that is not Project", b'<Workbook xmlns="urn:x"/>'),
    ("Project with no namespace", b"<Project><Name>x</Name></Project>"),
    ("UTF-16 LE with its mark", b"\xff\xfe" + WIDE.encode("utf-16-le")),
    ("UTF-16 BE with its mark", b"\xfe\xff" + WIDE.encode("utf-16-be")),
    ("UTF-16 LE, NO mark (< then NUL)", WIDE.encode("utf-16-le")),
    ("UTF-16 BE, NO mark (NUL then <)", WIDE.encode("utf-16-be")),
    ("UTF-32 LE with its mark", b"\xff\xfe\x00\x00" + GOOD.encode("utf-32-le")),
    ("UTF-32 BE with its mark", b"\x00\x00\xfe\xff" + GOOD.encode("utf-32-be")),
    ("UTF-8 bytes that declare UTF-16", WIDE.encode()),
    ("no bytes at all", b""),
    ("an OLE2 file (.mpp, .xls)", MPP),
    ("a zip (.xlsx)", b"PK\x03\x04" + b"\0" * 60),
    ("plain text", b"this is not a workbook"),
    ("XML cut off mid-way", GOOD.encode()[:60]),
]
for label, data in CASES:
    try:
        got = sr.read_mspdi(data, "Plan.xml")
        out = f"READ: {len(got.tasks)} tasks"
    except Exception as exc:  # noqa: BLE001 - the probe names whatever comes
        out = f"{type(exc).__name__}: {str(exc)[:230]}"
    print(f"FACT {label:34s} -> {out}")

print("== S17 an unknown path that ends in /upload")
PORT = 39447
assert not (8797 <= PORT <= 8813) and PORT != 47931
server = serve(PORT, LodestarState())
thread = threading.Thread(target=lambda: server.serve_forever(poll_interval=0.05), daemon=True)
thread.start()
try:
    def declare(path: str, size: int) -> str:
        head = (f"POST {path} HTTP/1.1\r\nHost: 127.0.0.1:{PORT}\r\n"
                "Content-Type: multipart/form-data; boundary=x\r\n"
                f"Content-Length: {size}\r\n\r\n")
        got = raw_exchange(PORT, head.encode(), timeout=3) or b""
        first = got.split(b"\r\n", 1)[0].decode("latin-1")
        return f"{first!r} body {got.split(b'\r\n\r\n', 1)[-1][:90]!r}" if got else "NO ANSWER in 3 s (the server waits for the body)"

    cap = server_mod.UPLOAD_BODY_CAP
    print(f"FACT unknown /nope/upload, declared cap+1 bytes  -> {declare('/nope/upload', cap + 1)}")
    print(f"FACT unknown /nope/upload, declared cap bytes    -> {declare('/nope/upload', cap)}")
    print(f"FACT unknown /nope (a form), declared 64 KB + 1  -> "
          f"{declare('/nope', server_mod.MAX_FORM_BYTES + 1)}")
    body, ctype = multipart({}, "x.xlsx", b"hello")
    got = request(PORT, "POST", "/nope/upload", body=body, headers=[("Content-Type", ctype)],
                  timeout=10)
    print(f"FACT unknown /nope/upload, a small complete upload -> {got.status} {got.body[:60]!r}")
    big, ctype = multipart({}, "x.xlsx", b"\0" * (2 * 1024 * 1024))
    t0 = time.monotonic()
    got = request(PORT, "POST", "/nope/upload", body=big, headers=[("Content-Type", ctype)],
                  timeout=60)
    print(f"FACT unknown /nope/upload, a 2 MB upload -> {got.status} after {time.monotonic() - t0:.2f} s "
          "(read and parsed whole before the route is looked up)")
finally:
    server.shutdown()
    thread.join(timeout=10)
    server.server_close()

print("== S18 which actions replace a slot's document")
CAP = server_mod.MAX_UPLOAD_BYTES
print("FACT History's CONTENT:", lodestar_history.CONTENT)


def slots(st: LodestarState) -> dict[str, int | None]:
    out: dict[str, int | None] = {}
    for name in lodestar_history.CONTENT:
        value = getattr(st, name)
        if value is None or isinstance(value, OnePagerDoc):
            out[name] = None if value is None else id(value)
    return out


st = LodestarState()
keep: list[object] = []  # hold every document so an id is never reused


def step(label: str, act) -> None:  # noqa: ANN001
    before = slots(st)
    keep.extend(getattr(st, n) for n in before)
    result = act()
    after = slots(st)
    keep.extend(getattr(st, n) for n in after)
    moved = [n for n in after if after[n] != before.get(n)]
    said = getattr(result, "label", result)
    print(f"FACT {label:28s} -> answered {said!r}; slots whose document changed: {moved or 'none'}")


def do(action: str, **params: str):  # noqa: ANN201
    return lambda: lodestar_actions.perform(st, st.history, action, params, max_bytes=CAP)


step("example (compare)", do("example", page="compare"))
step("example (timeline)", do("example", page="timeline"))
step("title", do("title", page="compare", title="A title"))
step("swap", do("swap", page="compare"))
step("undo (of the swap)", lambda: st.history.undo(st))
step("redo (the swap again)", lambda: st.history.redo(st))
step("clear (compare)", do("clear", page="compare"))
step("undo (of the clear)", lambda: st.history.undo(st))
step("undo x3", lambda: [st.history.undo(st) for _ in range(3)][-1])
step("redo", lambda: st.history.redo(st))
print("FACT LodestarState's fields:", [f for f in LodestarState.__dataclass_fields__])
print("FACT fields NOT in History's CONTENT:",
      [f for f in LodestarState.__dataclass_fields__ if f not in lodestar_history.CONTENT])
shutil.rmtree(TMP, ignore_errors=True)
print(json.dumps("done"))
```

## `probe_main_quit.py` (2732 bytes, sha256 c9a13f7311ebedcc)

```text
"""M2 probe (G33): today's order of events at Quit, in the REAL lodestar.__main__.main().

Run as a script: main() needs the main thread (it takes the signals). A helper thread waits for
the page, posts /quit and notes when the stopped page had arrived in full; mpp_bridge.stop is
wrapped (in memory) to note WHEN it is called, on WHICH thread, and whether the clean-up flag
that mutes every further signal was already set.
"""

from __future__ import annotations

import io
import sys
import tempfile
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
TMP = HERE / "tmp_main"
TMP.mkdir(exist_ok=True)
tempfile.tempdir = str(TMP)  # the start-up sweep looks nowhere else

ROOT = Path("/home/user/Schedule-Manipulation-Analysis-Tool-Experiment")
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tests" / "lodestar")]
from lodestar_probe import form, request  # noqa: E402

import schedule_forensics.lodestar.__main__ as lm  # noqa: E402

PORT = 39451
events: list[tuple[float, str]] = []
made: list[object] = []
t0 = time.monotonic()


class Spy(lm._CleanUp):
    def __init__(self) -> None:
        made.append(self)


lm._CleanUp = Spy  # type: ignore[misc]
real_stop = lm.mpp_bridge.stop


def stop() -> None:
    begun = made[-1].begun if made else None  # type: ignore[attr-defined]
    events.append(
        (
            time.monotonic() - t0,
            f"mpp_bridge.stop() called on thread {threading.current_thread().name!r}; "
            f"clean_up.begun (signals muted) = {begun}",
        )
    )
    return real_stop()


lm.mpp_bridge.stop = stop  # type: ignore[assignment]


def press_quit() -> None:
    for _ in range(100):
        try:
            if request(PORT, "GET", "/onepager", timeout=2).status == 200:
                break
        except OSError:
            time.sleep(0.05)
    events.append((time.monotonic() - t0, "the page answers; posting /quit"))
    bye = form(PORT, "/quit", {})
    events.append(
        (
            time.monotonic() - t0,
            f"the stopped page arrived in full ({bye.status}, {len(bye.body)} bytes; says "
            f"'in memory and is gone': {'was in memory and is gone' in bye.text})",
        )
    )


helper = threading.Thread(target=press_quit, daemon=True)
helper.start()
out = io.StringIO()
real_stdout = sys.stdout
sys.stdout = out
try:
    code = lm.main(["--no-browser", "--no-shortcut", "--port", str(PORT)])
finally:
    sys.stdout = real_stdout
events.append((time.monotonic() - t0, f"main() returned {code}"))
helper.join(timeout=5)
for at, what in sorted(events):
    print(f"FACT t={at:6.3f} s  {what}")
print("FACT bound port line:", [ln for ln in out.getvalue().splitlines() if "Running at" in ln])
```

## `probe_more.py` (4742 bytes, sha256 ef8b0a6300e7c524)

```text
"""M2 probes: (S13) a folder a FINISHED conversion could not remove, then Quit; (S14) what the
Law-1 transport census says when the server starts using the bridge — through its public doors,
and through a private name. Scratch copies and in-memory patches only.
"""

from __future__ import annotations

import importlib.util
import shutil
import stat
import sys
import tempfile
import threading
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
ROOT = Path("/home/user/Schedule-Manipulation-Analysis-Tool-Experiment")
TMP = HERE / "tmp_more"
shutil.rmtree(TMP, ignore_errors=True)
TMP.mkdir()
tempfile.tempdir = str(TMP)

from schedule_forensics.lodestar import mpp_bridge  # noqa: E402
from schedule_forensics.web.lodestar_shell import stopped_page  # noqa: E402

MPP = bytes.fromhex("d0cf11e0a1b11ae1") + b"\0" * 600

print("== S13 a conversion that FINISHED but could not remove its folder, then stop()")
java = TMP / "fakejava.py"
java.write_text(
    "#!" + sys.executable + "\nimport sys\nopen(sys.argv[-1], 'wb').write(b'<Project/>')\n",
    encoding="utf-8",
)
java.chmod(java.stat().st_mode | stat.S_IXUSR)
mpxj = TMP / "mpxj"
(mpxj / "classes").mkdir(parents=True)
(mpxj / "lib").mkdir()
mpp_bridge._LIVE.clear()
mpp_bridge._STOPPED = threading.Event()
with mock.patch.object(
    mpp_bridge, "capability", lambda: mpp_bridge.Capability(True, str(java), mpxj, "")
), mock.patch.object(mpp_bridge, "_DISCARD_WAIT_S", 0), mock.patch.object(
    tempfile.TemporaryDirectory, "cleanup", lambda self: None
):
    try:
        mpp_bridge.convert(MPP, "Plan.mpp")
        said = "(converted)"
    except mpp_bridge.BridgeError as exc:
        said = str(exc)
    left = [p for p in TMP.iterdir() if p.name.startswith("lodestar-mpp-")]
    in_live = [f for f in mpp_bridge._LIVE]
    returned = mpp_bridge.stop()
still = [p.name for p in left if p.exists()]
holds = [sorted(q.name for q in p.iterdir()) for p in left if p.exists()]
print(f"FACT the upload is told: {said.replace(str(TMP), '<tmp>')!r}")
print(f"FACT folders the bridge still lists as live after it: {in_live}; stop() returned "
      f"{returned!r}; still on disk after stop(): {len(still)} folder(s) holding {holds}; the "
      f"stopped page says 'in memory and is gone': {'was in memory and is gone' in stopped_page()}")
swept = mpp_bridge.sweep()
print(f"FACT a sweep right away removes: {len(swept)} (it waits SWEEP_AFTER_S = "
      f"{mpp_bridge.SWEEP_AFTER_S} s of age)")
for p in left:
    shutil.rmtree(p, ignore_errors=True)

print("== S14 the transport census and a server that uses the bridge")
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tests" / "ai")]
spec = importlib.util.spec_from_file_location("m2_txlog", ROOT / "tests/ai/test_txlog_law1.py")
assert spec and spec.loader
tx = importlib.util.module_from_spec(spec)
sys.modules["m2_txlog"] = tx
spec.loader.exec_module(tx)

SRC = ROOT / "src" / "schedule_forensics"


def census_with(extra_server_lines: str, new_module: tuple[str, str] | None = None) -> str:
    copy = TMP / "tx" / "schedule_forensics"
    shutil.rmtree(copy.parent, ignore_errors=True)
    shutil.copytree(SRC, copy, ignore=lambda d, names: [n for n in names if not (
        n.endswith(".py") or (Path(d) / n).is_dir()) or n == "__pycache__"])
    server = copy / "lodestar" / "server.py"
    server.write_text(server.read_text(encoding="utf-8") + extra_server_lines, encoding="utf-8")
    if new_module:
        (copy / new_module[0]).write_text(new_module[1], encoding="utf-8")
    problem = tx._census_problem(tx.transport_sites(copy), tx.TRANSPORT_SITES)
    return "census GREEN (equals the pin)" if problem is None else problem.split("\n", 1)[1]


print("FACT pristine copy:", census_with(""))
print("FACT server calls the bridge's PUBLIC doors (convert, capability, stop):", census_with(
    "\nfrom schedule_forensics.lodestar import mpp_bridge as _b\n"
    "def _intake(data, name):\n    _b.capability()\n    out = _b.convert(data, name)\n"
    "    _b.stop()\n    return out\n"
))
for private in ("_STOPPED", "_LIVE", "_LIVE_CHANGED", "_converter", "_kill", "_ask_version",
                "_run_converter", "_private_dir", "_discard", "_remove"):
    print(f"FACT server reads mpp_bridge.{private}:", census_with(
        "\nfrom schedule_forensics.lodestar import mpp_bridge as _b\n"
        f"def _peek():\n    return _b.{private}\n"
    ).strip().replace("\n", " | "))
print("FACT a NEW web module that calls the public doors:", census_with("", (
    "web/lodestar_schedule.py",
    "from schedule_forensics.lodestar import mpp_bridge\n"
    "def intake(data, name):\n    return mpp_bridge.convert(data, name)\n",
)))
shutil.rmtree(TMP, ignore_errors=True)
print("done")
```

## `probe_parse_mem.py` (3445 bytes, sha256 813d4bbb6fd54d7a)

```text
"""M2 probe S20 (G31's body caps; the contract's UNVERIFIED "the multipart parse about 10.5-12x
the body (about 670-770 MB at 64 MB) ... not re-run").

What the server's OWN upload parse (lodestar/server.py::_Handler._upload, unchanged — only the
module's body cap is raised IN MEMORY to what G31 rules for a list route) costs in peak memory
and time, by the KIND of bytes: a workbook is binary, a schedule's XML is about a million short
lines, and the email parser works line by line.

One case per process (argv[1]) so one case's high-water mark is not another's. No socket: the
handler is given the body through a stand-in rfile. Sizes only are printed; nothing is kept.
"""

from __future__ import annotations

import email.message
import gzip
import io
import os
import resource
import subprocess
import sys
import time
import types
from pathlib import Path

ROOT = Path("/home/user/Schedule-Manipulation-Analysis-Tool-Experiment")
MSPDI = ROOT / "tests/fixtures/golden/ssi_uid152/Large_Test_File.mspdi.xml.gz"
MB = 1024 * 1024
CASES = {
    "xlsx-like 20 MB (random bytes; today's cap)": ("random", 20 * MB),
    "the real 22.97 MB MSPDI (the reference .mpp's XML)": ("mspdi", 0),
    "MSPDI text 64 MB (the reference XML repeated to G31's cap)": ("mspdi", 64 * MB),
    ".mpp-like 64 MB (random bytes at G31's cap)": ("random", 64 * MB),
}


def rss_mb() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024


def one(label: str) -> None:
    sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tests" / "lodestar")]
    from lodestar_probe import multipart

    from schedule_forensics.lodestar import server as server_mod

    kind, size = CASES[label]
    if kind == "random":
        data = os.urandom(size)
    else:
        xml = gzip.decompress(MSPDI.read_bytes())
        data = xml if not size else (xml * (size // len(xml) + 1))[:size]
    lines = data.count(b"\n") + 1
    body, ctype = multipart({"slot": "current", "page": "compare"}, "Plan.xml", data)
    server_mod.UPLOAD_BODY_CAP = max(server_mod.UPLOAD_BODY_CAP, len(body))  # in memory only
    headers = email.message.Message()
    headers["Content-Type"] = ctype
    headers["Content-Length"] = str(len(body))
    fake = types.SimpleNamespace(headers=headers, rfile=io.BytesIO(body))
    fake._body = types.MethodType(server_mod._Handler._body, fake)
    del data
    before = rss_mb()
    t0 = time.monotonic()
    fields, name, got = server_mod._Handler._upload(fake)  # type: ignore[arg-type]
    took = time.monotonic() - t0
    after = rss_mb()
    assert len(got) == (size or len(got)) and name == "Plan.xml" and fields["slot"] == "current"
    print(f"FACT {label}: body {len(body) / MB:.1f} MB, {lines:,} lines (mean "
          f"{len(got) / lines:.0f} bytes a line) -> parse {took:.1f} s; high-water memory "
          f"{before:.0f} MB before, {after:.0f} MB after: the parse added {after - before:.0f} MB "
          f"= {(after - before) / (len(body) / MB):.1f}x the body")


if len(sys.argv) > 1:
    one(sys.argv[1])
else:
    for label in CASES:
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        out = subprocess.run([sys.executable, "-u", __file__, label], capture_output=True,
                             text=True, timeout=400, env=env, check=False)
        print((out.stdout.strip() or f"FACT {label}: NO RESULT") +
              (f"\n   stderr: {out.stderr.strip()[-300:]}" if out.returncode else ""))
```

## `probe_real_convert.py` (3550 bytes, sha256 d1b379c6152c9d49)

```text
"""M2 probe: ONE real conversion of the reference .mpp (G31's "9.7 MB -> 23.8 MB"), and how the
converter's output file grows while it runs (what G31's "it polls the converter's output" would
see). The private folder is under this probe's own temp folder. Nothing is kept: sizes only.
"""

from __future__ import annotations

import os
import resource
import shutil
import sys
import tempfile
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
TMP = HERE / "tmp_real"
shutil.rmtree(TMP, ignore_errors=True)
TMP.mkdir()
tempfile.tempdir = str(TMP)

from schedule_forensics.lodestar import mpp_bridge  # noqa: E402
from schedule_forensics.reports import schedule_read as sr  # noqa: E402

ROOT = Path("/home/user/Schedule-Manipulation-Analysis-Tool-Experiment")
SOURCE = ROOT / sys.argv[1]
data = SOURCE.read_bytes()
print(f"FACT {SOURCE.name}: {len(data):,} bytes = {len(data) / 1e6:.2f} MB (10^6) = "
      f"{len(data) / 2**20:.2f} MiB")

samples: list[tuple[float, int, int]] = []
done = threading.Event()
t0 = time.time()


def watch() -> None:
    while not done.is_set():
        with mpp_bridge._LIVE_CHANGED:
            folders = list(mpp_bridge._LIVE)
        for folder in folders:
            out = Path(folder) / "converted.xml"
            try:
                size = out.stat().st_size
            except OSError:
                size = -1
            try:
                everything = sum(p.stat().st_size for p in Path(folder).iterdir())
            except OSError:
                everything = -1
            samples.append((time.time() - t0, size, everything))
        time.sleep(0.05)


watcher = threading.Thread(target=watch, daemon=True)
watcher.start()
try:
    xml = mpp_bridge.convert(data, SOURCE.name)
    said = ""
except mpp_bridge.BridgeError as exc:
    xml, said = b"", str(exc)
took = time.time() - t0
done.set()
watcher.join()
print(f"FACT convert() took {took:.2f} s; refusal: {said!r}")
print(f"FACT XML: {len(xml):,} bytes = {len(xml) / 1e6:.2f} MB (10^6) = {len(xml) / 2**20:.2f} MiB; "
      f"cap MAX_SCHEDULE_BYTES = {sr.MAX_SCHEDULE_BYTES:,}")
grew = [(round(t, 2), size) for t, size, _all in samples if size > 0]
first = grew[0] if grew else None
print(f"FACT samples: {len(samples)}; output first seen non-empty at {first}; last sample "
      f"{grew[-1] if grew else None}")
if grew:
    final = len(xml)
    marks = {}
    for frac in (0.1, 0.25, 0.5, 0.75, 0.9, 1.0):
        marks[frac] = next((t for t, size in grew if size >= final * frac), None)
    print(f"FACT time at which the output passed each share of its final size: {marks}")
    span = grew[-1][0] - grew[0][0]
    print(f"FACT the output grew over {span:.2f} s of the {took:.2f} s")
peak_dir = max((everything for _t, _s, everything in samples), default=0)
print(f"FACT most bytes in the private folder at one sample: {peak_dir:,}")
print("FACT private folders left:", [p.name for p in TMP.iterdir()])
if xml:
    before = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    t1 = time.time()
    schedule = sr.read_mspdi(xml, SOURCE.name)
    parse = time.time() - t1
    after = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(f"FACT read_mspdi: {parse:.2f} s; tasks {len(schedule.tasks):,}; peak RSS before "
          f"{before / 1024:.0f} MB, after {after / 1024:.0f} MB; title is non-empty: "
          f"{bool(schedule.title)}; minutes_per_day {schedule.minutes_per_day}; declared "
          f"{schedule.declared_minutes_per_day}")
shutil.rmtree(TMP, ignore_errors=True)
```

## `probe_refusals.py` (1883 bytes, sha256 4fa51bc346f11600)

```text
"""M2 probe S24 (D7 "removed on every path"): each REFUSAL path of mpp_bridge.convert — a converter
that exits 1, exits 2, exits 0 having written nothing, and one whose output passes the cap (patched
to 1,000 bytes in memory) — leaves no private folder and nothing listed as live."""

from __future__ import annotations

import shutil
import stat
import sys
import tempfile
import threading
from pathlib import Path
from unittest import mock

TMP = Path(__file__).resolve().parent / "tmp_refusal"
shutil.rmtree(TMP, ignore_errors=True)
TMP.mkdir()
tempfile.tempdir = str(TMP)

from schedule_forensics.lodestar import mpp_bridge  # noqa: E402

MPP = bytes.fromhex("d0cf11e0a1b11ae1") + b"\0" * 600
mpxj = TMP / "mpxj"
(mpxj / "classes").mkdir(parents=True)
(mpxj / "lib").mkdir()


def fake(body: str) -> str:
    path = TMP / "j.py"
    path.write_text("#!" + sys.executable + "\nimport sys\n" + body, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IXUSR)
    return str(path)


for label, body in (
    ("exit 1", "sys.exit(1)\n"),
    ("exit 2", "sys.exit(2)\n"),
    ("exit 0, nothing written", "sys.exit(0)\n"),
    ("output over the cap", "open(sys.argv[-1], 'wb').write(b'x' * 5000)\n"),
):
    mpp_bridge._LIVE.clear()
    mpp_bridge._STOPPED = threading.Event()
    cap = mpp_bridge.Capability(True, fake(body), mpxj, "")
    with mock.patch.object(mpp_bridge, "capability", lambda cap=cap: cap), mock.patch.object(
        mpp_bridge, "MAX_SCHEDULE_BYTES", 1000
    ):
        try:
            mpp_bridge.convert(MPP, "Plan.mpp")
            said = "converted"
        except mpp_bridge.BridgeError as exc:
            said = str(exc)[:70]
    left = [p.name for p in TMP.iterdir() if p.name.startswith("lodestar-mpp-")]
    print(f"FACT {label}: {said!r}; folders left: {len(left)}; live: {len(mpp_bridge._LIVE)}")
shutil.rmtree(TMP, ignore_errors=True)
```

## `probe_s13.py` (3998 bytes, sha256 c8a9674bb1b7d148)

```text
"""M2 probe S13 (G33), second attempt: a conversion that FINISHED but whose private folder could
not be removed, then Quit's stop().

The first attempt (probe_more.py) patched TemporaryDirectory.cleanup to a no-op — and the folder
vanished all the same: the holder's weakref FINALIZER (never detached, because cleanup never ran)
removed it when the holder was collected. So that run proved nothing about a leftover. Here the
removal itself is what fails (``TemporaryDirectory._rmtree`` made a no-op: what a file lock does
on Windows), which detaches the finalizer exactly as the real code path does.

In-memory patches only; everything lives under this probe's own temp folder.
"""

from __future__ import annotations

import shutil
import stat
import sys
import tempfile
import threading
import time
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
TMP = HERE / "tmp_s13"
shutil.rmtree(TMP, ignore_errors=True)
TMP.mkdir()
tempfile.tempdir = str(TMP)

from schedule_forensics.lodestar import mpp_bridge  # noqa: E402
from schedule_forensics.web.lodestar_shell import stopped_page  # noqa: E402

MPP = bytes.fromhex("d0cf11e0a1b11ae1") + b"\0" * 600
java = TMP / "fakejava.py"
java.write_text(
    "#!" + sys.executable + "\nimport sys\nopen(sys.argv[-1], 'wb').write(b'<Project/>')\n",
    encoding="utf-8",
)
java.chmod(java.stat().st_mode | stat.S_IXUSR)
mpxj = TMP / "mpxj"
(mpxj / "classes").mkdir(parents=True)
(mpxj / "lib").mkdir()
CAP = mpp_bridge.Capability(True, str(java), mpxj, "")


def folders() -> list[Path]:
    return sorted(p for p in TMP.iterdir() if p.name.startswith("lodestar-mpp-"))


def run(label: str, *, removal_fails: bool) -> None:
    mpp_bridge._LIVE.clear()
    mpp_bridge._STOPPED = threading.Event()
    patches = [mock.patch.object(mpp_bridge, "capability", lambda: CAP),
               mock.patch.object(mpp_bridge, "_DISCARD_WAIT_S", 0)]
    if removal_fails:
        patches.append(mock.patch.object(
            tempfile.TemporaryDirectory, "_rmtree", classmethod(lambda cls, *a, **k: None)))
    for p in patches:
        p.start()
    try:
        try:
            out = mpp_bridge.convert(MPP, "Plan.mpp")
            said = f"(converted: {len(out)} bytes of XML handed back)"
        except mpp_bridge.BridgeError as exc:
            said = str(exc).replace(str(TMP), "<tmp>")
    finally:
        for p in reversed(patches):
            p.stop()
    # from here on NOTHING is patched: stop() has the real shutil.rmtree to work with
    before = folders()
    listed = list(mpp_bridge._LIVE)
    returned = mpp_bridge.stop()
    after = folders()
    held = [sorted(q.name for q in p.iterdir()) for p in after]
    page = stopped_page()
    print(f"== {label}")
    print(f"FACT the upload is told: {said!r}")
    print(f"FACT folders on disk when the conversion was over: {len(before)}; the bridge lists as "
          f"live: {listed}; stop() returned {returned!r}")
    print(f"FACT folders on disk AFTER stop() (nothing patched, a real rmtree at hand): "
          f"{len(after)}, holding {held}")
    print(f"FACT the stopped page says 'in memory and is gone': "
          f"{'was in memory and is gone' in page}; names the folder: "
          f"{any(p.name in page for p in after) if after else 'n/a'}")
    young = mpp_bridge.sweep()
    # a sweep judges age by its clock: the NEXT start, more than SWEEP_AFTER_S later
    mpp_bridge._STOPPED = threading.Event()
    old = mpp_bridge.sweep(now=time.time() + mpp_bridge.SWEEP_AFTER_S + 5)
    print(f"FACT a sweep now removes {len(young)}; a sweep {mpp_bridge.SWEEP_AFTER_S + 5} s later "
          f"removes {len(old)}; folders then on disk: {len(folders())}")
    for p in folders():
        shutil.rmtree(p, ignore_errors=True)


run("control: the removal works", removal_fails=False)
run("the removal fails (TemporaryDirectory._rmtree a no-op) while the conversion ends",
    removal_fails=True)
shutil.rmtree(TMP, ignore_errors=True)
print("done")
```

## `probe_s19.py` (3216 bytes, sha256 b39f82ddb8feb0cd)

```text
"""M2 probe S19 (G31's sniff: "`<\\0` / `\\0<` with no mark -> read_mspdi, which reads or refuses
by its own rules"). What DOES the reader do with a UTF-16 MSPDI that carries no byte-order mark?
S16 showed a minimal one gets PAST the parse. Here a real committed fixture is transcoded (in
memory / in this probe's own folder) and read by LODESTAR's reader and by the product's importer.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path("/home/user/Schedule-Manipulation-Analysis-Tool-Experiment")
TMP = HERE / "tmp_s19"
shutil.rmtree(TMP, ignore_errors=True)
TMP.mkdir()

from schedule_forensics.importers import mspdi  # noqa: E402
from schedule_forensics.reports import schedule_read as sr  # noqa: E402

SOURCE = ROOT / "tests/fixtures/test_projects/TP1_Library_Progressed.xml"
utf8 = SOURCE.read_bytes()
text = utf8.decode("utf-8")
print(f"FACT fixture {SOURCE.name}: {len(utf8):,} bytes; pure ASCII: {text.isascii()}; "
      f"declares: {text[:60]!r}")
base = sr.read_mspdi(utf8, "a.xml")
names = [t.name for t in base.tasks]
target = next(n for n in names if n and n.isascii() and len(n) > 4)
accented = text.replace(f"<Name>{target}</Name>", f"<Name>{target} Café</Name>", 1)
assert accented != text


def reader(data: bytes) -> str:
    try:
        got = sr.read_mspdi(data, "a.xml")
    except sr.ScheduleError as exc:
        return f"REFUSED: {str(exc)[:150]}"
    mine = [t.name for t in got.tasks]
    odd = [n for n in mine if n not in names and "Café" not in n]
    hit = [n for n in mine if "Caf" in n]
    return (f"READ {len(mine)} tasks; names equal to the UTF-8 read: {mine == names}; the "
            f"accented name comes back as {hit!r}; names found nowhere in the original: {odd[:3]!r}")


def product(data: bytes, name: str) -> str:
    path = TMP / name
    path.write_bytes(data)
    try:
        got = mspdi.parse_mspdi(path)
    except Exception as exc:  # noqa: BLE001
        return f"REFUSED ({type(exc).__name__}): {str(exc)[:150]}"
    mine = [t.name for t in got.tasks]
    hit = [n for n in mine if "Caf" in n]
    return f"READ {len(mine)} tasks; the accented name comes back as {hit!r}"


def wide(doc: str, codec: str) -> bytes:
    return doc.replace('encoding="UTF-8"', 'encoding="UTF-16"').encode(codec)


CASES = [
    ("UTF-8, as committed", utf8),
    ("UTF-8, one name accented", accented.encode("utf-8")),
    ("UTF-16 LE, NO mark, ASCII only", wide(text, "utf-16-le")),
    ("UTF-16 BE, NO mark, ASCII only", wide(text, "utf-16-be")),
    ("UTF-16 LE, NO mark, one name accented", wide(accented, "utf-16-le")),
    ("UTF-16 BE, NO mark, one name accented", wide(accented, "utf-16-be")),
    ("UTF-16 LE, WITH its mark", b"\xff\xfe" + wide(text, "utf-16-le")),
    ("UTF-16 LE, NO mark, a DOCTYPE added",
     wide(text.replace("?>", "?><!DOCTYPE Project [<!ENTITY a 'b'>]>", 1), "utf-16-le")),
]
for label, data in CASES:
    print(f"== {label} ({len(data):,} bytes; first bytes {data[:4]!r})")
    print(f"FACT LODESTAR's reader : {reader(data)}")
    print(f"FACT the product       : {product(data, 'case.xml')}")
shutil.rmtree(TMP, ignore_errors=True)
print("done")
```

## `probe_server.py` (11907 bytes, sha256 680fd31751dbe773)

```text
"""M2 probes of lodestar/server.py and the session (G31, G33, G36) — in-process servers on fixed
ports outside the forbidden ranges, in-memory patches only, nothing written to the repository.
"""

from __future__ import annotations

import contextlib
import datetime as dt
import gc
import io
import json
import sys
import threading
import time
from pathlib import Path
from unittest import mock

ROOT = Path("/home/user/Schedule-Manipulation-Analysis-Tool-Experiment")
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tests" / "lodestar")]

from lodestar_probe import ROWS, form, multipart, raw_exchange, request  # noqa: E402
from web.onepager_twin import twin_xlsx  # noqa: E402

from schedule_forensics.lodestar import mpp_bridge  # noqa: E402
from schedule_forensics.lodestar import server as server_mod  # noqa: E402
from schedule_forensics.lodestar.server import LodestarState, serve  # noqa: E402
from schedule_forensics.reports.onepager import OnePagerDoc  # noqa: E402
from schedule_forensics.web import lodestar_actions, lodestar_history  # noqa: E402
from schedule_forensics.web import onepager as page_timeline  # noqa: E402
from schedule_forensics.web import onepager_actions as actions  # noqa: E402

PORTS = iter(range(39411, 39440))
CAP = server_mod.MAX_UPLOAD_BYTES


@contextlib.contextmanager
def live(state: LodestarState | None = None):
    port = next(PORTS)
    assert not (8797 <= port <= 8813) and port != 47931
    server = serve(port, state)
    thread = threading.Thread(target=lambda: server.serve_forever(poll_interval=0.05), daemon=True)
    thread.start()
    try:
        yield server, thread
    finally:
        server.shutdown()
        thread.join(timeout=10)
        server.server_close()


def declare(port: int, path: str, size: int, accept: str = "") -> bytes:
    head = (
        f"POST {path} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\n"
        "Content-Type: multipart/form-data; boundary=x\r\n"
        + (f"Accept: {accept}\r\n" if accept else "")
        + f"Content-Length: {size}\r\n\r\n"
    )
    return raw_exchange(port, head.encode(), timeout=3) or b""


def drop(port: int, path: str, name: str, data: bytes, **fields: str) -> dict:
    body, ctype = multipart(fields, name, data)
    got = request(
        port,
        "POST",
        path,
        body=body,
        headers=[("Content-Type", ctype), ("Accept", "application/json")],
        timeout=120,
    )
    return {"status": got.status, **json.loads(got.body)}


# ── S3: /quit today — the bridge is not touched, and Quit waits behind the session lock ────
print("== S3 /quit in process")
calls: list[str] = []
real_stop = mpp_bridge.stop
with mock.patch.object(mpp_bridge, "stop", lambda: calls.append(threading.current_thread().name)):
    with live() as (server, thread):
        bye = form(server.server_port, "/quit", {})
        thread.join(timeout=10)
        print(
            f"FACT /quit -> {bye.status}; 'LODESTAR has stopped' in page: "
            f"{'LODESTAR has stopped' in bye.text}; says 'in memory and is gone': "
            f"{'was in memory and is gone' in bye.text}; serve_forever returned: "
            f"{not thread.is_alive()}; mpp_bridge.stop() calls made by the SERVER: {calls}; "
            f"_STOPPED set: {mpp_bridge._STOPPED.is_set()}"
        )
with live() as (server, thread):
    port = server.server_port
    st = server.state
    took: dict[str, float] = {}

    def timed(label: str, fn) -> None:  # type: ignore[no-untyped-def]
        t0 = time.time()
        fn()
        took[label] = round(time.time() - t0, 2)

    st.lock.acquire()  # what a long action under the lock is (today: a 20 MB workbook's parse)
    threads = [
        threading.Thread(target=timed, args=("GET /static/lodestar_view.js",
                         lambda: request(port, "GET", "/static/lodestar_view.js"))),
        threading.Thread(target=timed, args=("GET /onepager", lambda: request(port, "GET", "/onepager"))),
        threading.Thread(target=timed, args=("POST /quit", lambda: form(port, "/quit", {}))),
    ]
    for t in threads:
        t.start()
    time.sleep(2.0)
    st.lock.release()
    for t in threads:
        t.join(timeout=10)
    thread.join(timeout=10)
    print(f"FACT with the session lock held 2.0 s by another request: {took}")

# ── S8: today's sentences ─────────────────────────────────────────────────────────────────────
print("== S8 the upload routes' caps and sentences today")
print(f"FACT MAX_UPLOAD_BYTES {CAP:,}; UPLOAD_BODY_CAP {server_mod.UPLOAD_BODY_CAP:,}; "
      f"MAX_FORM_BYTES {server_mod.MAX_FORM_BYTES:,}; TIMEOUT_S {server_mod.TIMEOUT_S}; "
      f"BODY_DEADLINE_S {server_mod.BODY_DEADLINE_S}; MAX_PARTS {server_mod.MAX_PARTS}")
ROUTES = [
    "/onepager/upload",
    "/onepager-compare/upload",
    "/onepager/risks/upload",
    "/onepager-compare/risks/upload",
    "/onepager/restore/upload",
    "/onepager-compare/restore/upload",
]
MSPDI = (
    b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    b'<Project xmlns="http://schemas.microsoft.com/project"><Name>p</Name><Tasks/></Project>'
)
OLE2 = bytes.fromhex("d0cf11e0a1b11ae1") + b"\0" * 2048
with live() as (server, _thread):
    port = server.server_port
    for route in ROUTES:
        as_json = declare(port, route, server_mod.UPLOAD_BODY_CAP + 1, "application/json")
        head, _, body = as_json.partition(b"\r\n\r\n")
        page = declare(port, route, server_mod.UPLOAD_BODY_CAP + 1)
        alert = page.partition(b"role=alert>")[2].partition(b"</div>")[0].decode("utf-8")
        at_cap = declare(port, route, server_mod.UPLOAD_BODY_CAP)  # exactly the cap: it waits
        print(f"FACT 413 {route}: JSON {body.decode('utf-8')!r}; page says {alert!r}; "
              f"declared == cap answered at once: {bool(at_cap)}")
    for name, data in (
        ("notes.xlsx", b"this is not a workbook"),
        ("Plan.mpp", OLE2),
        ("Plan.xml", MSPDI),
        ("Plan16.xml", b"\xff\xfe" + MSPDI.decode().encode("utf-16-le")),
        ("export.pdf", b"%PDF-1.4\n%%EOF\n"),
        ("empty.xlsx", b""),
    ):
        got = drop(port, "/onepager/upload", name, data)
        print(f"FACT list slot, {name} ({data[:4]!r}…): status {got['status']} toast "
              f"{(got.get('toast') or {}).get('text')!r}")
    got = drop(port, "/onepager-compare/upload", "Plan.mpp", OLE2, slot="prior")
    print(f"FACT compare PRIOR slot, Plan.mpp: toast {(got.get('toast') or {}).get('text')!r}")
    got = drop(port, "/onepager/upload", "Big.xlsx", b"\0" * (CAP + 1))
    print(f"FACT list slot, 20 MB + 1 zero bytes: toast {(got.get('toast') or {}).get('text')!r}")
    got = drop(port, "/onepager/upload", "Big.mpp", OLE2 + b"\0" * (CAP + 1 - len(OLE2)))
    print(f"FACT list slot, 20 MB + 1 bytes that begin as a .mpp: toast "
          f"{(got.get('toast') or {}).get('text')!r}")

# ── S9: what a request's error puts on the console ────────────────────────────────────────────
print("== S9 an error inside a request")
SECRET = "TASK Secret Program Alpha"


class Boom(BaseException):
    pass


for label, exc in (
    ("an Exception (RuntimeError)", RuntimeError(SECRET)),
    ("a MemoryError", MemoryError(SECRET)),
    ("a BaseException that is not an Exception", Boom(SECRET)),
):
    err = io.StringIO()

    def raising(self, method, _exc=exc):  # type: ignore[no-untyped-def]
        raise _exc

    with mock.patch.object(server_mod._Handler, "_route", raising), contextlib.redirect_stderr(err):
        with live() as (server, _thread):
            try:
                got = request(server.server_port, "GET", "/onepager", timeout=5)
                answer = f"{got.status} {got.body[:60]!r}"
            except Exception as failed:  # noqa: BLE001
                answer = f"no reply ({type(failed).__name__})"
            time.sleep(0.3)
    text = err.getvalue()
    print(f"FACT {label}: reply {answer}; console bytes {len(text)}; the message reached the "
          f"console: {SECRET in text}; first line: {text.splitlines()[0][:90] if text else ''!r}")

# ── S10: the undo log holds whole documents by reference ──────────────────────────────────────
print("== S10 History: 65 alternating re-uploads of two workbooks on the Timeline slot")
A = twin_xlsx(ROWS, omit_blank=True)
B = twin_xlsx((*ROWS, ("Beta", "Extra", "8/1/2027", "8/2/2027", "")), omit_blank=True)
st = LodestarState()
docs: list[OnePagerDoc] = []
for n in range(65):
    out = lodestar_actions.perform(
        st, st.history, "upload", {"page": "timeline", "kind": "list"},
        max_bytes=CAP, upload=("A.xlsx" if n % 2 == 0 else "B.xlsx", A if n % 2 == 0 else B),
    )
    assert out.label, out
    docs.append(st.onepager)
held = {id(c) for step in st.history.past for c in step.content if isinstance(c, OnePagerDoc)}
held.add(id(st.onepager))
gc.collect()
alive = sum(isinstance(o, OnePagerDoc) for o in gc.get_objects())
print(f"FACT steps kept: {len(st.history.past)} (MAX_STEPS {lodestar_history.MAX_STEPS}); "
      f"DISTINCT document objects the log and the session hold: {len(held)}; OnePagerDoc "
      f"objects alive in the process: {alive}; distinct documents BY VALUE among the 65: "
      f"{len(set(docs))}; the same file loaded again gives the same object: {docs[0] is docs[2]}; "
      f"an equal one: {docs[0] == docs[2]}")
del docs

# ── S11: the layout cache keeps the key it first stored ───────────────────────────────────────
print("== S11 cached_layout on a hit")
st = LodestarState()
today = dt.date(2027, 3, 1)
load = lambda: lodestar_actions.perform(  # noqa: E731
    st, st.history, "upload", {"page": "timeline", "kind": "list"}, max_bytes=CAP,
    upload=("A.xlsx", A),
)
load()
first = st.onepager
lay1 = page_timeline.onepager_layout(st, today)
load()
second = st.onepager
lay2 = page_timeline.onepager_layout(st, today)
key_doc = st.onepager_cache["onepager"][0][0]
print(f"FACT second document is a new object: {second is not first}, equal: {second == first}; "
      f"the second layout is the cached one: {lay2 is lay1}; the cache's key still holds the "
      f"FIRST document: {key_doc is first}; holds the session's document: {key_doc is second}")
# a change made while ANOTHER page is the one laid out leaves this page's entry as it was
lodestar_actions.perform(st, st.history, "clear", {"page": "timeline"}, max_bytes=CAP)
server_mod.studio_state(st, st.history, "compare", today, today)
entry = st.onepager_cache.get("onepager")
print(f"FACT after 'clear' on the Timeline and a view of COMPARE only: session's list is None: "
      f"{st.onepager is None}; the Timeline cache entry still holds a document: "
      f"{entry is not None and isinstance(entry[0][0], OnePagerDoc)}")

# ── S12: perform()'s success test is identity ────────────────────────────────────────────────
print("== S12 a re-upload that hands back the SAME document object")
st = LodestarState()
load()
kept = st.onepager


def interned(session, name, data, **kw):  # type: ignore[no-untyped-def]
    session.onepager = kept  # what interning the DOCUMENT (not only its schedule) would do
    session.onepager_msg, session.onepager_is_error = "Loaded A.xlsx · 4 item(s).", False


with mock.patch.object(actions, "load_list", interned):
    out = load()
print(f"FACT perform() answers label {out.label!r}, status {out.status!r}, toast {out.toast!r}; "
      f"steps logged: {len(st.history.past)}")
print("done")
```
