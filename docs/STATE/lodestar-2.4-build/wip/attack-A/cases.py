"""Stage V attack 4: hand-built inputs for every refusal class and the likeliest silent wrong numbers.
Each case: both sides, every task (and one missing UID) as target. Prints one line per (case,target)."""
from __future__ import annotations

import sys

sys.path.insert(0, "/tmp/claude-0/-home-user-Schedule-Manipulation-Analysis-Tool-Experiment/1eaa49fa-a386-5323-a882-02cf8bd1bf72/scratchpad/build/V")
import both  # noqa: E402
from mk import calendar, link, project, task, weekday  # noqa: E402

D = "2026-03-0"  # Mon 3/2 .. Fri 3/6 ; Mon 3/9 is 2026-03-09


def base(l12=None, l23=None, l34=None, t2=None, t3=None, extra=(), cals=None, **kw):
    ts = [
        task(1, D + "2T08:00:00", D + "2T17:00:00"),
        t2 or task(2, D + "3T08:00:00", D + "4T15:00:00", dur="PT14H0M0S", links=[l12 or link(1)]),
        t3 or task(3, D + "5T08:00:00", D + "6T17:00:00", dur="PT16H0M0S", links=[l23 or link(2)]),
        task(4, "2026-03-11T08:00:00", "2026-03-11T17:00:00", links=[l34 or link(3), link(1, kind=3, lag=4800)]),
        *extra,
    ]
    return project(ts, cals, **kw)


CASES: dict[str, str] = {}
CASES["00 base (FS chain + SS lag 1d)"] = base()
CASES["01 percent lag 19 in trace (50% of pred)"] = base(l23=link(2, lag=500, fmt=19))
CASES["01b percent lag 20 in trace"] = base(l23=link(2, lag=500, fmt=20))
CASES["01c percent lag 51 (%?) in trace"] = base(l23=link(2, lag=500, fmt=51))
CASES["01d percent lag 52 (e%?) in trace"] = base(l23=link(2, lag=500, fmt=52))
CASES["01e ZERO percent lag (fmt 19, lag 0)"] = base(l23=link(2, lag=0, fmt=19))
CASES["02 elapsed lag 8 (1 ed) in trace"] = base(l23=link(2, lag=14400, fmt=8))
CASES["02b elapsed lag 6 (eh)"] = base(l23=link(2, lag=600, fmt=6))
CASES["02c zero elapsed lag (fmt 8, lag 0)"] = base(l23=link(2, lag=0, fmt=8))
CASES["02d unknown lag format 99 nonzero"] = base(l23=link(2, lag=4800, fmt=99))
CASES["02e lag format ABSENT nonzero"] = base(l23=link(2, lag=4800, fmt=None))
CASES["02f lag format 39 (d?) nonzero"] = base(l23=link(2, lag=4800, fmt=39))
CASES["02g lag format 0 nonzero"] = base(l23=link(2, lag=4800, fmt=0))
CASES["03 undated task ON the path"] = base(t2=task(2, None, None, dur="PT14H0M0S", links=[link(1)]))
CASES["03a only Start stored ON the path"] = base(t2=task(2, D + "3T08:00:00", None, dur="PT14H0M0S", links=[link(1)]))
CASES["03b undated task OFF the path, no summary link, no loop"] = base(extra=[task(9, None, None, links=[link(4)])])
CASES["03c undated OFF the path + a link on a summary"] = base(extra=[task(9, None, None, links=[link(4)]), task(8, D + "2T08:00:00", D + "6T17:00:00", summary=True, links=[link(1)])])
CASES["03d pre-1985 'NA' date ON the path"] = base(t2=task(2, "1984-01-01T00:00:00", "1984-01-01T00:00:00", dur="PT14H0M0S", links=[link(1)]))
CASES["03e undated OFF path + loop OFF path"] = base(extra=[task(9, None, None, links=[link(4)]), task(20, D + "2T08:00:00", D + "2T17:00:00", links=[link(21)]), task(21, D + "3T08:00:00", D + "3T17:00:00", links=[link(20)])])
CASES["04 link THROUGH a summary (1->S->4 only)"] = project([
    task(1, D + "2T08:00:00", D + "2T17:00:00"),
    task(8, D + "2T08:00:00", D + "6T17:00:00", summary=True, links=[link(1)]),
    task(3, D + "5T08:00:00", D + "6T17:00:00", links=[link(8)]),
    task(4, "2026-03-11T08:00:00", "2026-03-11T17:00:00", links=[link(8), link(3)]),
])
CASES["05 target is summary / inactive / missing"] = base(extra=[
    task(8, D + "2T08:00:00", D + "6T17:00:00", summary=True),
    task(7, D + "2T08:00:00", D + "2T17:00:00", active=False, links=[link(1)]),
    task(0, D + "2T08:00:00", D + "6T17:00:00"),
])
CASES["05b INACTIVE task in the middle of the chain"] = base(t2=task(2, D + "3T08:00:00", D + "4T15:00:00", dur="PT14H0M0S", active=False, links=[link(1)]))
CASES["06 cycle inside the trace (2<->3)"] = base(t2=task(2, D + "3T08:00:00", D + "4T15:00:00", dur="PT14H0M0S", links=[link(1), link(3)]))
CASES["06b cycle OFF the trace, all dated"] = base(extra=[task(20, D + "2T08:00:00", D + "2T17:00:00", links=[link(21)]), task(21, D + "3T08:00:00", D + "3T17:00:00", links=[link(20)])])
CASES["06c target itself on a cycle (4->1)"] = project([
    task(1, D + "2T08:00:00", D + "2T17:00:00", links=[link(4)]),
    task(4, D + "3T08:00:00", D + "3T17:00:00", links=[link(1)]),
])
CASES["07 project CalendarUID does not resolve (99)"] = base(cal_uid=99)
CASES["07b no project CalendarUID at all, no calendars"] = base(cals=[], cal_uid=None)
CASES["07c project calendar with NO working day"] = base(cals=[calendar(1, work=())])
CASES["08 duplicate link same type, different lag (first wins?)"] = base(t3=task(3, D + "5T08:00:00", D + "6T17:00:00", dur="PT16H0M0S", links=[link(2, lag=0), link(2, lag=9600)]))
CASES["08b duplicate pair, different TYPE (both kept?)"] = base(t3=task(3, D + "5T08:00:00", D + "6T17:00:00", dur="PT16H0M0S", links=[link(2, kind=1), link(2, kind=0, lag=4800), link(2, kind=3), link(2, kind=2)]))
CASES["08c external + self links"] = base(t3=task(3, D + "5T08:00:00", D + "6T17:00:00", dur="PT16H0M0S", links=[link(2), link(3), link(555)]))
CASES["09 task names a calendar the file lacks (77)"] = base(t3=task(3, D + "5T08:00:00", D + "6T17:00:00", dur="PT16H0M0S", cal=77, links=[link(2)]))
SAT = calendar(5, "Sat works", exceptions=[("2026-03-07T00:00:00", "2026-03-07T23:59:00", True)])
HOL = calendar(6, "Thu holiday", exceptions=[("2026-03-05T00:00:00", "2026-03-05T23:59:00", False)])
CASES["10 successor on a calendar with a WORKED Saturday"] = project([
    task(1, D + "2T08:00:00", D + "6T17:00:00"),
    task(2, "2026-03-09T13:00:00", "2026-03-10T12:00:00", cal=5, links=[link(1)]),
    task(4, "2026-03-11T08:00:00", "2026-03-11T17:00:00", links=[link(2)]),
], [calendar(1), SAT])
CASES["10b project calendar itself has the worked Saturday + holiday"] = project([
    task(1, D + "2T08:00:00", D + "4T17:00:00"),
    task(2, "2026-03-09T13:00:00", "2026-03-10T12:00:00", links=[link(1)]),
    task(4, "2026-03-11T08:00:00", "2026-03-11T17:00:00", links=[link(2)]),
], [calendar(1, exceptions=[("2026-03-07T00:00:00", "2026-03-07T23:59:00", True), ("2026-03-05T00:00:00", "2026-03-05T23:59:00", False)])])
CASES["10c successor on a calendar with a holiday; pred on project cal"] = project([
    task(1, D + "2T08:00:00", D + "4T17:00:00"),
    task(2, "2026-03-09T13:00:00", "2026-03-10T12:00:00", cal=6, links=[link(1)]),
    task(4, "2026-03-11T08:00:00", "2026-03-11T17:00:00", links=[link(2)]),
], [calendar(1), HOL])
C24 = calendar(9, "24 Hours", work=(1, 2, 3, 4, 5, 6, 7), times=(("00:00:00", "00:00:00"),))
CASES["11 successor on a 24-hour calendar (one block)"] = project([
    task(1, D + "2T08:00:00", D + "4T17:00:00"),
    task(2, "2026-03-07T03:30:00", "2026-03-08T21:15:00", cal=9, links=[link(1)]),
    task(4, "2026-03-11T08:00:00", "2026-03-11T17:00:00", links=[link(2)]),
], [calendar(1), C24])
CASES["11b PROJECT calendar is 24-hour, start 00:00"] = project([
    task(1, D + "2T00:00:00", D + "4T17:00:00"),
    task(2, "2026-03-07T03:30:00", "2026-03-08T21:15:00", links=[link(1)]),
    task(4, "2026-03-11T08:00:00", "2026-03-11T17:00:00", links=[link(2)]),
], [C24], cal_uid=9, start="2026-03-02T00:00:00", mpd=1440)
CASES["11c PROJECT calendar 24-hour, start 08:00 (anchor moves)"] = project([
    task(1, D + "2T08:00:00", D + "4T17:00:00"),
    task(2, "2026-03-07T03:30:00", "2026-03-08T21:15:00", links=[link(1)]),
    task(4, "2026-03-11T08:00:00", "2026-03-11T17:00:00", links=[link(2)]),
], [C24], cal_uid=9, start="2026-03-02T08:00:00", mpd=1440)
NIGHT = calendar(1, "Late", times=(("14:00:00", "18:00:00"), ("19:00:00", "23:00:00")))
CASES["11d late-shift project calendar, start 20:00 (anchor to 14:00)"] = project([
    task(1, D + "2T20:00:00", D + "3T18:00:00"),
    task(2, D + "4T14:00:00", D + "4T21:30:00", links=[link(1)]),
    task(4, D + "6T14:00:00", D + "6T23:00:00", links=[link(2)]),
], [NIGHT], start="2026-03-02T20:00:00")
CASES["12 a task dated BEFORE the project start"] = project([
    task(1, "2026-02-25T13:00:00", "2026-02-26T15:00:00"),
    task(2, "2026-02-27T08:00:00", D + "3T15:00:00", links=[link(1)]),
    task(4, D + "6T08:00:00", D + "6T17:00:00", links=[link(2)]),
])
CASES["13 seconds: 16:59:59, 11:59:59.999, 08:00:29, 08:00:30"] = project([
    task(1, D + "2T08:00:29", D + "2T16:59:59"),
    task(2, D + "3T08:00:30", D + "4T11:59:59.999", links=[link(1)]),
    task(4, D + "6T08:00:00", D + "6T16:59:31", links=[link(2)]),
])
CASES["13b same seconds on the DEFAULT calendar (contiguous ruler)"] = project([
    task(1, D + "2T08:00:29", D + "2T16:59:59"),
    task(2, D + "3T08:00:30", D + "4T11:59:59.999", links=[link(1)]),
    task(4, D + "6T08:00:00", D + "6T16:59:31", links=[link(2)]),
], [], cal_uid=None)
CASES["14 SS / FF / SF with negative and half-minute lags"] = project([
    task(1, D + "2T08:00:00", D + "3T17:00:00"),
    task(2, D + "3T09:00:00", D + "4T15:00:00", links=[link(1, kind=3, lag=-1205)]),
    task(3, D + "4T10:00:00", D + "5T16:00:00", links=[link(2, kind=0, lag=5), link(1, kind=2, lag=-5)]),
    task(4, D + "6T08:00:00", D + "6T17:00:00", links=[link(3, kind=1, lag=15), link(2, kind=2, lag=25)]),
])
CASES["15 dates with offsets / Z / date-only / no seconds"] = project([
    task(1, D + "2T08:00:00Z", D + "2T17:00:00+05:00"),
    task(2, D + "3", D + "4T15:00", links=[link(1)]),
    task(4, D + "6T08:00:00-08:00", D + "6T17:00:00.5", links=[link(2)]),
])
CASES["15b compact ISO date on path (20260303T080000)"] = project([
    task(1, D + "2T08:00:00", D + "2T17:00:00"),
    task(2, "20260303T080000", "20260304T150000", links=[link(1)]),
    task(4, D + "6T08:00:00", D + "6T17:00:00", links=[link(2)]),
])
CASES["16 succ on base-chain calendar (derived from Sat-works)"] = project([
    task(1, D + "2T08:00:00", D + "6T17:00:00"),
    task(2, "2026-03-09T13:00:00", "2026-03-10T12:00:00", cal=12, links=[link(1)]),
    task(4, "2026-03-11T08:00:00", "2026-03-11T17:00:00", links=[link(2)]),
], [calendar(1), SAT, calendar(12, "derived", base=5, weekdays_xml="")])
CASES["17 4x10 project calendar, MinutesPerDay 480 declared"] = project([
    task(1, D + "2T07:00:00", D + "3T17:30:00"),
    task(2, D + "4T07:00:00", D + "5T12:00:00", links=[link(1)]),
    task(4, "2026-03-10T07:00:00", "2026-03-10T17:30:00", links=[link(2)]),
], [calendar(1, work=(2, 3, 4, 5), times=(("07:00:00", "12:00:00"), ("12:30:00", "17:30:00")))], start="2026-03-02T07:00:00", mpd=480)
CASES["18 null row, UID 0 summary, IsNull=true text"] = project([
    task(0, D + "2T08:00:00", D + "6T17:00:00"),
    task(50, null=True),
    "<Task><UID>51</UID><ID>51</ID><IsNull>true</IsNull><Name>x</Name></Task>",
    task(1, D + "2T08:00:00", D + "2T17:00:00"),
    task(4, D + "6T08:00:00", D + "6T17:00:00", links=[link(1), link(0), link(50)]),
])
CASES["19 calendar: mixed day lengths (Fri short), tie rules"] = project([
    task(1, D + "2T08:00:00", D + "5T17:00:00"),
    task(2, D + "6T08:00:00", D + "6T12:00:00", links=[link(1)]),
    task(4, "2026-03-10T08:00:00", "2026-03-10T17:00:00", links=[link(2)]),
], [calendar(1, weekdays_xml="".join([weekday(1, False), weekday(2, True), weekday(3, True), weekday(4, True), weekday(5, True), weekday(6, True, (("08:00:00", "12:00:00"),)), weekday(7, False)]))])
CASES["20 succ link into task whose pred is summary + other pred"] = project([
    task(1, D + "2T08:00:00", D + "2T17:00:00"),
    task(8, D + "2T08:00:00", D + "6T17:00:00", summary=True),
    task(4, "2026-03-11T08:00:00", "2026-03-11T17:00:00", links=[link(8), link(1)]),
])


def main() -> int:
    tally: dict[str, int] = {}
    bad = 0
    for name, xml in CASES.items():
        res = both.run(name, xml, show=False)
        line = []
        for target, (verdict, eng, rep) in res.items():
            tally[verdict] = tally.get(verdict, 0) + 1
            if target == "__file__":
                print(f"[{name}] {verdict}\n      product: {eng}\n      replica: {rep}")
                continue
            line.append(f"{target}:{verdict}")
            if verdict in {"DIFF", "DIFF-DAYS", "REPLICA-ONLY", "CRASH"}:
                bad += 1
                print(f"  !!! [{name}] target {target}: {verdict}\n      engine : {eng}\n      replica: {rep}")
        print(f"[{name}] " + " ".join(line))
        if "-v" in sys.argv:
            for target, (verdict, eng, rep) in res.items():
                print(f"      {target}: engine={eng}\n      {' ' * len(str(target))}  replica={rep}")
    print("TALLY", tally, "BAD", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
