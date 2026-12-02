"""Stage V attack 7: every public function of the new std-lib modules over a file, as one canonical
text. Run under two interpreters and compare the bytes. No third-party import."""
import dataclasses, hashlib, sys
sys.path.insert(0, sys.argv[1])
from decimal import Decimal
from schedule_forensics.reports import schedule_read as R, schedule_slack as S
from schedule_forensics.lodestar import mpp_bridge as B

out = []
def w(*a): out.append(" | ".join(str(x) for x in a))

for path in sys.argv[3:]:
    data = open(path, "rb").read()
    s = R.read_mspdi(data, "f")
    w("FILE", len(data), s.title, s.project_start, s.status_date, s.minutes_per_day, s.declared_minutes_per_day)
    w("CAL", dataclasses.astuple(s.calendar))
    for c in s.calendars: w("CALS", dataclasses.astuple(c))
    for n in s.notes: w("NOTE", n)
    for f in s.fields: w("FIELD", dataclasses.astuple(f))
    w("TEXT", [f.key for f in R.text_fields(s)]); w("FLAG", [f.key for f in R.flag_fields(s)])
    g = R.guess_mapping(s); w("GUESS", dataclasses.astuple(g))
    for t in s.tasks:
        w("TASK", t.uid, t.id, t.name, t.start, t.finish, t.percent, t.milestone, t.summary, t.active, t.manual, t.calendar_uid, t.duration_minutes, t.outline_level, t.wbs, t.duration_formats)
        for f in s.fields:
            w("V", t.uid, f.key, R.value(t, f.key), "=>", R.display(s, t, f.key))
    for l in s.links: w("LINK", dataclasses.astuple(l))
    # select: the guessed mapping, then every (text field, flag field) pair (first 3 x 3), then lane = any field
    maps = [g]
    tf, ff = R.text_fields(s), R.flag_fields(s)
    maps += [R.FieldMapping(a.key, b.key, ()) for a in tf[:3] for b in ff[:3]]
    bools = [f for f in s.fields if f.kind == "bool"][:2]
    maps += [R.FieldMapping("std:Name", b.key, ()) for b in bools]
    maps += [R.FieldMapping("", "", ()), R.FieldMapping("std:Name", "std:Name", ())]
    for m in maps:
        sel = R.select(s, m)
        w("SELECT", dataclasses.astuple(m), sel.ready, [t.uid for t in sel.tasks], sel.lanes, sel.left_out)
    sched = [t.uid for t in s.tasks if t.active and not t.summary]
    limit = int(sys.argv[2])
    step = max(1, len(sched) // limit)
    prev = None
    for target in sched[::step] + [t.uid for t in s.tasks if t.summary][:2] + [-5]:
        try:
            tab = S.driving_slack(s, target)
        except S.SlackUnavailable as e:
            w("SLACK-REFUSED", target, e.kind, e.uids, e.reason); continue
        w("SLACK", target, tab.per_day, tab.notes, tab.minutes)
        w("DAYS", target, [(u, str(tab.days(u)), S.format_days(tab.days(u))) for u, _ in tab.minutes])
        if prev is not None:
            w("DELTA", [str(S.delta_days(tab.days(u), prev.days(u))) for u, _ in tab.minutes[:50]])
        prev = tab
w("FORMAT", [S.format_days(Decimal(x)) for x in ("0", "-0.004", "0.005", "-0.005", "12", "-3.5", "1E+3", "0.125", "-0.125")])
w("BRIDGE", B.MIN_JAVA, B._java_major('openjdk version "1.8.0_292"'), B._java_major('openjdk version "21.0.4" 2024'), B._shown("a/b\\c\x00d.mpp"))
try:
    B.convert(b"<Project/>", "x.mpp")
except B.BridgeError as e:
    w("BRIDGE-REFUSE", e)
text = "\n".join(out)
sys.stdout.write(f"{sys.version.split()[0]} lines={len(out)} sha256={hashlib.sha256(text.encode('utf-8', 'surrogatepass')).hexdigest()}\n")
open(sys.argv[1] + "/../" + "x", "a").close() if False else None
open(f"{sys.argv[0]}.{sys.version_info[0]}{sys.version_info[1]}.out", "w", encoding="utf-8", errors="surrogatepass").write(text)
third = sorted({m.split(".")[0] for m in sys.modules} & {"pydantic", "pydantic_core", "fastapi", "uvicorn", "jinja2", "openpyxl", "starlette", "typing_extensions", "annotated_types"})
sys.stdout.write(f"third-party modules loaded: {third}\n")
