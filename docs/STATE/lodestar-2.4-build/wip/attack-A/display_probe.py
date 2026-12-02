"""Stage V attack 4 (display honesty): absent -> '' never a zero; durations / slack in days of the
file's MinutesPerDay; dates in the One-Pager's own form; a fixture differential against the product."""
import logging, sys
from decimal import ROUND_HALF_UP, Decimal
logging.disable(logging.CRITICAL)
sys.path.insert(0, "/tmp/claude-0/-home-user-Schedule-Manipulation-Analysis-Tool-Experiment/1eaa49fa-a386-5323-a882-02cf8bd1bf72/scratchpad/build/V")
from mk import project, task
from schedule_forensics.importers.mspdi import parse_mspdi
from schedule_forensics.reports import schedule_read as R
from schedule_forensics.reports.onepager import mdy

bad = []
# 1 a bare task: nothing stored -> '' for EVERY catalogued, baseline and custom key
bare = "<Task><UID>1</UID><Name>bare</Name></Task>"
full = task(2, "2026-03-02T08:00:00", "2026-03-03T17:00:00", dur="PT12H0M0S", pct=45, extra=(
    "<TotalSlack>48000</TotalSlack><FreeSlack>-24000</FreeSlack><Cost>123456</Cost><Work>PT20H0M0S</Work>"
    "<RemainingDuration>PT1H0M0S</RemainingDuration><ActualDuration>PT5H0M0S</ActualDuration>"
    "<Baseline><Number>0</Number><Start>2026-03-01T08:00:00</Start><Finish>1984-01-01T00:00:00</Finish><Duration>PT20H0M0S</Duration></Baseline>"
    "<ExtendedAttribute><FieldID>188743731</FieldID><Value>lane A</Value></ExtendedAttribute>"
    "<ExtendedAttribute><FieldID>188743752</FieldID><Value>1</Value></ExtendedAttribute>"
    "<ExtendedAttribute><FieldID>188743767</FieldID><Value>3.50</Value></ExtendedAttribute>"))
el = task(3, "2026-03-02T08:00:00", "2026-03-05T08:00:00", dur="PT72H0M0S").replace("<DurationFormat>7</DurationFormat>", "<DurationFormat>8</DurationFormat>")
defs = ("<ExtendedAttributes>"
        "<ExtendedAttribute><FieldID>188743731</FieldID><FieldName>Text1</FieldName><Alias>Swimlane</Alias></ExtendedAttribute>"
        "<ExtendedAttribute><FieldID>188743752</FieldID><FieldName>Flag1</FieldName><Alias>One Pager</Alias></ExtendedAttribute>"
        "<ExtendedAttribute><FieldID>188743767</FieldID><FieldName>Number1</FieldName></ExtendedAttribute>"
        "</ExtendedAttributes>")
for mpd in (480, 600):
    s = R.read_mspdi(project([bare, full, el], mpd=mpd, extra_root=defs).encode())
    by = {t.uid: t for t in s.tasks}
    keys = [f.key for f in s.fields]
    shown_bare = {k: R.display(s, by[1], k) for k in keys if k not in ("std:Unique ID", "std:Name")}
    nonblank = {k: v for k, v in shown_bare.items() if v != ""}
    print(f"MinutesPerDay {mpd}: fields offered {len(keys)}; bare task shows a value under: {nonblank}")
    if nonblank:
        bad.append(f"bare task shows {nonblank}")
    for k in keys:
        print(f"   {k:28s} raw={R.value(by[2], k)!r:26s} shows={R.display(s, by[2], k)!r}")
    print(f"   elapsed task std:Duration raw={R.value(by[3], 'std:Duration')!r} shows={R.display(s, by[3], 'std:Duration')!r}")
    print("   SchedTask.percent of the bare task (the ATTRIBUTE):", by[1].percent, "| value():", repr(R.value(by[1], "std:% Complete")), "| select-ready guess:", R.guess_mapping(s))
    sel = R.select(s, R.guess_mapping(s))
    print("   select ->", [t.uid for t in sel.tasks], sel.lanes, sel.left_out)
print("unknown key ->", repr(R.display(s, by[2], "std:No Such Field")), repr(R.display(s, by[2], "ext:999")), repr(R.display(s, by[2], "")))

# 2 fixture differential: Duration / dates / percent against the PRODUCT's own values
total = 0
for path in sys.argv[1:]:
    prod = parse_mspdi(path)
    mine = R.read_mspdi(open(path, "rb").read())
    per_day = mine.declared_minutes_per_day or mine.minutes_per_day
    pm = {t.unique_id: t for t in prod.tasks}
    for t in mine.tasks:
        p = pm[t.uid]
        shown = R.display(mine, t, "std:Duration")
        if R.value(t, "std:Duration"):
            div = 1440 if p.duration_is_elapsed else per_day
            q = (Decimal(p.duration_minutes) / div).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            text = format(q, "f").rstrip("0").rstrip(".") or "0"
            want = f"{text} {'ed' if p.duration_is_elapsed else 'd'}"
            total += 1
            if shown != want:
                bad.append(f"{path.split('/')[-1]} uid {t.uid} Duration shows {shown!r}, product arithmetic {want!r}")
        for key, when in (("std:Start", p.start), ("std:Finish", p.finish)):
            total += 1
            shown = R.display(mine, t, key)
            want = "" if when is None else mdy(when.date())
            if shown != want:
                bad.append(f"{path.split('/')[-1]} uid {t.uid} {key} shows {shown!r}, onepager.mdy {want!r}")
        total += 1
        shown = R.display(mine, t, "std:% Complete")
        if R.value(t, "std:% Complete") and Decimal(shown.rstrip("%")) != Decimal(str(p.percent_complete)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP).normalize():
            bad.append(f"{path.split('/')[-1]} uid {t.uid} percent shows {shown!r}, product {p.percent_complete}")
print(f"fixture differential: {total} shown values checked against the product; BAD {len(bad)}")
for b in bad[:12]:
    print("  BAD", b)
