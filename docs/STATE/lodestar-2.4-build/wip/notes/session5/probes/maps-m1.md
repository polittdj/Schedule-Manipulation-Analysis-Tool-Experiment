# Probe scripts from `maps/m1/` (session 5, scratch-only until now)

Kept verbatim so a later session can re-run them; paths inside them name this session's scratchpad (`/tmp/claude-0/s/681654402863/scratchpad/...`) and must be re-rooted. Testimony, not evidence: re-run before trusting.

## `p1_g29_list_from_record.py` (3815 bytes, sha256 9dfa1539f46e093f)

```text
"""Probe (M1): G29's refutation, through list_from_record — the real restore door.
Rows written as G29 v1 ruled (the template's six columns, row 1 = UID_HEADER_TEXT's headings,
D/E as ISO) and re-read by the sheet parser.  READ-ONLY: nothing is written to the tree."""
import sys
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import session_payload as sp

HEAD = op.UID_HEADER_TEXT.split(" · ")
assert len(HEAD) == 6, HEAD


def rec(rows, layout=None):
    body = [[1, HEAD]] + [[i, list(r)] for i, r in enumerate(rows, start=2)]
    return {"source": "plan.mpp", "sheet": "Schedule", "layout": layout, "rows": body}


def show(tag, rows):
    doc = sp.list_from_record(rec(rows))
    print(f"--- {tag}: wrote {len(rows)} rows -> {len(doc.items)} items; layout={doc.layout!r} uid_column={doc.uid_column!r} status_column={doc.status_column!r}")
    for it in doc.items:
        print("    item", (it.lane, it.name, it.start.isoformat(), it.finish.isoformat(), it.row, it.complete, it.uid, it.milestone))
    for p in doc.problems:
        print("    PROBLEM:", p[:230])
    for n in doc.notes:
        print("    note:", n[:230])
    if doc.layout_note:
        print("    layout_note:", doc.layout_note[:230])
    return doc


# D — the control: an ordinary list
show("D control", [
    ("Design", "101", "Draft the plan", "2027-01-04", "2027-02-12", ""),
    ("Design", "102", "Review", "2027-02-15", "2027-03-01", ""),
    ("Build", "103", "Assemble", "2027-03-02", "2027-05-28", ""),
    ("Build", "104", "Gate", "2027-06-01", "2027-06-01", ""),
])
# A — three date-like names of four
show("A date-like names (3 of 4)", [
    ("Phase", "201", "January 2027", "2027-01-04", "2027-02-12", ""),
    ("Phase", "202", "March 2027", "2027-02-15", "2027-03-01", ""),
    ("Phase", "203", "June 2027", "2027-03-02", "2027-05-28", ""),
    ("Phase", "204", "Kickoff", "2027-06-01", "2027-06-10", ""),
])
# E — five-digit codes as names on most rows
show("E five-digit codes (3 of 4)", [
    ("Phase", "301", "45000", "2027-01-04", "2027-02-12", ""),
    ("Phase", "302", "45100", "2027-02-15", "2027-03-01", ""),
    ("Phase", "303", "45200", "2027-03-02", "2027-05-28", ""),
    ("Phase", "304", "Kickoff", "2027-06-01", "2027-06-10", ""),
])
# F — placeholder names
show("F placeholder names", [
    ("Phase", "401", "TBD", "2027-01-04", "2027-02-12", ""),
    ("Phase", "402", "N/A", "2027-02-15", "2027-03-01", ""),
    ("Phase", "403", "Assemble", "2027-03-02", "2027-05-28", ""),
])
# B — finish before start
show("B finish before start", [
    ("Phase", "501", "Backwards", "2027-03-01", "2027-02-01", ""),
    ("Phase", "502", "Forwards", "2027-03-02", "2027-05-28", ""),
])
# C — blank name
show("C blank name", [
    ("Phase", "601", "", "2027-01-04", "2027-02-12", ""),
    ("Phase", "602", "Named", "2027-03-02", "2027-05-28", ""),
])
# H — a one-day task (not a milestone in the file)
show("H one-day task", [
    ("Phase", "701", "One day of work", "2027-01-04", "2027-01-04", ""),
    ("Phase", "702", "Named", "2027-03-02", "2027-05-28", ""),
])
# I — edge white space
d = show("I edge white space", [
    ("Phase", "801", "  padded name  ", "2027-01-04", "2027-02-12", ""),
    (" Lane with edges ", "802", "Named", "2027-03-02", "2027-05-28", ""),
])
print("    names repr:", [repr(i.name) for i in d.items], "lanes repr:", [repr(i.lane) for i in d.items])
# G — a pre-2000 date: ISO against m/d/yy
show("G pre-2000 ISO", [
    ("Phase", "901", "Old task", "1998-06-15", "1999-02-01", ""),
    ("Phase", "902", "Named", "2027-03-02", "2027-05-28", ""),
])
show("G pre-2000 m/d/yy", [
    ("Phase", "901", "Old task", "6/15/98", "2/1/99", ""),
    ("Phase", "902", "Named", "3/2/27", "5/28/27", ""),
])
print("python", sys.version.split()[0])
```

## `p1b_placeholders.py` (2095 bytes, sha256 41674c52fb5a9c22)

```text
"""Probe (M1): G29's placeholder twin — what the sheet parser does when column C's names are placeholders."""
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import session_payload as sp

HEAD = op.UID_HEADER_TEXT.split(" · ")


def show(tag, rows):
    body = [[1, HEAD]] + [[i, list(r)] for i, r in enumerate(rows, start=2)]
    doc = sp.list_from_record({"source": "plan.mpp", "sheet": "Schedule", "layout": None, "rows": body})
    print(f"--- {tag}: wrote {len(rows)} -> {len(doc.items)} items; layout={doc.layout!r} uid_column={doc.uid_column!r}")
    for it in doc.items:
        print("    item", (it.lane, it.name, it.start.isoformat(), it.finish.isoformat(), it.row, it.complete, it.uid))
    for p in doc.problems:
        print("    PROBLEM:", p[:200])
    for n in doc.notes:
        print("    note:", n[:200])


show("every name a placeholder", [
    ("Phase", "401", "TBD", "2027-01-04", "2027-02-12", ""),
    ("Phase", "402", "N/A", "2027-02-15", "2027-03-01", ""),
    ("Phase", "403", "-", "2027-03-02", "2027-05-28", ""),
])
show("placeholders + ONE date-like name of four", [
    ("Phase", "401", "TBD", "2027-01-04", "2027-02-12", ""),
    ("Phase", "402", "N/A", "2027-02-15", "2027-03-01", ""),
    ("Phase", "403", "TBD", "2027-03-02", "2027-05-28", ""),
    ("Phase", "404", "January 2027", "2027-06-01", "2027-06-10", ""),
])
show("ONE date-like name of four ordinary (the 'kept as the name' branch)", [
    ("Phase", "401", "Alpha", "2027-01-04", "2027-02-12", ""),
    ("Phase", "402", "Beta", "2027-02-15", "2027-03-01", ""),
    ("Phase", "403", "Gamma", "2027-03-02", "2027-05-28", ""),
    ("Phase", "404", "January 2027", "2027-06-01", "2027-06-10", ""),
])
show("a lane that is blank / a placeholder", [
    ("", "401", "Alpha", "2027-01-04", "2027-02-12", ""),
    ("TBD", "402", "Beta", "2027-02-15", "2027-03-01", ""),
])
show("a uid that is not a whole number (uid '0', '-5')", [
    ("Phase", "0", "Project summary", "2027-01-04", "2027-02-12", ""),
    ("Phase", "-5", "Odd", "2027-02-15", "2027-03-01", ""),
])
```

## `p2_record_tables.py` (6810 bytes, sha256 4f844e4c9cbba9b2)

```text
"""Probe (M1): G24's sentence, the 8 MB cap, G26's thirteen-wide read, G34's writer and signs,
negative zero, snapshot()'s AttributeError, cached_layout on a hit. In-memory patches only."""
import dataclasses, io, json, sys, zipfile
from decimal import Decimal

from schedule_forensics.reports import session_payload as sp
from schedule_forensics.reports import schedule_slack as ss
from schedule_forensics.reports.tableset import Table, TableSet
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.reports.xlsx_read import read_xlsx_numbered
from schedule_forensics.web import onepager_actions as act
from schedule_forensics.web import onepager_common as common


def refusal(rec):
    try:
        sp.check_format(rec)
    except sp.PayloadError as exc:
        return str(exc)
    return "ACCEPTED"


print("== G24: today's sentence ==")
for got in (4, 3, 0, "2", None, True, 2.5, 2.0, 1.0):
    print(f"  format {got!r:6} -> {refusal({'format': got})}")
keep = sp.FORMATS
sp.FORMATS = (1, 2, 4)  # in-memory mutant: the tuple G24 rules, today's join
try:
    print("  with FORMATS=(1, 2, 4): format 3 ->", refusal({"format": 3}))
    print("  with FORMATS=(1, 2, 4): format 4.0 ->", refusal({"format": 4.0}), "| 4 ->", refusal({"format": 4}))
finally:
    sp.FORMATS = keep

print("== G24: the 8 MB cap is a READER's check ==")
big = {"lodestar": {"format": 2, "page": "timeline", "lists": {}, "pad": "x" * (sp.MAX_PAYLOAD_BYTES + 1)}}
data = sp.payload_bytes(big)
print("  payload_bytes wrote", len(data), "bytes (cap", sp.MAX_PAYLOAD_BYTES, ") without a refusal")
try:
    sp.parse_payload(data)
    print("  parse_payload ACCEPTED")
except sp.PayloadError as exc:
    print("  parse_payload ->", exc)

print("== G26: a sixteen-column sheet read at RESTORE_COLUMNS ==")
print("  RESTORE_COLUMNS =", act.RESTORE_COLUMNS, "| ONEPAGER_COLUMNS =", act.ONEPAGER_COLUMNS, "| LEGACY_COLUMNS =", act.LEGACY_COLUMNS)
head16 = tuple(f"h{i}" for i in range(1, 17))
rows16 = (tuple(f"r1c{i}" for i in range(1, 17)), tuple(f"r2c{i}" for i in range(1, 17)))
wb = render_xlsx(TableSet("probe", (Table("Schedule (restore)", head16, rows16),)))
got = read_xlsx_numbered(wb, max_columns=act.RESTORE_COLUMNS)
for name, rows in got.items():
    for n, cells in rows:
        print(f"  {name!r} row {n}: {len(cells)} cells, last = {cells[-1]!r}")
full = read_xlsx_numbered(wb)
print("  unbounded read widths:", {name: [len(c) for _, c in rows] for name, rows in full.items()})
head11 = tuple(f"h{i}" for i in range(1, 12))
wb11 = render_xlsx(TableSet("probe", (Table("Schedule (restore)", head11, (tuple(f"c{i}" for i in range(1, 12)),)),)))
print("  eleven columns at 13:", [len(c) for _, c in read_xlsx_numbered(wb11, max_columns=act.RESTORE_COLUMNS)["Schedule (restore)"]])
# trailing blanks: a row whose last cells are "" comes back narrower
wbb = render_xlsx(TableSet("probe", (Table("Schedule (restore)", head11, (("2", "101", "50", "task", "", "", "", "", "", "", ""),)),)))
print("  eleven columns, seven trailing '' cells ->", read_xlsx_numbered(wbb, max_columns=act.RESTORE_COLUMNS)["Schedule (restore)"])

print("== G34: what the shared writer writes ==")
t = Table("T", ("a", "b", "c", "d", "e", "f", "g"), ((12.0, Decimal("12.00"), -0.0, None, "", 12, float(Decimal("-0.00"))),))
x = render_xlsx(TableSet("probe", (t,)))
with zipfile.ZipFile(io.BytesIO(x)) as zf:
    names = zf.namelist()
    sheet = zf.read([n for n in names if n.startswith("xl/worksheets/")][0]).decode()
    styles = zf.read("xl/styles.xml").decode()
row2 = sheet[sheet.index('<row r="2">'):sheet.index("</sheetData>")]
print("  row 2 xml:", row2)
print("  styles: cellXfs", styles[styles.index("<cellXfs"):styles.index("</cellXfs>") + 10], "| numFmt in styles:", "numFmt" in styles)
print("  read back:", read_xlsx_numbered(x)["T"][1])

print("== G34: format_days / _signed today ==")
from schedule_forensics.web import lodestar_studio as studio
for v in ("12", "-3.5", "-0.004", "0.005", "-0.005", "0"):
    print(f"  format_days({v}) = {ss.format_days(Decimal(v))!r}")
for v in (3, -3, 0, None):
    print(f"  _signed({v!r}) = {studio._signed(v)!r}")
for v in (Decimal("1.50"), 1.5):
    try:
        print(f"  _signed({v!r}) = {studio._signed(v)!r}")
    except Exception as exc:  # noqa: BLE001
        print(f"  _signed({v!r}) raises {type(exc).__name__}: {exc}")

print("== negative zero ==")
tab = ss.SlackTable(target_uid=9, minutes=((1, -1), (2, -2), (3, -3), (5, 300), (9, 0)), per_day=480, notes=())
for uid in (1, 2, 3, 5, 9, 7):
    d = tab.days(uid)
    print(f"  days({uid}) = {d!r}", "" if d is None else f"| float {float(d)!r} | json {json.dumps(float(d))} | str {str(d)!r} | format_days {ss.format_days(d)!r} | == 0: {d == 0} | is_signed {d.is_signed()}")
print("  delta_days(days(1), days(9)) =", repr(ss.delta_days(tab.days(1), tab.days(9))), "| delta_days(days(9), days(1)) =", repr(ss.delta_days(tab.days(9), tab.days(1))))
print("  delta_days(None, 0.00) =", ss.delta_days(None, Decimal("0.00")), "| delta_days(1.25, 1.25) =", repr(ss.delta_days(Decimal("1.25"), Decimal("1.25"))))
print("  0.63-day case: 302 min / 480 =", repr(ss.SlackTable(1, ((1, 302),), 480, ()).days(1)), "| half-up at .005: 2.4 min/480 n/a; 1 of 200 ->", repr(ss.SlackTable(1, ((1, 1),), 200, ()).days(1)), "| 3 of 200 ->", repr(ss.SlackTable(1, ((1, 3),), 200, ()).days(1)), "| -1 of 200 ->", repr(ss.SlackTable(1, ((1, -1),), 200, ()).days(1)))

print("== G23: snapshot() with a protocol attribute a session lacks ==")
from schedule_forensics.web.state import SessionState
Wider = dataclasses.make_dataclass("Wider", [("onepager_slack", object)], bases=(common.OnePagerSnapshot,))
keep_cls = common.OnePagerSnapshot
common.OnePagerSnapshot = Wider
try:
    common.snapshot(SessionState())
    print("  snapshot() returned")
except AttributeError as exc:
    print("  snapshot(SessionState()) raises AttributeError:", exc)
finally:
    common.OnePagerSnapshot = keep_cls
print("  today:", type(common.snapshot(SessionState())).__name__, "fields", len(dataclasses.fields(common.OnePagerSnapshot)))

print("== G36: cached_layout on a hit ==")
class St:  # the smallest session the cache needs
    def __init__(self): self.onepager_cache = {}
st = St()
k1, k2 = tuple([1, "a"]), tuple([1, "a"])
assert k1 == k2 and k1 is not k2
common.cached_layout(st, "timeline", k1, lambda: "slide-1")
again = common.cached_layout(st, "timeline", k2, lambda: "slide-2")
print("  second call returned", again, "| stored key is the FIRST key object:", st.onepager_cache["timeline"][0] is k1, "| is the second:", st.onepager_cache["timeline"][0] is k2)

from schedule_forensics.web import lodestar_history as hist
print("== History ==", "MAX_STEPS", hist.MAX_STEPS, "| CONTENT", hist.CONTENT)
print("python", sys.version.split()[0])
```

## `p3_schedule.py` (10230 bytes, sha256 0244db5d0ca663f4)

```text
"""Probe (M1): the schedule reader at the edges G29 / G35 / G23 lean on, and G29's population.
READ-ONLY; documents are built in memory."""
import dataclasses, gzip, io, re, subprocess, sys
import xml.etree.ElementTree as ET
from decimal import Decimal
from pathlib import Path

from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports import schedule_slack as ss

ROOT = Path("/home/user/Schedule-Manipulation-Analysis-Tool-Experiment")
FIXTURES = ROOT / "tests" / "fixtures"
NS = 'xmlns="http://schemas.microsoft.com/project"'


def _times(*spans):
    return "<WorkingTimes>" + "".join(f"<WorkingTime><FromTime>{a}</FromTime><ToTime>{b}</ToTime></WorkingTime>" for a, b in spans) + "</WorkingTimes>"


print("FieldDef:", [f.name for f in dataclasses.fields(sr.FieldDef)])
print("SchedTask:", [f.name for f in dataclasses.fields(sr.SchedTask)])
print("Schedule:", [f.name for f in dataclasses.fields(sr.Schedule)])
print("FieldMapping:", [(f.name, f.default) for f in dataclasses.fields(sr.FieldMapping)])
print("Selection:", [f.name for f in dataclasses.fields(sr.Selection)])
print("SlackTable:", [f.name for f in dataclasses.fields(ss.SlackTable)], "| SlackUnavailable:", [f.name for f in dataclasses.fields(ss.SlackUnavailable)] if dataclasses.is_dataclass(ss.SlackUnavailable) else ss.SlackUnavailable.__mro__)


def root_tag(data):
    try:
        for _e, el in ET.iterparse(io.BytesIO(data), events=("start",)):
            return str(el.tag).rpartition("}")[2]
    except ET.ParseError:
        pass
    return ""


def load(path):
    data = path.read_bytes()
    return gzip.decompress(data) if path.name.endswith(".gz") else data


corpus = []
for path in sorted(FIXTURES.rglob("*")):
    if path.name.endswith((".xml", ".xml.gz")) and path.is_file():
        data = load(path)
        if root_tag(data) == "Project":
            corpus.append((path.relative_to(ROOT).as_posix(), data))
print("\n== G29's population: MSPDI fixtures under tests/fixtures:", len(corpus))

names = blank = edged = datelike = five = neutral = 0
guess_none = with_flag = with_text = 0
items_total = 0
per_file_min = None
zero_files = []
one_day_not_ms = ms_not_one_day = summary_ms = reversed_ = nameless_tasks = 0
tasks_total = 0
refused = []
for rel, data in corpus:
    try:
        sch = sr.read_mspdi(data, rel)
    except sr.ScheduleError as exc:
        refused.append((rel, str(exc)[:80]))
        continue
    tasks_total += len(sch.tasks)
    for t in sch.tasks:
        n = sr.value(t, "std:Name")
        names += 1
        blank += n == ""
        edged += n != n.strip()
        datelike += bool(n) and op.parse_span(n) is not None
        five += bool(re.fullmatch(r"\d{5}", n))
        neutral += n.casefold() in op._NEUTRAL
        if t.start is not None and t.finish is not None:
            same = t.start.date() == t.finish.date() if hasattr(t.start, "date") else t.start == t.finish
            one_day_not_ms += same and not t.milestone
            ms_not_one_day += t.milestone and not same
            reversed_ += t.finish < t.start
        summary_ms += t.milestone and t.summary
    g = sr.guess_mapping(sch)
    sel_g = sr.select(sch, g)
    guess_none += len(sel_g.tasks) == 0
    ff, tf = sr.flag_fields(sch), sr.text_fields(sch)
    with_flag += bool(ff)
    with_text += bool(tf)
    keys = {f.key for f in sch.fields}
    lane = tf[0].key if tf else ("std:WBS" if "std:WBS" in keys else "std:Name")
    sel = sr.select(sch, sr.FieldMapping(lane=lane, include="std:Active"))
    items_total += len(sel.tasks)
    if not sel.tasks:
        zero_files.append((rel, lane, sel.mapped if hasattr(sel, "mapped") else None))
    per_file_min = len(sel.tasks) if per_file_min is None else min(per_file_min, len(sel.tasks))
print("  refused by the reader:", refused)
print(f"  tasks {tasks_total}; names {names}: blank {blank}, edge-spaced {edged}, date-like {datelike}, five-digit {five}, placeholder {neutral}")
print(f"  guess_mapping selects nothing on {guess_none} of {len(corpus)}; files with a Flag field {with_flag}; with a Text field {with_text}")
print(f"  mapping (include std:Active; lane first Text, else std:WBS, else std:Name): {items_total} items; fewest in a file {per_file_min}; files with none {zero_files}")
print(f"  one-day tasks NOT marked Milestone {one_day_not_ms}; Milestones NOT one-day {ms_not_one_day}; Milestone AND Summary {summary_ms}; finish before start {reversed_}")

tracked = subprocess.run(["git", "-C", str(ROOT), "ls-files", "*.xml", "*.xml.gz"], capture_output=True, text=True, check=True).stdout.split("\n")
tracked = [t for t in tracked if t]
proj = read = none_sel = 0
for rel in tracked:
    p = ROOT / rel
    try:
        data = load(p)
    except Exception:  # noqa: BLE001
        continue
    if root_tag(data) != "Project":
        continue
    proj += 1
    try:
        sch = sr.read_mspdi(data, rel)
    except sr.ScheduleError:
        continue
    read += 1
    none_sel += len(sr.select(sch, sr.guess_mapping(sch)).tasks) == 0
print(f"  tracked .xml/.xml.gz files {len(tracked)}; with a <Project> root {proj}; the reader reads {read}; guess_mapping selects nothing on {none_sel}")


# ---- hand-built edges ---------------------------------------------------------------------
DAY = _times(("08:00:00", "12:00:00"), ("13:00:00", "17:00:00"))
WEEK = "".join(f"<WeekDay><DayType>{d}</DayType><DayWorking>{1 if 2 <= d <= 6 else 0}</DayWorking>{DAY if 2 <= d <= 6 else ''}</WeekDay>" for d in range(1, 8))
CAL = f"<Calendar><UID>1</UID><Name>Standard</Name><IsBaseCalendar>1</IsBaseCalendar><BaseCalendarUID>-1</BaseCalendarUID><WeekDays>{WEEK}</WeekDays></Calendar>"


def doc(tasks, defs="", head=""):
    return ('<?xml version="1.0" encoding="UTF-8"?>' f"<Project {NS}><StartDate>2026-03-02T08:00:00</StartDate><CalendarUID>1</CalendarUID>{head}"
            + (f"<ExtendedAttributes>{defs}</ExtendedAttributes>" if defs else "")
            + f"<Calendars>{CAL}</Calendars><Tasks>{tasks}</Tasks></Project>")


def task(uid, body):
    return f"<Task><UID>{uid}</UID>{body}</Task>"


def ext(fid, val):
    return f"<ExtendedAttribute><FieldID>{fid}</FieldID><Value>{val}</Value></ExtendedAttribute>"


S, F = "<Start>2026-03-02T08:00:00</Start>", "<Finish>2026-03-06T17:00:00</Finish>"
TEXT1, FLAG1 = 188743731, 188743752
defs = (f"<ExtendedAttribute><FieldID>{TEXT1}</FieldID><FieldName>Text1</FieldName><Alias>Swimlane</Alias></ExtendedAttribute>"
        f"<ExtendedAttribute><FieldID>{FLAG1}</FieldID><FieldName>Flag1</FieldName><Alias>One Pager</Alias></ExtendedAttribute>")
both = ext(TEXT1, "Lane A") + ext(FLAG1, "1")
tasks = (
    task(1, f"<Name>  padded name  </Name>{S}{F}{both}")
    + task(2, f"{S}{F}{both}")                                   # no <Name>
    + task(3, f"<Name></Name>{S}{F}{both}")                      # empty <Name>
    + task(4, f"<Name>   </Name>{S}{F}{both}")                   # white-space <Name>
    + task(5, f"<Name>Gate</Name><Start>2026-03-02T08:00:00</Start><Finish>2026-03-09T17:00:00</Finish><Milestone>1</Milestone>{both}")
    + task(6, f"<Name>Rollup gate</Name>{S}{F}<Milestone>1</Milestone><Summary>1</Summary>{both}")
    + task(7, "<Name>One day</Name><Start>2026-03-03T08:00:00</Start><Finish>2026-03-03T17:00:00</Finish>" + both)
    + task(8, "<Name>Backwards</Name><Start>2026-03-10T08:00:00</Start><Finish>2026-03-03T17:00:00</Finish>" + both)
    + task(9, f"<Name>Half done</Name>{S}{F}<PercentComplete>50</PercentComplete><Duration>PT15H0M0S</Duration>{both}")
    + task(10, f"<Name>Lane padded</Name>{S}{F}{ext(TEXT1, '  Lane B  ')}{ext(FLAG1, '1')}")
    + task(11, f"<Name>No lane</Name>{S}{F}{ext(FLAG1, '1')}")
    + task(12, f"<Name>No lane, no dates</Name>{ext(FLAG1, '1')}")
)
sch = sr.read_mspdi(doc(tasks, defs, head="<Title>THE FILE'S TITLE</Title><Subject>SUBJ</Subject><Author>AUTH</Author><Company>COMP</Company><Manager>MGR</Manager><MinutesPerDay>600</MinutesPerDay>").encode(), "synthetic.xml")
print("\n== hand-built edges ==")
print("  schedule.title:", repr(getattr(sch, "title", None)), "| minutes_per_day:", sch.minutes_per_day, "| declared:", sch.declared_minutes_per_day,
      "| other header attrs:", [f.name for f in dataclasses.fields(sr.Schedule) if f.name in {"subject", "author", "company", "manager"}])
for t in sch.tasks:
    print(f"  uid {t.uid}: name={t.name!r} value(std:Name)={sr.value(t, 'std:Name')!r} milestone={t.milestone} summary={t.summary} percent={t.percent!r} start={t.start} finish={t.finish}")
g = sr.guess_mapping(sch)
print("  guess_mapping:", g)
sel = sr.select(sch, g)
print("  select keeps:", [t.uid for t in sel.tasks], "| lanes:", [repr(x) for x in sel.lanes])
for s in sel.left_out:
    print("  left_out:", s)
t9 = next(t for t in sch.tasks if t.uid == 9)
print("  display(std:Duration) for PT15H (900 min), declared day 600:", repr(sr.display(sch, t9, "std:Duration")), "| percent:", repr(sr.display(sch, t9, "std:PercentComplete")), "| keys with 'Percent':", [f.key for f in sch.fields if "ercent" in f.key])
sch8 = sr.read_mspdi(doc(task(9, f"<Name>Half done</Name>{S}{F}<Duration>PT15H0M0S</Duration>")).encode(), "synthetic.xml")
print("  900 min on an 8-hour day (no MinutesPerDay): display =", repr(sr.display(sch8, sch8.tasks[0], "std:Duration")), "| minutes_per_day", sch8.minutes_per_day, "declared", sch8.declared_minutes_per_day)
print("  text_fields:", [(f.raw, f.alias, f.key) for f in sr.text_fields(sch)], "| flag_fields:", [(f.raw, f.alias, f.key) for f in sr.flag_fields(sch)])
print("  _TEXT_FIELD_RE:", sr._TEXT_FIELD_RE.pattern, "| _FLAG_FIELD_RE:", sr._FLAG_FIELD_RE.pattern,
      "| Text30/Text31:", bool(sr._TEXT_FIELD_RE.fullmatch("Text30")), bool(sr._TEXT_FIELD_RE.fullmatch("Text31")), "| Flag20/Flag21:", bool(sr._FLAG_FIELD_RE.fullmatch("Flag20")), bool(sr._FLAG_FIELD_RE.fullmatch("Flag21")))
# seven extras: is there a cap today?
m7 = sr.FieldMapping(lane=g.lane, include=g.include, extras=tuple(f.key for f in sch.fields[:7]))
print("  FieldMapping takes seven extras without a refusal:", len(m7.extras), "| select() reads extras:", "extras" in sr.select.__code__.co_names)
print("python", sys.version.split()[0])
```

## `p3b_names.py` (1553 bytes, sha256 e4d3f293df05469e)

```text
"""Probe (M1): reconcile G29's "10,763 task names" with the corpus as it stands."""
import gzip, io, re, xml.etree.ElementTree as ET
from pathlib import Path
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import schedule_read as sr

ROOT = Path("/home/user/Schedule-Manipulation-Analysis-Tool-Experiment")
FIX = ROOT / "tests" / "fixtures"
raw_tasks = raw_named = raw_blank = raw_edged = raw_date = read_tasks = 0
files = 0
for path in sorted(FIX.rglob("*")):
    if not (path.name.endswith((".xml", ".xml.gz")) and path.is_file()):
        continue
    data = path.read_bytes()
    data = gzip.decompress(data) if path.name.endswith(".gz") else data
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        continue
    if root.tag.rpartition("}")[2] != "Project":
        continue
    files += 1
    ns = root.tag[: root.tag.index("}") + 1] if root.tag.startswith("{") else ""
    for t in root.iter(f"{ns}Task"):
        raw_tasks += 1
        n = t.find(f"{ns}Name")
        text = n.text if n is not None and n.text is not None else None
        if text is None:
            raw_blank += 1
            continue
        raw_named += 1
        raw_edged += text != text.strip()
        raw_date += op.parse_span(text.strip()) is not None
    read_tasks += len(sr.read_mspdi(data, path.name).tasks)
print(f"files {files}; raw <Task> {raw_tasks}; with a <Name> text {raw_named}; without {raw_blank}; edge-spaced in the XML {raw_edged}; date-like {raw_date}; the reader's tasks {read_tasks}")
```

## `p3c_names.py` (2042 bytes, sha256 8c682a57c5ba0a66)

```text
"""Probe (M1): where could "10,763 task names" come from; what the 219 edge-spaced names and the 10 nameless raw tasks are."""
import gzip, subprocess, xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from schedule_forensics.reports import schedule_read as sr

ROOT = Path("/home/user/Schedule-Manipulation-Analysis-Tool-Experiment")
tracked = [t for t in subprocess.run(["git", "-C", str(ROOT), "ls-files", "*.xml", "*.xml.gz"], capture_output=True, text=True, check=True).stdout.split("\n") if t]
tot_reader = tot_raw = 0
under_fix = 0
outside = []
edge_kinds = Counter()
nameless = Counter()
for rel in tracked:
    p = ROOT / rel
    data = p.read_bytes()
    data = gzip.decompress(data) if rel.endswith(".gz") else data
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        continue
    if root.tag.rpartition("}")[2] != "Project":
        continue
    ns = root.tag[: root.tag.index("}") + 1] if root.tag.startswith("{") else ""
    n_raw = sum(1 for _ in root.iter(f"{ns}Task"))
    n_read = len(sr.read_mspdi(data, rel).tasks)
    tot_raw += n_raw
    tot_reader += n_read
    if rel.startswith("tests/fixtures/"):
        under_fix += 1
        for t in root.iter(f"{ns}Task"):
            n = t.find(f"{ns}Name")
            if n is None or n.text is None:
                nameless[(t.findtext(f"{ns}UID"), t.findtext(f"{ns}IsNull"))] += 1
            elif n.text != n.text.strip():
                lead = n.text[: len(n.text) - len(n.text.lstrip())]
                trail = n.text[len(n.text.rstrip()):]
                edge_kinds[(repr(lead), repr(trail))] += 1
    else:
        outside.append((rel, n_raw, n_read))
print("tracked MSPDIs:", under_fix, "under tests/fixtures +", len(outside), "elsewhere:", outside)
print("all tracked: raw <Task>", tot_raw, "| the reader's tasks", tot_reader)
print("edge white space in the 29 fixtures, by (lead, trail):", edge_kinds.most_common(6))
print("raw tasks with no <Name> text, by (UID, IsNull):", nameless.most_common(12))
```

## `p4_cross.py` (5180 bytes, sha256 7a35a8174ed3333c)

```text
"""Probe (M1): the same Unique-ID session through a RELEASED archive and through the tree —
the record JSON, the payload_tables cells, _record's settings, the Title-shape text; and what
each program says to a format-4 record.  argv[1] = a .pyz or a src folder, put FIRST on sys.path.
Run under python3.10 -I -B (no tree package there)."""
import sys
sys.path.insert(0, sys.argv[1])
import datetime as dt, hashlib, json

from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import pptx
from schedule_forensics.reports import session_payload as sp
from schedule_forensics.reports.tableset import Table, TableSet
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.web import onepager_actions as act
from schedule_forensics.lodestar import server

assert sp.__file__.startswith(sys.argv[1]), sp.__file__
CAP = 20 * 1024 * 1024
HEAD = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")


def book(rows):
    return render_xlsx(TableSet("list", (Table("Sheet1", HEAD, tuple(rows)),)))


def sha(obj):
    blob = obj if isinstance(obj, bytes) else json.dumps(obj, ensure_ascii=False, sort_keys=True, default=str).encode()
    return hashlib.sha256(blob).hexdigest()[:16]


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

out = {}
# -- Timeline
st = server.LodestarState()
act.load_list(st, "plan.xlsx", book(ROWS), max_bytes=CAP)
assert st.onepager is not None and st.onepager.uid_column, (st.onepager_msg,)
keys = [k for k, _label, _row in act.linkable_items(st)]
act.edit_links(st, "onepager", "add", keys[0], keys[1], "FS")
st.onepager_title = "Plan"
st.onepager_window = (dt.date(2027, 1, 1), dt.date(2027, 12, 31))
st.onepager_today = dt.date(2027, 3, 15)
raw, settings = act._record(st, "timeline", "LODESTAR X")
out["timeline record"] = (sha(raw), len(raw))
out["timeline settings"] = sha(settings)
out["timeline title text"] = sha(pptx._settings_descr(settings)) if hasattr(pptx, "_settings_descr") else "no _settings_descr"
tables = sp.payload_tables(json.loads(raw))
out["timeline sheets"] = (sha([[t.title, t.headers, t.rows] for t in tables]), [t.title for t in tables])
t_raw = raw
# -- Compare
sc = server.LodestarState()
act.load_compare(sc, "prior", "prior.xlsx", book(PRIOR), max_bytes=CAP)
act.load_compare(sc, "current", "current.xlsx", book(ROWS), max_bytes=CAP)
assert sc.onepager_prior is not None and sc.onepager_current is not None, (sc.onepager_compare_msg,)
ck = [k for k, _label, _row in act.linkable_rows(sc)]
act.edit_links(sc, "compare", "add", ck[0], ck[1], "FS")
sc.onepager_compare_title = "Plan, compared"
raw, settings = act._record(sc, "compare", "LODESTAR X")
out["compare record"] = (sha(raw), len(raw))
out["compare settings"] = sha(settings)
out["compare title text"] = sha(pptx._settings_descr(settings)) if hasattr(pptx, "_settings_descr") else "no _settings_descr"
tables = sp.payload_tables(json.loads(raw))
out["compare sheets"] = (sha([[t.title, t.headers, t.rows] for t in tables]), [t.title for t in tables])
for k, v in out.items():
    print(f"  {k}: {v}")
print("  links made:", len(st.onepager_links), len(sc.onepager_compare_links), "| format:", json.loads(t_raw)["lodestar"]["format"], json.loads(raw)["lodestar"]["format"])

# -- what this program says to a format-4 record, by carrier
rec4 = json.loads(t_raw)
rec4["lodestar"]["format"] = 4
rec4["lodestar"]["lists"]["list"]["derived"] = "schedule"
try:
    sp.parse_payload(sp.payload_bytes(rec4))
    print("  parse_payload(format 4): ACCEPTED")
except sp.PayloadError as exc:
    print("  parse_payload(format 4) ->", exc)
wb4 = render_xlsx(TableSet("x", tuple(sp.payload_tables(rec4))))
fresh = server.LodestarState()
got = act.restore_export(fresh, "timeline", "later.xlsx", wb4, max_bytes=CAP)
print("  restore_export(a format-4 .xlsx) ->", got if isinstance(got, str) else f"RESTORED ({type(got).__name__})", "| slide loaded:", fresh.onepager is not None)
on_slot = act.read_list(wb4, "later.xlsx", max_bytes=CAP)
print("  read_list(the same .xlsx on a list slot) ->", on_slot if isinstance(on_slot, str) else f"READ AS A LIST ({len(on_slot.items)} items)")
# the format-4 list sheet alone (the List (restore) sheet dropped as a list): what the sheet parser makes of it
alone = render_xlsx(TableSet("x", tuple(t for t in sp.payload_tables(rec4) if t.title == sp.LIST_SHEETS["list"])))
got = act.read_list(alone, "sheet.xlsx", max_bytes=CAP)
print("  read_list(the List (restore) sheet alone) ->", got if isinstance(got, str) else f"READ AS A LIST ({len(got.items)} items, uid_column={got.uid_column!r})")
print("  python", sys.version.split()[0], "|", sp.__file__[-60:])
```

## `p5_deck_fallback.py` (1723 bytes, sha256 d880d6ef7761e265)

```text
"""Probe (M1): G27 — the alt-text fallback reads named keys only (extra item keys and an extra
Title-settings key change nothing).  argv[1] = a .pyz or a src folder, put FIRST on sys.path."""
import sys
sys.path.insert(0, sys.argv[1])
import json
from schedule_forensics.web import onepager_actions as act
from schedule_forensics.reports import pptx

assert act.__file__.startswith(sys.argv[1]), act.__file__
settings = {"page": "timeline", "title": "Plan", "window": None, "today": None, "marking": "cui",
            "program": "LODESTAR X", "links": [], "sources": {"list": "plan.mpp"}}
items = [
    {"kind": "item", "lane": "Design", "name": "Draft", "start": "2027-01-04", "finish": "2027-02-12", "complete": False, "key": "k1", "uid": "101"},
    {"kind": "item", "lane": "Design", "name": "One day of work", "start": "2027-03-01", "finish": "2027-03-01", "complete": False, "key": "k2", "uid": "102"},
]
plain = act._payload_from_deck(dict(settings), [dict(i) for i in items], "timeline", "deck.pptx")
marked = act._payload_from_deck({**settings, "derived": {"list": "schedule"}},
                                [{**i, "shape": "task", "percent": 50} for i in items], "timeline", "deck.pptx")
print("  the rebuilt record is the same with shape / percent / derived added:", plain == marked,
      "| format", plain["lodestar"]["format"], "| rows", plain["lodestar"]["lists"]["list"]["rows"][2])
print("  _ids(uid='7', percent=0, shape='task') ->", pptx._ids(uid="7", percent=0, shape="task"), "| _ids(uid='') ->", pptx._ids(uid=""))
print("  _item_descr(True, lane='A', **_ids(uid='')) ->", pptx._item_descr(True, lane="A", **pptx._ids(uid="")))
print("  python", sys.version.split()[0], "|", act.__file__[-58:])
```

## `p6_trailing_blank.py` (2142 bytes, sha256 ace6503328b49298)

```text
"""Probe (M1): G29's "F blank" through the Excel carrier — does a six-cell row whose last cell is ""
come back six cells wide?  (G24's round trip compares documents field for field and record bytes.)"""
import json
from schedule_forensics.reports import session_payload as sp
from schedule_forensics.reports.tableset import Table, TableSet
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.reports.xlsx_read import read_xlsx_numbered
from schedule_forensics.web import onepager_actions as act
from schedule_forensics.lodestar import server

CAP = 20 * 1024 * 1024
HEAD = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
ROWS = (("Design", "101", "Draft the plan", "2027-01-04", "2027-02-12", ""),
        ("Build", "103", "Assemble", "2027-03-02", "2027-05-28", ""))
st = server.LodestarState()
act.load_list(st, "plan.xlsx", render_xlsx(TableSet("list", (Table("Sheet1", HEAD, ROWS),))), max_bytes=CAP)
live = st.onepager
print("live doc.rows:", live.rows)
raw, _settings = act._record(st, "timeline", "LODESTAR X")
payload = json.loads(raw)
print("record rows  :", payload["lodestar"]["lists"]["list"]["rows"])
wb = render_xlsx(TableSet("x", tuple(sp.payload_tables(payload))))
back = sp.payload_from_sheets(read_xlsx_numbered(wb, max_columns=act.RESTORE_COLUMNS))
print("xlsx carrier :", back["lodestar"]["lists"]["list"]["rows"])
fresh = server.LodestarState()
got = act.restore_export(fresh, "timeline", "x.xlsx", wb, max_bytes=CAP)
print("restore_export ->", type(got).__name__, "| restored doc.rows:", fresh.onepager.rows if fresh.onepager else None)
print("restored doc == live doc:", fresh.onepager == live, "| items equal:", fresh.onepager.items == live.items, "| rows equal:", fresh.onepager.rows == live.rows)
raw2, _ = act._record(fresh, "timeline", "LODESTAR X")
print("second export writes the same record bytes:", raw2 == raw, "|", len(raw), len(raw2))
# and through the JSON carrier (PowerPoint / PDF): restore_payload
again = server.LodestarState()
sp.restore_payload(again, sp.parse_payload(raw))
print("JSON carrier: restored doc == live doc:", again.onepager == live)
```

## `p7_g28_layout.py` (1909 bytes, sha256 fa0ed6acabc5be67)

```text
"""Probe (M1): G28's rule put on OnePagerItem.milestone ALONE (a subclass, in memory) — what
2.4.0's Timeline layout then draws for a one-day TASK and for a Milestone whose start is earlier."""
import dataclasses, datetime as dt
from schedule_forensics.reports import onepager as op


@dataclasses.dataclass(frozen=True)
class It(op.OnePagerItem):
    shape: str = ""

    @property
    def milestone(self) -> bool:  # G28's rule, verbatim
        return self.shape == "milestone" or (not self.shape and self.start == self.finish)


D = dt.date
items = [
    It("Lane", "Long bar", D(2027, 1, 4), D(2027, 6, 30), 2, None, "", "1", "task"),
    It("Lane", "One day of work", D(2027, 3, 1), D(2027, 3, 1), 3, None, "", "2", "task"),
    It("Lane", "Gate, started earlier", D(2027, 2, 1), D(2027, 5, 3), 4, None, "", "3", "milestone"),
    It("Lane", "Gate, one day", D(2027, 4, 1), D(2027, 4, 1), 5, None, "", "4", "milestone"),
    It("Lane", "Excel one-day row", D(2027, 5, 20), D(2027, 5, 20), 6, None, "", "5", ""),
]
print("DATE_RUNS =", op.DATE_RUNS)
lay = op.build_layout(items, D(2027, 3, 15), "Probe")
T0, T1 = (dt.date.fromisoformat(str(lay.t0)[:10]), dt.date.fromisoformat(str(lay.t1)[:10]))
x_of = lambda d: lay.x0 + (d - T0).days / (T1 - T0).days * (lay.x1 - lay.x0)
for p in lay.items:
    src = next(i for i in items if i.name == p.name)
    print(f"  {p.name!r}: milestone={p.milestone} x0={p.x0:.1f} x1={p.x1:.1f} (x of start {x_of(src.start):.1f}, of finish {x_of(src.finish):.1f}) label={p.label!r} start_label={p.start_label!r} finish_label={p.finish_label!r}")
print("  chart t0..t1:", lay.t0, lay.t1)
# the window: a Milestone whose FINISH lies outside it while its start is inside
win = (D(2027, 1, 1), D(2027, 3, 31))
doc_items = [i for i in items if op.overlaps(i.start, i.finish, win)]
print("  window Jan-Mar keeps (overlaps by stored start..finish):", [i.name for i in doc_items])
```

## `verify_map.py` (12420 bytes, sha256 df5a4c010aa57345)

```text
"""Read-only check of M1.md's anchors against the tree, and of its CLAIMS row counts.

Usage: python -B verify_map.py <repo root> <M1.md>
Reports, for every (file, line, token): EXACT (the token is on that line), NEAR (within 2 lines), MISS.
Nothing is written anywhere.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
MAP = Path(sys.argv[2])
SRC = "src/schedule_forensics/"

ANCHORS: list[tuple[str, int, str]] = []


def add(path: str, pairs: str) -> None:
    for chunk in pairs.strip().split(";"):
        chunk = chunk.strip()
        if not chunk:
            continue
        line, token = chunk.split(" ", 1)
        ANCHORS.append((path, int(line), token.strip()))


add(
    SRC + "reports/onepager.py",
    """154 _UID_HEADS; 167 _DATE_HEAD_RE; 178 UID_HEADER_TEXT; 185 UID_REMEDY; 199 def uid_text; 215 def read_uid;
    227 def uid_key; 461 class OnePagerItem; 483 def milestone; 484 self.start == self.finish;
    488 class OnePagerDoc; 538 def status_label; 548 def complete_legend; 553 def usable_uids;
    571 def item_keys; 596 def key_aliases; 610 def name_keys; 639 def item_ident; 651 def keyed;
    656 replace(it, key=k); 670 def _is_header; 693 class LayoutRead; 702 def detect_layout; 809 def _row_span;
    871 def parse_sheet; 884 class SheetRead; 914 def _uid_header; 966 len(dated) * 2 > len(said);
    982 def has_uid_column; 991 def read_sheet; 1030 def _read_sheet; 1131 OnePagerItem(lane, b, start, finish, i, complete;
    1157 def _uid_notes; 1198 def _uid_remedy; 1254 def parse_workbook; 1265 def parse_numbered_workbook;
    1280 def _doc; 1380 MILESTONE_BOTH_DATES; 1388 DATE_RUNS; 1398 DATE_GAP; 1408 ADDED_2_4_ITEMS;
    1424 ADDED_2_4_SLIDE; 1427 ADDED_2_4; 1430 def date_runs_on; 1523 def mdy; 1528 def slide_label;
    1536 start == finish; 1727 def left_off_note; 1750 def left_off_subtitle; 2670 class Placed; 2712 uid;
    2816 class Layout; 2860 status_label; 2875 left_off; 2884 date_runs; 2903 def overlaps;
    2908 def window_items; 2922 def item_when; 3054 LEFT_OFF_REASON; 3080 def build_layout;
    3170 OnePagerItem(r.lane, r.name, r.date, r.date, r.row, None, r.key); 3251 i.start, i.finish, i.row;
    3252 x_of(it.start; 3261 slide_label(it.name, it.start, it.finish; 3264 xs - ms_half; 3266 max(xe, xs + 3);
    3273 it.complete is True; 3310 xs if it.milestone else xe; 3634 def layout_json; 3639 def subtitle_for;
    3664 def windowed_doc; 3670 replace(doc; 3678 def onepager_tableset; 3701 "Source row" """,
)
add(
    SRC + "reports/session_payload.py",
    """63 FORMAT = 2; 64 FORMATS = (1, 2); 66 ROOT; 68 PAGES; 70 SETTINGS_SHEET; 71 LINKS_SHEET; 72 RISKS_SHEET;
    73 LIST_SHEETS; 79 MAX_PAYLOAD_BYTES; 86 def sniff_export; 109 def record_format; 115 def check_format;
    121 got not in FORMATS; 128 def _list_record; 149 def build_payload; 187 record_format(docs);
    201 def payload_bytes; 208 def parse_payload; 211 MAX_PAYLOAD_BYTES; 220 check_format; 240 def _check_rows;
    261 def list_from_record; 314 def payload_tables; 383 def _rows_table; 402 def payload_from_sheets;
    415 int(float(; 472 def _sheet_rows; 497 def restore_payload; 505 list_from_record""",
)
add(
    SRC + "web/onepager_actions.py",
    """98 RESTORE_COLUMNS = 13; 110 ONEPAGER_COLUMNS = 6; 114 LEGACY_COLUMNS = 5; 169 def read_list;
    227 def _is_export_workbook; 230 max_columns=2; 257 def load_list; 352 def clear_list; 366 def load_compare;
    412 def swap_compare; 444 def clear_compare; 543 _TEMPLATE_HEAD; 544 _LEGACY_HEAD; 553 def _from_shapes;
    588 def restore_export; 619 RESTORE_COLUMNS; 622 payload_from_sheets; 625 check_format;
    633 def _payload_from_deck; 706 FORMAT if with_ids else 1; 720 def _record; 723 build_payload;
    741 def edit_links; 821 def onepager_pptx; 858 def onepager_pdf; 887 def compare_pptx; 922 def compare_pdf;
    964 def onepager_workbook; 987 def compare_workbook; 1015 def _with_record; 1038 build_payload;
    1039 payload_tables""",
)
add(
    SRC + "reports/pptx.py",
    """153 SETTINGS_DESCR; 154 ITEM_DESCR; 157 CUSTOM_XML_NS; 289 def _custom_xml_item; 300 format="1";
    858 def _settings_descr; 864 def _item_descr; 871 def _ids; 1121 def left_off_text; 1427 lay.status_label""",
)
add(SRC + "reports/pdf.py", "111 ATTACHMENT_DESC; 699 ATTACHMENT_DESC")
add(SRC + "reports/pptx_read.py", "141 def _record")
add(SRC + "reports/pdf_read.py", "38 MAX_PAYLOAD_BYTES")
add(SRC + "model/units.py", "123 def format_days")
add(SRC + "reports/tableset.py", "17 Cell =")
add(
    SRC + "reports/onepager_compare.py",
    """182 START_MOVED; 186 STATUSES; 216 class CompareRow; 304 class CompareDoc; 333 def _status;
    376 def _collapse; 405 complete=False; 467 def compare_onepager_docs; 717 start_delta; 726 _status(;
    938 def row_changes; 963 r.prior_milestone and r.current_milestone; 974 def change_log;
    1028 def compare_json; 1101 def delta_text; 1109 class PlacedCompare; 1208 class CompareLayout;
    1284 def _shown_dates; 1293 def _label_for; 1318 def _row_when; 1367 def build_compare_layout;
    1455 xs, xs; 1456 max(xe, xs + 3); 2222 def compare_layout_json; 2226 def compare_subtitle;
    2257 def compare_tableset""",
)
add(
    SRC + "web/lodestar_studio.py",
    "844 def _risk_rows; 870 def _data_drawer; 898 i.complete is not None; 918 def _signed; 926 def _compare_rows; 989 def _change_log",
)
add(
    SRC + "web/onepager_common.py",
    "43 COMPARE_EXPLAINER; 82 def uid_card; 94 class OnePagerSession; 131 class OnePagerSnapshot; 165 def snapshot; 170 def link_key; 180 def cached_layout",
)
add(SRC + "web/onepager.py", "256 def option_label")
add(
    SRC + "web/lodestar_history.py",
    "26 CONTENT; 49 MAX_STEPS = 60; 54 def capture; 68 def changed; 85 class History",
)
add(SRC + "lodestar/server.py", "202 class LodestarState; 591 onepager_cache={}")
add(SRC + "web/driving.py", "161 def _shown_days")
add(SRC + "web/lodestar_actions.py", "118 def perform")
add(
    SRC + "reports/schedule_read.py",
    """127 MAX_SCHEDULE_BYTES; 164 class FieldDef; 189 class SchedTask; 226 class Schedule; 245 class FieldMapping;
    254 class Selection; 352 _TEXT_FIELD_RE; 353 _FLAG_FIELD_RE; 1061 def _read_task; 1160 f"Task {uid}";
    1339 def read_mspdi; 1455 def text_fields; 1460 def flag_fields; 1465 def value; 1489 def _show_duration;
    1490 declared_minutes_per_day or; 1550 def display; 1585 def _named; 1589 def select; 1637 def guess_mapping""",
)
add(
    SRC + "reports/schedule_slack.py",
    "71 class SlackUnavailable; 84 class SlackTable; 110 def format_days; 117 def delta_days; 252 def driving_slack; 438 per_day=schedule.calendar.minutes_per_day",
)
add(
    "tests/reports/test_session_payload_uid.py",
    """140 def test_a_record_is_format_2_only_when_one_of_its_lists_carries_the_column; 150 sp.FORMATS == (1, 2);
    167 def test_this_program_reads_formats_1_and_2; 174 def test_any_other_format_is_refused_by_name;
    177 this program reads formats 1 and 2;
    301 def test_an_excel_export_in_a_later_format_is_refused_by_name_and_the_slide_is_kept;
    377 def _derive_2_1; 391 RECORD_2_1;
    411 def test_a_slide_without_the_column_is_recorded_byte_for_byte_as_lodestar_2_1_recorded_it;
    417 def test_a_record_lodestar_2_1_wrote_restores_exactly_as_2_1_restored_it""",
)
add(
    "tests/lodestar/test_lodestar_restore_api.py",
    "274 def test_mutation_a_record_with_the_wrong_format_is_refused; 289 this program reads formats 1 and 2",
)
add(
    "tests/lodestar/test_lodestar_surface_uid.py",
    """626 def test_the_program_is_2_4_0_and_its_readme_says_what_2_1_does_with_its_exports;
    652 def test_the_readmes_claim_about_a_record_without_the_column_is_what_is_written; 665 sp.FORMATS == (1, 2)""",
)
add(
    "tests/reports/test_schedule_read.py",
    """1842 def test_a_task_or_status_date_this_reader_does_not_read_is_said_never_passed_over;
    2725 def test_select_takes_the_flagged_tasks_and_names_every_one_it_leaves_out;
    2778 def test_an_inactive_flagged_task_is_left_out_for_that_alone;
    2804 def test_nothing_is_selected_until_the_mapping_names_two_fields_of_this_file;
    2401 def test_the_text_and_flag_choices_are_text1_to_30_and_flag1_to_20_in_number_order;
    2828 def test_guess_mapping_takes_only_an_alias_that_says_so_and_never_one_of_two""",
)
add(
    "tests/reports/test_onepager_date_runs.py",
    """183 def test_added_2_4_is_exactly_what_both_placed_items_gained_after_their_last_field;
    196 def test_the_slide_itself_gained_exactly_the_one_field_that_says_where_its_dates_are;
    223 def test_every_added_field_defaults_to_something_that_draws_nothing;
    880 def test_the_layout_json_carries_the_new_keys_on_every_item; 1531 def strip_added;
    1731 SWITCH_OFF_POPULATION_SHA256; 1742 ADDED_2_4; 1784 def test_switch_off_is_the_pinned_2_2_population;
    1789 def test_switch_off_is_the_pristine_checkout""",
)
add(
    "tests/reports/test_onepager_painters.py",
    "1577 _MAIN_BYTES; 1591 def test_with_the_dates_in_the_label_both_exports_are_mains_bytes",
)
add(
    "tests/reports/test_pptx_roundtrip.py",
    "288 def test_the_record_round_trips_through_the_custom_xml_part",
)
add(
    "tests/reports/test_pptx_libreoffice_interop.py",
    "596 def _slide_of; 806 def test_the_sessions_exported_here_exercise_every_attribute_a_restore_writes",
)
add(
    "tests/reports/test_onepager_fill_and_fit.py",
    """328 def test_the_layout_is_laid_out_once_per_state_and_again_when_the_state_changes;
    343 def test_mutation_a_cache_that_ignores_its_key_serves_a_stale_slide;
    408 def test_the_snapshot_carries_every_attribute_of_the_session_protocol;
    416 def test_the_cache_key_reads_every_field_of_a_link_not_only_its_identity""",
)
add("tests/lodestar/test_lodestar_studio_api.py", "80 OWNED; 594 def _untouched_problems")
add(
    "tests/lodestar/test_lodestar_pyz.py",
    """459 def test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim;
    584 def test_the_archive_holds_exactly_57_members_adr_0539_0541_0543_0544_0545_and_lodestar_2_4_name;
    692 def test_every_import_in_every_member_resolves_inside_the_archive""",
)
add("tools/lodestar/build_lodestar.py", "41 MODULES")
add("tests/reports/test_onepager_uid.py", "558 ONEPAGER_COLUMNS == 6")

cache: dict[str, list[str]] = {}
exact = near = miss = 0
problems: list[str] = []
for path, line, token in ANCHORS:
    full = ROOT / path
    if path not in cache:
        cache[path] = full.read_text(encoding="utf-8").splitlines() if full.is_file() else []
    lines = cache[path]
    if not lines:
        miss += 1
        problems.append(f"MISS  {path}: no such file")
        continue

    def has(n: int) -> bool:
        return 1 <= n <= len(lines) and token in lines[n - 1]

    if has(line):
        exact += 1
        continue
    around = [n for n in range(line - 2, line + 3) if has(n)]
    if around:
        near += 1
        problems.append(f"NEAR  {path}:{line} {token!r} is on line {around[0]}")
        continue
    anywhere = [n + 1 for n, text in enumerate(lines) if token in text]
    miss += 1
    problems.append(f"MISS  {path}:{line} {token!r} — found on lines {anywhere[:6]}")

print(f"anchors checked {len(ANCHORS)}: EXACT {exact}, NEAR {near}, MISS {miss}")
for p in problems:
    print(" ", p)

# The CLAIMS table: count the rows of the CONFIRMED table, and the F / M / U bullets.
text = MAP.read_text(encoding="utf-8")
confirmed = text.split("### The CONFIRMED ones", 1)[1].split("### Stale RULING text", 1)[0]
rows = [ln for ln in confirmed.splitlines() if ln.startswith("| ") and not ln.startswith("| #") and "---" not in ln]
ids = [ln.split("|")[1].strip() for ln in rows]
print(f"CONFIRMED rows: {len(rows)}; distinct ids: {len(set(ids))}")
dupes = sorted({i for i in ids if ids.count(i) > 1})
print("duplicate ids:", dupes)
false_part = text.split("### The FALSE ones", 1)[1].split("### The MOVED ones", 1)[0]
moved_part = text.split("### The MOVED ones", 1)[1].split("### The UNVERIFIED ones", 1)[0]
unv_part = text.split("### The UNVERIFIED ones", 1)[1].split("### The CONFIRMED ones", 1)[0]
print("FALSE bullets:", len(re.findall(r"^- \*\*F\d", false_part, flags=re.M)))
print("MOVED bullets:", len(re.findall(r"^- \*\*M\d", moved_part, flags=re.M)))
print("UNVERIFIED bullets:", len(re.findall(r"^- \*\*U\d", unv_part, flags=re.M)))
print("M1.md bytes:", len(text.encode("utf-8")), "lines:", text.count("\n"))
```

## `verify_map2.py` (12003 bytes, sha256 107a17e0ef1a4c75)

```text
"""Second read-only pass over M1.md's line citations: (file, lo, hi, token) — the token must stand on a line
of [lo, hi]. Prints only the failures, each with the nearest line that does hold the token.

Usage: python -B verify_map2.py <repo root>
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
S = "src/schedule_forensics/"
T = "tests/"

CHECKS: list[tuple[str, int, int, str]] = [
    # reports/onepager.py
    (S + "reports/onepager.py", 518, 521, "def completion"),
    (S + "reports/onepager.py", 953, 958, "_NEUTRAL"),
    (S + "reports/onepager.py", 962, 963, "len(dated) == len(said)"),
    (S + "reports/onepager.py", 1102, 1104, "no task or milestone name"),
    (S + "reports/onepager.py", 1119, 1121, "dates swapped"),
    (S + "reports/onepager.py", 1262, 1262, "OnePagerDoc("),
    (S + "reports/onepager.py", 1277, 1277, "OnePagerDoc("),
    (S + "reports/onepager.py", 1288, 1288, "OnePagerDoc("),
    (S + "reports/onepager.py", 2722, 2731, "start_label"),
    (S + "reports/onepager.py", 2722, 2731, "finish_w"),
    (S + "reports/onepager.py", 3222, 3223, "complete is not None"),
    (S + "reports/onepager.py", 3263, 3264, "it.milestone"),
    (S + "reports/onepager.py", 3269, 3270, "xe - xs < 3"),
    (S + "reports/onepager.py", 3355, 3355, "row"),
    (S + "reports/onepager.py", 3397, 3397, "milestone"),
    (S + "reports/onepager.py", 3418, 3418, "uid"),
    (S + "reports/onepager.py", 3701, 3705, "Unique ID"),
    (S + "reports/onepager.py", 3664, 3672, "row"),
    # reports/onepager_compare.py
    (S + "reports/onepager_compare.py", 401, 401, "replace(it"),
    (S + "reports/onepager_compare.py", 406, 406, "the status column"),
    (S + "reports/onepager_compare.py", 497, 498, "keyed(prior.items)"),
    (S + "reports/onepager_compare.py", 775, 780, "milestone"),
    (S + "reports/onepager_compare.py", 784, 786, "start_delta"),
    (S + "reports/onepager_compare.py", 829, 835, "column B holds"),
    (S + "reports/onepager_compare.py", 1290, 1290, "start or finish, finish"),
    (S + "reports/onepager_compare.py", 1302, 1302, "slide_label("),
    (S + "reports/onepager_compare.py", 1307, 1307, "START_MOVED"),
    (S + "reports/onepager_compare.py", 1326, 1326, "=="),
    (S + "reports/onepager_compare.py", 1461, 1462, "< 3"),
    (S + "reports/onepager_compare.py", 1596, 1597, "sh[0] == sh[1]"),
    (S + "reports/onepager_compare.py", 2347, 2367, "Prior swimlane"),
    (S + "reports/onepager_compare.py", 2347, 2367, "Prior complete"),
    (S + "reports/onepager_compare.py", 2347, 2367, "Prior row"),
    (S + "reports/onepager_compare.py", 2370, 2374, "Change log"),
    (S + "reports/onepager_compare.py", 2370, 2374, "Prior row"),
    (S + "reports/onepager_compare.py", 2375, 2393, "Per-swimlane summary"),
    (S + "reports/onepager_compare.py", 640, 827, "row "),
    # reports/session_payload.py
    (S + "reports/session_payload.py", 122, 125, "this program reads formats"),
    (S + "reports/session_payload.py", 227, 227, "not in LIST_SHEETS"),
    (S + "reports/session_payload.py", 319, 335, '"format"'),
    (S + "reports/session_payload.py", 328, 331, "source"),
    (S + "reports/session_payload.py", 410, 413, "settings[cells[0]] = cells[1]"),
    # web/onepager_actions.py
    (S + "web/onepager_actions.py", 205, 208, "is a LODESTAR export, not a list"),
    (S + "web/onepager_actions.py", 610, 614, "_payload_from_deck"),
    (S + "web/onepager_actions.py", 725, 734, '"sources"'),
    # web
    (S + "web/onepager_common.py", 53, 53, "status column"),
    (S + "web/onepager_common.py", 60, 60, "status column"),
    (S + "web/onepager_common.py", 61, 62, "no calendar"),
    (S + "web/onepager_common.py", 187, 189, "hit[1]"),
    (S + "web/lodestar_history.py", 91, 91, "def record"),
    (S + "web/lodestar_history.py", 98, 98, "MAX_STEPS"),
    (S + "web/lodestar_history.py", 102, 102, "def undo"),
    (S + "web/lodestar_history.py", 111, 111, "def redo"),
    (S + "web/onepager.py", 208, 216, "link_key(snap.onepager_links)"),
    (S + "web/onepager_compare.py", 175, 184, "link_key(snap.onepager_compare_links)"),
    (S + "web/onepager_compare.py", 72, 72, "COMPARE_EXPLAINER"),
    (S + "web/onepager_compare.py", 478, 478, "COMPARE_EXPLAINER"),
    (S + "web/onepager_compare.py", 18, 19, "calendar"),
    (S + "web/onepager_compare.py", 458, 458, "calendar"),
    (S + "web/onepager_compare.py", 657, 657, "calendar"),
    (S + "web/chrome.py", 34, 34, "COMPARE_EXPLAINER"),
    (S + "web/chrome.py", 502, 502, "COMPARE_EXPLAINER"),
    (S + "web/lodestar_studio.py", 62, 62, "COMPARE_EXPLAINER"),
    (S + "web/lodestar_studio.py", 1092, 1092, "COMPARE_EXPLAINER"),
    (S + "web/lodestar_studio.py", 1019, 1020, "Prior row"),
    (S + "web/lodestar_studio.py", 926, 986, "Prior done"),
    (S + "web/lodestar_studio.py", 870, 911, "Complete"),
    (S + "web/lodestar_actions.py", 224, 229, "clear_compare"),
    (S + "web/driving.py", 302, 302, "_shown_days"),
    (S + "web/driving.py", 228, 236, "minutes"),
    (S + "engine/driving_slack.py", 117, 117, "driving_slack_days"),
    (S + "engine/driving_slack.py", 394, 394, "driving_slack_days"),
    (S + "web/state.py", 1795, 1797, "duration_days"),
    (S + "web/static/app.js", 604, 604, "act.is_milestone"),
    (S + "web/static/app.js", 613, 613, "ummary"),
    (S + "web/static/driving_path.js", 189, 194, "finish"),
    (S + "web/static/path.js", 587, 595, "finish"),
    # reports/pptx.py, pdf.py, xlsx.py, xlsx_read.py, tableset.py
    (S + "reports/pptx.py", 1417, 1433, "_ids(uid=p.uid)"),
    (S + "reports/pptx.py", 1506, 1506, "left_off_text"),
    (S + "reports/pptx.py", 1862, 1862, "left_off_text"),
    (S + "reports/pptx.py", 1671, 1689, "prior_name"),
    (S + "reports/pptx.py", 1730, 1744, "**ids"),
    (S + "reports/pptx.py", 1671, 1671, "prior_lane"),
    (S + "reports/pdf.py", 1019, 1019, "left_off_text"),
    (S + "reports/xlsx.py", 61, 61, 'cellXfs count="2"'),
    (S + "reports/xlsx.py", 76, 76, "def render_xlsx"),
    (S + "reports/xlsx.py", 151, 151, "def _row_xml"),
    (S + "reports/xlsx_read.py", 176, 176, "def read_xlsx_numbered"),
    (S + "reports/xlsx_read.py", 280, 280, "def _read_sheet_numbered"),
    (S + "reports/xlsx_read.py", 303, 303, "max_columns"),
    (S + "reports/tableset.py", 21, 22, "class Table"),
    (S + "reports/tableset.py", 30, 31, "class TableSet"),
    # reports/schedule_read.py, schedule_slack.py
    (S + "reports/schedule_read.py", 1072, 1076, ".strip()"),
    (S + "reports/schedule_read.py", 1088, 1095, "percent"),
    (S + "reports/schedule_read.py", 1164, 1164, 'flag("Milestone"'),
    (S + "reports/schedule_read.py", 1165, 1165, "uid == 0"),
    (S + "reports/schedule_read.py", 1419, 1419, "title"),
    (S + "reports/schedule_read.py", 1422, 1422, "minutes_per_day=project_calendar.minutes_per_day"),
    (S + "reports/schedule_read.py", 1600, 1600, "bool"),
    (S + "reports/schedule_slack.py", 93, 93, "def of"),
    (S + "reports/schedule_slack.py", 100, 100, "def days"),
    (S + "reports/schedule_slack.py", 259, 259, "unknown"),
    (S + "reports/schedule_slack.py", 265, 265, "summary"),
    (S + "reports/schedule_slack.py", 271, 271, "inactive"),
    (S + "reports/schedule_slack.py", 289, 289, '"date"'),
    (S + "reports/schedule_slack.py", 318, 318, "undated"),
    (S + "reports/schedule_slack.py", 335, 335, '"lag"'),
    (S + "reports/schedule_slack.py", 345, 345, "cycle"),
    (S + "reports/schedule_slack.py", 383, 383, "unsolved"),
    (S + "reports/schedule_slack.py", 416, 434, "notes"),
    # tests
    (T + "reports/test_onepager_window.py", 369, 371, "ADDED_2_4"),
    (T + "reports/test_onepager_window.py", 404, 404, "def test_without_a_window_the_slides_are_the_pristine_slides"),
    (T + "reports/test_pdf_export.py", 239, 239, "fields("),
    (T + "reports/test_pdf_export.py", 588, 588, "fields("),
    (T + "web/test_monolith_split_contract.py", 137, 142, "lodestar"),
    (T + "web/test_monolith_split_contract.py", 203, 205, "lodestar_shell.py"),
    (S + "web/lodestar_actions.py", 149, 149, "restore_export"),
    (T + "lodestar/test_lodestar_pyz.py", 584, 591, "== 57"),
    (T + "lodestar/test_lodestar_pyz.py", 510, 568, "schedule_forensics/web/"),
    (T + "lodestar/test_lodestar_pyz.py", 510, 510, "MEMBERS = ("),
    (T + "reports/test_schedule_read.py", 975, 975, '"Task 6"'),
    (T + "reports/test_schedule_read.py", 1886, 1888, "left_out"),
    (T + "reports/test_schedule_read.py", 2737, 2743, "left_out"),
    (T + "reports/test_schedule_read.py", 2737, 2743, "811"),
    (T + "reports/test_schedule_read.py", 2798, 2801, "left_out"),
    (T + "reports/test_schedule_read.py", 2822, 2822, "unused.left_out) == (True, (), ())"),
    (T + "reports/test_schedule_read.py", 2809, 2809, "sr.Selection((), (), (), False)"),
    (T + "reports/test_onepager_uid.py", 578, 578, "COLUMNS"),
    (T + "lodestar/test_lodestar_surface_uid.py", 228, 228, "Swimlane"),
    (T + "lodestar/test_lodestar_surface_uid.py", 268, 274, "Prior row"),
    (T + "lodestar/test_lodestar_surface_uid.py", 285, 285, "Unique ID"),
    (T + "lodestar/test_lodestar_surface_uid.py", 290, 290, '"Complete", "Row"'),
    (T + "lodestar/test_lodestar_surface_uid.py", 274, 274, "Prior row"),
    (T + "lodestar/test_lodestar_surface_uid.py", 266, 272, "Prior done"),
    (T + "lodestar/test_lodestar_surface_uid.py", 643, 643, "this program reads format 1"),
    (T + "web/test_onepager_surface_uid.py", 439, 439, "Swimlane"),
    (T + "web/test_onepager_surface_uid.py", 500, 500, "Swimlane"),
    (T + "web/test_onepager_surface_uid.py", 522, 522, '"Finish", "Row"'),
    (T + "web/test_onepager_surface_uid.py", 527, 536, "legacy"),
    (T + "web/test_onepager_surface_uid.py", 535, 535, "Source row"),
    (T + "reports/test_onepager_compare_uid.py", 569, 569, "Prior swimlane"),
    (T + "reports/test_onepager_compare_uid.py", 568, 568, "_OLD_ITEM_HEADERS"),
    (T + "reports/test_onepager_compare_uid.py", 555, 555, "def test_the_compared_items_table_gains_three_columns_at_its_end_and_a_change_log_follows"),
    (T + "reports/test_onepager_compare_uid.py", 573, 581, "Unique ID"),
    (T + "reports/test_onepager_risks.py", 671, 679, "Source row"),
    (T + "web/test_onepager_compare_page.py", 424, 424, "Prior complete"),
    (T + "reports/test_onepager_compare.py", 450, 451, "Start delta (calendar days)"),
    (T + "reports/test_onepager_compare_repeats.py", 269, 269, "Prior complete"),
    (T + "lodestar/test_lodestar_studio_browser.py", 1399, 1407, "Prior row"),
    (T + "reports/test_pptx_libreoffice_interop.py", 596, 612, "_NOT_THE_SLIDE"),
    (T + "reports/test_onepager_painters.py", 1607, 1607, "f(lay)"),
    (T + "reports/test_onepager_painters.py", 1591, 1611, "DATE_RUNS"),
    (T + "reports/test_onepager_fill_and_fit.py", 408, 413, "OnePagerSnapshot"),
    # documents
    ("lodestar/README.md", 167, 167, "milestone"),
    ("lodestar/README.md", 193, 193, "live only in memory"),
    ("lodestar/README.md", 201, 201, "2.4.0"),
    ("lodestar/README.md", 57, 70, "LODESTAR 2.4 records"),
    ("lodestar/README.md", 65, 66, "the same record"),
    ("lodestar/README.md", 51, 54, "alt text"),
    ("docs/USER-GUIDE.md", 362, 372, "LODESTAR 2.4"),
]

cache: dict[str, list[str]] = {}
ok = 0
for path, lo, hi, token in CHECKS:
    full = ROOT / path
    if path not in cache:
        cache[path] = full.read_text(encoding="utf-8").splitlines() if full.is_file() else []
    lines = cache[path]
    if not lines:
        print(f"FAIL {path}: no such file")
        continue
    if any(token in lines[n - 1] for n in range(lo, min(hi, len(lines)) + 1)):
        ok += 1
        continue
    hits = [n + 1 for n, text in enumerate(lines) if token in text]
    nearest = sorted(hits, key=lambda n: min(abs(n - lo), abs(n - hi)))[:4]
    print(f"FAIL {path}:{lo}-{hi} {token!r} — nearest lines with it: {nearest}")
print(f"checked {len(CHECKS)}: OK {ok}, FAIL {len(CHECKS) - ok}")
```
