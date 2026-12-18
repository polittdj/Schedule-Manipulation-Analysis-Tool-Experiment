# Probe scripts from `plan/p/probes/` (session 5, scratch-only until now)

Kept verbatim so a later session can re-run them; paths inside them name this session's scratchpad (`/tmp/claude-0/s/681654402863/scratchpad/...`) and must be re-rooted. Testimony, not evidence: re-run before trusting.

## `q1_carriers.py` (5144 bytes, sha256 88875d1590797141)

```text
"""Planner probe Q1 (QC-3): does G25's ONE-KEY mutant ("derived": "" written into an Excel
list's record) turn ALL FOUR carriers' pins red?  Run on the pristine tree (in-memory patches only).
Carriers: (1) the record JSON bytes, (2) the payload_tables cells through _with_record's door,
(3) _record's settings dict, (4) the Title-shape description text (_settings_descr)."""
import datetime as dt, hashlib, json, sys
from schedule_forensics.reports import pptx
from schedule_forensics.reports import session_payload as sp
from schedule_forensics.reports.tableset import Table, TableSet
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.web import onepager_actions as act
from schedule_forensics.lodestar import server

CAP = 20 * 1024 * 1024
HEAD = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
ROWS = (
    ("Design", "101", "Draft the plan", "2027-01-04", "2027-02-12", "Complete"),
    ("Design", "102", "Review", "2027-02-15", "2027-03-01", ""),
    ("Build", "103", "Assemble", "2027-03-02", "2027-05-28", ""),
    ("Build", "104", "Gate", "2027-06-01", "2027-06-01", ""),
)
PRIOR = (
    ("Design", "101", "Draft the plan", "2027-01-04", "2027-02-01", ""),
    ("Design", "102", "Review", "2027-02-15", "2027-03-01", ""),
    ("Build", "103", "Assemble", "2027-03-02", "2027-05-14", ""),
    ("Build", "105", "Old gate", "2027-06-01", "2027-06-01", ""),
)

def book(rows):
    return render_xlsx(TableSet("list", (Table("Sheet1", HEAD, tuple(rows)),)))

def sha(obj):
    blob = obj if isinstance(obj, bytes) else json.dumps(obj, ensure_ascii=False, sort_keys=True, default=str).encode()
    return hashlib.sha256(blob).hexdigest()[:12]

def sessions():
    st = server.LodestarState()
    act.load_list(st, "plan.xlsx", book(ROWS), max_bytes=CAP)
    keys = [k for k, _l, _r in act.linkable_items(st)]
    act.edit_links(st, "onepager", "add", keys[0], keys[1], "FS")
    st.onepager_title = "Plan"
    st.onepager_window = (dt.date(2027, 1, 1), dt.date(2027, 12, 31))
    st.onepager_today = dt.date(2027, 3, 15)
    sc = server.LodestarState()
    act.load_compare(sc, "prior", "prior.xlsx", book(PRIOR), max_bytes=CAP)
    act.load_compare(sc, "current", "current.xlsx", book(ROWS), max_bytes=CAP)
    ck = [k for k, _l, _r in act.linkable_rows(sc)]
    act.edit_links(sc, "compare", "add", ck[0], ck[1], "FS")
    sc.onepager_compare_title = "Plan, compared"
    return st, sc

def carriers():
    st, sc = sessions()
    out = {}
    for name, s, page in (("timeline", st, "timeline"), ("compare", sc, "compare")):
        raw, settings = act._record(s, page, "LODESTAR X")
        out[f"{name}/1 record JSON"] = sha(raw)
        ts = act._with_record(s, page, TableSet("LODESTAR X — t", ()), None, "LODESTAR X")
        out[f"{name}/2 payload_tables via _with_record"] = sha([[t.title, t.headers, t.rows] for t in ts.tables])
        out[f"{name}/3 _record settings"] = sha(settings)
        out[f"{name}/4 Title-shape description"] = sha(pptx._settings_descr(settings))
    return out

base = carriers()
print("PRISTINE:")
for k, v in base.items():
    print("  ", k, v)

def run_mutant(label, patch, unpatch):
    patch()
    try:
        got = carriers()
    finally:
        unpatch()
    red = [k for k in base if got[k] != base[k]]
    green = [k for k in base if got[k] == base[k]]
    print(f"MUTANT {label}:")
    print("   RED  :", red)
    print("   GREEN:", green)

# M-A: the contract's one-key mutant — "derived": "" written into an Excel list's record
_orig_list_record = sp._list_record
def pa():
    def mutant(doc):
        d = _orig_list_record(doc); d["derived"] = ""; return d
    sp._list_record = mutant
def ua():
    sp._list_record = _orig_list_record
run_mutant('A  _list_record adds "derived": ""', pa, ua)

# M-B: one settings row written into the Excel carrier
_orig_tables = sp.payload_tables
def pb():
    def mutant(payload):
        tables = _orig_tables(payload)
        t0 = tables[0]
        extra = tuple((f"{slot} derived", "") for slot in payload[sp.ROOT]["lists"])
        tables[0] = Table(t0.title, t0.headers, (*t0.rows, *extra))
        return tables
    sp.payload_tables = mutant
    act.payload_tables = mutant
_orig_act_tables = act.payload_tables
def ub():
    sp.payload_tables = _orig_tables
    act.payload_tables = _orig_act_tables
run_mutant('B  payload_tables adds a "<slot> derived" settings row', pb, ub)

# M-C: one key written into _record's settings
_orig_record = act._record
def pc():
    def mutant(st, page, generator):
        raw, settings = _orig_record(st, page, generator)
        settings["derived"] = {}
        return raw, settings
    act._record = mutant
def uc():
    act._record = _orig_record
run_mutant('C  _record settings gain "derived": {}', pc, uc)

# M-D: the Title text alone changes form (sort_keys dropped)
_orig_descr = pptx._settings_descr
def pd():
    pptx._settings_descr = lambda settings: pptx.SETTINGS_DESCR + json.dumps(settings)
def ud():
    pptx._settings_descr = _orig_descr
run_mutant("D  _settings_descr without sort_keys", pd, ud)
print("python", sys.version.split()[0])
```

## `q1_release.py` (3362 bytes, sha256 f1ffa3489348019f)

```text
import sys
sys.path.insert(0, sys.argv[1])
"""Planner probe Q1 (QC-3): does G25's ONE-KEY mutant ("derived": "" written into an Excel
list's record) turn ALL FOUR carriers' pins red?  Run on the pristine tree (in-memory patches only).
Carriers: (1) the record JSON bytes, (2) the payload_tables cells through _with_record's door,
(3) _record's settings dict, (4) the Title-shape description text (_settings_descr)."""
import datetime as dt, hashlib, json, sys
from schedule_forensics.reports import pptx
from schedule_forensics.reports import session_payload as sp
from schedule_forensics.reports.tableset import Table, TableSet
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.web import onepager_actions as act
from schedule_forensics.lodestar import server

CAP = 20 * 1024 * 1024
HEAD = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
ROWS = (
    ("Design", "101", "Draft the plan", "2027-01-04", "2027-02-12", "Complete"),
    ("Design", "102", "Review", "2027-02-15", "2027-03-01", ""),
    ("Build", "103", "Assemble", "2027-03-02", "2027-05-28", ""),
    ("Build", "104", "Gate", "2027-06-01", "2027-06-01", ""),
)
PRIOR = (
    ("Design", "101", "Draft the plan", "2027-01-04", "2027-02-01", ""),
    ("Design", "102", "Review", "2027-02-15", "2027-03-01", ""),
    ("Build", "103", "Assemble", "2027-03-02", "2027-05-14", ""),
    ("Build", "105", "Old gate", "2027-06-01", "2027-06-01", ""),
)

def book(rows):
    return render_xlsx(TableSet("list", (Table("Sheet1", HEAD, tuple(rows)),)))

def sha(obj):
    blob = obj if isinstance(obj, bytes) else json.dumps(obj, ensure_ascii=False, sort_keys=True, default=str).encode()
    return hashlib.sha256(blob).hexdigest()[:12]

def sessions():
    st = server.LodestarState()
    act.load_list(st, "plan.xlsx", book(ROWS), max_bytes=CAP)
    keys = [k for k, _l, _r in act.linkable_items(st)]
    act.edit_links(st, "onepager", "add", keys[0], keys[1], "FS")
    st.onepager_title = "Plan"
    st.onepager_window = (dt.date(2027, 1, 1), dt.date(2027, 12, 31))
    st.onepager_today = dt.date(2027, 3, 15)
    sc = server.LodestarState()
    act.load_compare(sc, "prior", "prior.xlsx", book(PRIOR), max_bytes=CAP)
    act.load_compare(sc, "current", "current.xlsx", book(ROWS), max_bytes=CAP)
    ck = [k for k, _l, _r in act.linkable_rows(sc)]
    act.edit_links(sc, "compare", "add", ck[0], ck[1], "FS")
    sc.onepager_compare_title = "Plan, compared"
    return st, sc

def carriers():
    st, sc = sessions()
    out = {}
    for name, s, page in (("timeline", st, "timeline"), ("compare", sc, "compare")):
        raw, settings = act._record(s, page, "LODESTAR X")
        out[f"{name}/1 record JSON"] = sha(raw)
        ts = act._with_record(s, page, TableSet("LODESTAR X — t", ()), None, "LODESTAR X")
        out[f"{name}/2 payload_tables via _with_record"] = sha([[t.title, t.headers, t.rows] for t in ts.tables])
        out[f"{name}/3 _record settings"] = sha(settings)
        out[f"{name}/4 Title-shape description"] = sha(pptx._settings_descr(settings))
    return out

base = carriers()
print("CARRIERS from", sys.argv[1][-40:])
for k, v in base.items():
    print("  ", k, v)
import schedule_forensics.reports.session_payload as _sp
assert _sp.__file__.startswith(sys.argv[1]), _sp.__file__
print("python", sys.version.split()[0])
```

## `q2_assumption5.py` (12222 bytes, sha256 c6ff3f7c80c8b453)

```text
"""Planner probe Q2 (QC-3, contract assumption 5): a document that CARRIES its schedule — do
swap / undo / redo / snapshot / preview / both layouts / the six exports keep working, with NO new
session attribute?  Runs against a SANDBOX copy of src (argv[1]) in which OnePagerItem / OnePagerDoc
carry the D3 fields at their defaults; the documents are hand-built here (NOT the derivation
stage B will write).  Each claim prints PASS / FAIL; the controls show the failure the claim guards."""
import sys
sys.path.insert(0, sys.argv[1])
import dataclasses, datetime as dt, gc, gzip, hashlib, threading, time, tracemalloc
from decimal import Decimal
from pathlib import Path

import schedule_forensics
assert schedule_forensics.__file__.startswith(sys.argv[1]), schedule_forensics.__file__
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports import schedule_slack as ss
from schedule_forensics.web import lodestar_history as lh
from schedule_forensics.web import onepager_actions as act
from schedule_forensics.web import onepager_common as oc
from schedule_forensics.web.onepager_compare import onepager_compare_layout
from schedule_forensics.web.onepager import onepager_layout
from schedule_forensics.lodestar import server

ROOT = Path("/home/user/Schedule-Manipulation-Analysis-Tool-Experiment")
A = ROOT / "tests/fixtures/golden/ssi_uid152/Large_Test_File.mspdi.xml.gz"
B = ROOT / "tests/fixtures/golden/ssi_uid152_leveled/Large_Test_File_Leveled.mspdi.xml.gz"
HEAD = tuple(op.UID_HEADER_TEXT.split(" · "))
TARGET = 152
results = []


def say(tag, ok, detail=""):
    results.append((tag, ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {tag}{' — ' + detail if detail else ''}")


def mapping_for(schedule):
    texts = sr.text_fields(schedule)
    lane = texts[0].key if texts else "std:WBS"
    return sr.FieldMapping(lane=lane, include="std:Active")


@dataclasses.dataclass(frozen=True)
class Slack:  # the probe's stand-in for G23's SlackInfo
    target: int | None = None
    show_slack: bool = False
    show_change: bool = False
    per_day: int = 0
    refusal: str = ""


def derive(schedule, digest, source, state=Slack(), limit=40):
    sel = sr.select(schedule, mapping_for(schedule))
    table = None
    refusal = ""
    if state.target is not None:
        try:
            table = ss.driving_slack(schedule, state.target)
        except ss.SlackUnavailable as exc:
            refusal = exc.kind
    rows = [(1, HEAD)]
    items = []
    for n, (task, lane) in enumerate(list(zip(sel.tasks, sel.lanes))[:limit], start=2):
        name = sr.value(task, "std:Name")
        if not name or task.finish < task.start:
            continue
        s, f = task.start.date(), task.finish.date()
        rows.append((n, (lane, str(task.uid), name, s.isoformat(), f.isoformat(), "")))
        items.append(
            op.OnePagerItem(
                lane, name, s, f, n, None, "", str(task.uid),
                percent=task.percent, shape="milestone" if task.milestone else "task",
                slack_days=table.days(task.uid) if table else None,
            )
        )
    slack = dataclasses.replace(state, per_day=table.per_day if table else 0, refusal=refusal)
    return op.OnePagerDoc(
        source, "Schedule", tuple(op.keyed(items)), (), (), rows=tuple(rows), uid_column="B",
        derived="schedule", mapping=mapping_for(schedule), slack=slack, schedule=schedule,
        schedule_digest=digest,
    )


raw_a, raw_b = gzip.decompress(A.read_bytes()), gzip.decompress(B.read_bytes())
t0 = time.perf_counter()
tracemalloc.start()
sched_a = sr.read_mspdi(raw_a, "a.xml")
size_a, peak_a = tracemalloc.get_traced_memory()
tracemalloc.stop()
print(f"read_mspdi: {len(raw_a):,} bytes -> {len(sched_a.tasks)} tasks, {len(sched_a.links)} links in "
      f"{time.perf_counter() - t0:.2f} s; the Schedule RETAINS {size_a / 1e6:.1f} MB (tracemalloc; peak {peak_a / 1e6:.1f} MB)")
sched_b = sr.read_mspdi(raw_b, "b.xml")
dig_a, dig_b = hashlib.sha256(raw_a).hexdigest(), hashlib.sha256(raw_b).hexdigest()
state = Slack(TARGET, True, True)
prior, current = derive(sched_a, dig_a, "prior.mpp", state), derive(sched_b, dig_b, "current.mpp", state)
print(f"documents: prior {len(prior.items)} items, current {len(current.items)} items; "
      f"slack values on prior {sum(i.slack_days is not None for i in prior.items)}, refusal {prior.slack.refusal!r}")

st = server.LodestarState()
st.onepager_prior, st.onepager_current = prior, current
today = dt.date(2027, 3, 1)

print("\n== claims under the ruled design (state copied into both documents; schedule compare=False) ==")
# C1 swap
before = lh.capture(st)
act.swap_compare(st)
say("C1 swap exchanges the documents and each keeps its schedule and the pair's state",
    st.onepager_prior is current and st.onepager_current is prior and st.onepager_prior.schedule is sched_b
    and (st.onepager_prior.slack.target, st.onepager_current.slack.target) == (TARGET, TARGET))
st.history.record("Prior and current swapped", before, st)
# C2 undo / redo
st.history.undo(st)
say("C2 undo puts back the very documents, schedules attached",
    st.onepager_prior is prior and st.onepager_current is current and st.onepager_prior.schedule is sched_a)
st.history.redo(st)
say("C2 redo re-applies the swap by reference", st.onepager_prior is current)
st.history.undo(st)
# C3 snapshot (LODESTAR's state)
snap = oc.snapshot(st)
say("C3 snapshot() copies the protocol's attributes; the documents ride along by reference",
    snap.onepager_prior is prior and snap.onepager_current is current)
# C4 preview copy
copy = dataclasses.replace(st, onepager_cache={}, history=lh.History(), lock=threading.RLock())
say("C4 a preview's copy shares the documents", copy.onepager_current is current)
# C5 layouts + exports with today's code
t0 = time.perf_counter()
lay = onepager_compare_layout(st, today, today)
say("C5 the Compare layout lays the pair out from the documents alone", lay is not None,
    f"{time.perf_counter() - t0:.2f} s")
calls = []
real = oc.cached_layout
def counting(stt, page, key, compute):
    def c():
        calls.append(page)
        return compute()
    return real(stt, page, key, c)
import schedule_forensics.web.onepager_compare as wc
wc.cached_layout = counting
onepager_compare_layout(st, today, today)
say("C6 a second request is a cache HIT (the key holds the two documents)", calls == [], f"computes={calls}")
# an equal-but-distinct re-derivation of the same bytes: equality must not walk the schedule
again = derive(sched_a, dig_a, "prior.mpp", state)
t0 = time.perf_counter(); eq = again == prior; t_eq = time.perf_counter() - t0
t0 = time.perf_counter(); h = hash(again) == hash(prior); t_h = time.perf_counter() - t0
say("C7 an equal re-derivation compares equal WITHOUT walking the schedule", eq and h,
    f"== {t_eq * 1e3:.2f} ms, hash {t_h * 1e3:.2f} ms")
st.onepager_prior = again
calls.clear(); onepager_compare_layout(st, today, today)
say("C8 ... and is a cache hit", calls == [], f"computes={calls}")
held = st.onepager_cache["compare"][0][0]
say("C9 (G36's reason) after that hit the cache key still holds the FIRST document object",
    held is prior and held is not again, "today's cached_layout keeps the first key: its schedule stays alive")
# a different file with equal derived content must be a different document: the digest
twin = dataclasses.replace(again, schedule_digest=dig_b)
say("C10 another file's document with equal rows differs by its digest alone", twin != again)
st.onepager_prior = twin
calls.clear(); onepager_compare_layout(st, today, today)
say("C11 ... so the cache MISSES", calls == ["compare"], f"computes={calls}")
st.onepager_prior = prior
# exports with today's code
for name, fn in (("pptx", act.compare_pptx), ("pdf", act.compare_pdf)):
    got = fn(st, today, "CUI", "LODESTAR X", today)
    say(f"C12 today's {name} export of a schedule pair is written", not isinstance(got, str),
        f"{len(got.content):,} bytes" if not isinstance(got, str) else got)
ts = act.compare_workbook(st, today, today, "LODESTAR X")
say("C12 today's xlsx export of a schedule pair is written", not isinstance(ts, str))
import json
raw, _settings = act._record(st, "compare", "LODESTAR X")
rec = json.loads(raw)["lodestar"]
print(f"     today's record of that pair: format {rec['format']}, list keys {sorted(rec['lists']['prior'])}")
back = server.LodestarState()
deck = act.compare_pptx(st, today, "CUI", "LODESTAR X", today)
res = act.restore_export(back, "compare", "x.pptx", deck.content, max_bytes=20 * 1024 * 1024)
lost = back.onepager_prior is not None and back.onepager_prior != dataclasses.replace(prior, schedule_digest="")
say("C13 (RED today, D4's job) today's record does NOT bring a schedule document back equal", not lost,
    "restored derived=%r percent=%r shape=%r" % (
        getattr(back.onepager_prior, "derived", None),
        back.onepager_prior.items[0].percent if back.onepager_prior and back.onepager_prior.items else None,
        back.onepager_prior.items[0].shape if back.onepager_prior and back.onepager_prior.items else None))

print("\n== controls: the naive designs FAIL where the ruled one passed ==")
# N1 a session attribute in the shared snapshot protocol (v1's design)
Snap2 = dataclasses.make_dataclass("Snap2", [("onepager_slack", object, None)], bases=(oc.OnePagerSnapshot,))
from schedule_forensics.web.state import SessionState
polaris = SessionState()
try:
    Snap2(**{f.name: getattr(polaris, f.name) for f in dataclasses.fields(Snap2)})
    say("N1 control: state held on the session breaks POLARIS²'s snapshot", False, "no error raised")
except AttributeError as exc:
    say("N1 control: state held on the session breaks POLARIS²'s snapshot (AttributeError seen)", True, str(exc)[:70])
# N2 a compared schedule field
t0 = time.perf_counter(); same = sr.read_mspdi(raw_a, "a.xml") == sched_a; t_s = time.perf_counter() - t0 - 0
t1 = time.perf_counter(); other = sr.read_mspdi(raw_a, "a.xml"); t_read = time.perf_counter() - t1
t0 = time.perf_counter(); _ = other == sched_a; t_cmp = time.perf_counter() - t0
t0 = time.perf_counter(); _ = hash(other); t_hash = time.perf_counter() - t0
say("N2 control: a COMPARED schedule field would walk the whole schedule on every equality",
    t_cmp > 20 * max(t_eq, 1e-6), f"schedule == schedule {t_cmp * 1e3:.1f} ms, hash {t_hash * 1e3:.1f} ms, against {t_eq * 1e3:.2f} ms without it")
# N3 no interning: 60 alternating re-uploads, each a fresh read
hist = lh.History()
st2 = server.LodestarState()
small_a = ROOT / "tests/fixtures/test_projects/TP4_DataCenter_v4.xml"
small_b = ROOT / "tests/fixtures/test_projects/TP4_DataCenter_v5.xml"
ra, rb = small_a.read_bytes(), small_b.read_bytes()
for n in range(60):
    data = ra if n % 2 == 0 else rb
    b4 = lh.capture(st2)
    st2.onepager_current = derive(sr.read_mspdi(data, "x.xml"), hashlib.sha256(data).hexdigest(), "x.xml")
    hist.record("CURRENT list loaded", b4, st2, always=True)
alive = {id(d.schedule) for step in hist.past for d in step.content if isinstance(d, op.OnePagerDoc)}
alive.add(id(st2.onepager_current.schedule))
say("N3 control: without interning 60 alternating re-uploads keep 60 Schedule objects alive",
    len(alive) >= 59, f"{len(alive)} distinct Schedule objects held by the log and the session (two files)")
pool = {}
hist = lh.History(); st3 = server.LodestarState()
for n in range(60):
    data = ra if n % 2 == 0 else rb
    dig = hashlib.sha256(data).hexdigest()
    sched = pool.setdefault(dig, None) or pool.__setitem__(dig, sr.read_mspdi(data, "x.xml")) or pool[dig]
    b4 = lh.capture(st3)
    st3.onepager_current = derive(sched, dig, "x.xml")
    hist.record("CURRENT list loaded", b4, st3, always=True)
alive = {id(d.schedule) for step in hist.past for d in step.content if isinstance(d, op.OnePagerDoc)}
alive.add(id(st3.onepager_current.schedule))
say("N3 ... and with interning by digest, two", len(alive) == 2, f"{len(alive)} distinct")
print("\nSUMMARY:", sum(ok for _t, ok in results), "of", len(results), "as predicted;",
      "UNPREDICTED:", [t for t, ok in results if not ok])
print("python", sys.version.split()[0])
```

## `q3_exports.py` (2658 bytes, sha256 98f971776d386527)

```text
"""Planner probe Q3: are the SIX exports' bytes of an Excel-list session (Timeline + Compare, a link
each) equal between a released archive (argv[1], python3.10 -I) and the tree?  Prints sha256[:16]."""
import sys
sys.path.insert(0, sys.argv[1])
import datetime as dt, hashlib
from schedule_forensics.reports.tableset import Table, TableSet
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.web import onepager_actions as act
from schedule_forensics.lodestar import server
import schedule_forensics.reports.session_payload as _sp
assert _sp.__file__.startswith(sys.argv[1]), _sp.__file__
CAP = 20 * 1024 * 1024
HEAD = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
ROWS = (
    ("Design", "101", "Draft the plan", "2027-01-04", "2027-02-12", "Complete"),
    ("Design", "102", "Review", "2027-02-15", "2027-03-01", ""),
    ("Build", "103", "Assemble", "2027-03-02", "2027-05-28", ""),
    ("Build", "104", "Gate", "2027-06-01", "2027-06-01", ""),
)
PRIOR = (
    ("Design", "101", "Draft the plan", "2027-01-04", "2027-02-01", ""),
    ("Design", "102", "Review", "2027-02-15", "2027-03-01", ""),
    ("Build", "103", "Assemble", "2027-03-02", "2027-05-14", ""),
    ("Build", "105", "Old gate", "2027-06-01", "2027-06-01", ""),
)
def book(rows):
    return render_xlsx(TableSet("list", (Table("Sheet1", HEAD, tuple(rows)),)))
def sha(b):
    return hashlib.sha256(b).hexdigest()[:16]
st = server.LodestarState()
act.load_list(st, "plan.xlsx", book(ROWS), max_bytes=CAP)
keys = [k for k, _l, _r in act.linkable_items(st)]
act.edit_links(st, "onepager", "add", keys[0], keys[1], "FS")
st.onepager_title = "Plan"; st.onepager_today = dt.date(2027, 3, 15)
act.load_compare(st, "prior", "prior.xlsx", book(PRIOR), max_bytes=CAP)
act.load_compare(st, "current", "current.xlsx", book(ROWS), max_bytes=CAP)
ck = [k for k, _l, _r in act.linkable_rows(st)]
act.edit_links(st, "compare", "add", ck[0], ck[1], "FS")
today = dt.date(2027, 3, 15)
NAME = "LODESTAR X"
out = {
    "timeline pptx": act.onepager_pptx(st, today, "CUI", NAME, today).content,
    "timeline pdf": act.onepager_pdf(st, today, "CUI", NAME, today).content,
    "timeline xlsx": render_xlsx(act.onepager_workbook(st, today, today, NAME)),
    "compare pptx": act.compare_pptx(st, today, "CUI", NAME, today).content,
    "compare pdf": act.compare_pdf(st, today, "CUI", NAME, today).content,
    "compare xlsx": render_xlsx(act.compare_workbook(st, today, today, NAME)),
    "list workbook itself": book(ROWS),
}
for k, v in out.items():
    print(f"  {k}: {sha(v)} {len(v):,}")
print("  python", sys.version.split()[0], "|", sys.argv[1][-32:])
```

## `q4_empty_doc.py` (3047 bytes, sha256 6883ec200ea15f53)

```text
"""Planner probe Q4: what today's tree does with a document of ZERO items (the state every schedule
upload starts in: guess_mapping selects nothing on 43 of 43 tracked MSPDIs). READ-ONLY, in memory."""
import dataclasses, datetime as dt
from schedule_forensics.reports.tableset import Table, TableSet
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.web import onepager_actions as act
from schedule_forensics.lodestar import server

CAP = 20 * 1024 * 1024
HEAD = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
ONE = (("Design", "101", "Draft the plan", "2027-01-04", "2027-02-12", ""),)
TODAY = dt.date(2027, 3, 15)

def book(rows):
    return render_xlsx(TableSet("list", (Table("Sheet1", HEAD, tuple(rows)),)))

def tryit(label, fn):
    try:
        out = fn()
        text = out if isinstance(out, str) else repr(out)
        print(f"[ok]    {label}: {text[:200]}")
        return out
    except BaseException as exc:  # noqa: BLE001
        print(f"[RAISE] {label}: {type(exc).__name__}: {str(exc)[:200]}")
        return None

st = server.LodestarState()
tryit("load_list(header-only workbook)", lambda: act.load_list(st, "empty.xlsx", book(()), max_bytes=CAP))
print("   slot:", None if st.onepager is None else len(st.onepager.items), "| msg:", st.onepager_msg, "| error:", st.onepager_is_error)

st = server.LodestarState()
act.load_list(st, "one.xlsx", book(ONE), max_bytes=CAP)
base = st.onepager
print("one-row doc: items", len(base.items), "rows", len(base.rows), "uid_column", repr(base.uid_column))
empty = dataclasses.replace(base, items=(), rows=base.rows[:1])
st.onepager = empty; st.onepager_cache = {}
tryit("timeline pptx of a ZERO-item doc", lambda: len(act.onepager_pptx(st, TODAY, "CUI", "LODESTAR X", TODAY).content))
tryit("timeline pdf  of a ZERO-item doc", lambda: len(act.onepager_pdf(st, TODAY, "CUI", "LODESTAR X", TODAY).content))
tryit("timeline xlsx of a ZERO-item doc", lambda: len(render_xlsx(act.onepager_workbook(st, TODAY, TODAY, "LODESTAR X"))))
st.onepager_prior = empty; st.onepager_current = base
tryit("compare pptx, PRIOR zero items", lambda: len(act.compare_pptx(st, TODAY, "CUI", "LODESTAR X", TODAY).content))
st.onepager_prior = empty; st.onepager_current = empty
tryit("compare pptx, BOTH zero items", lambda: len(act.compare_pptx(st, TODAY, "CUI", "LODESTAR X", TODAY).content))
tryit("compare xlsx, BOTH zero items", lambda: len(render_xlsx(act.compare_workbook(st, TODAY, TODAY, "LODESTAR X"))))
# the page
from schedule_forensics.web import lodestar_studio as studio
names = [n for n in dir(studio) if n in ("studio_page", "page", "render", "studio", "body", "studio_body")]
print("studio entry points:", names)
st.onepager = empty; st.onepager_prior = None; st.onepager_current = None; st.onepager_cache = {}
print("timeline pptx of a ZERO-item doc answers:", repr(act.onepager_pptx(st, TODAY, "CUI", "LODESTAR X", TODAY)))
print("timeline pdf  of a ZERO-item doc answers:", repr(act.onepager_pdf(st, TODAY, "CUI", "LODESTAR X", TODAY)))
```

## `test_where.py` (228 bytes, sha256 ec9cc3ad7e84d16a)

```text
def test_where():
    import schedule_forensics, dataclasses
    from schedule_forensics.reports import onepager as op
    print("\nWHERE", schedule_forensics.__file__, [f.name for f in dataclasses.fields(op.OnePagerDoc)][-2:])
```
