"""Stage V own differential: reports.schedule_read + reports.schedule_slack against the product
importer + engine. Written from the contract, not from the builders' tests.

usage: parity.py <all|N> <file> [<file> ...]
  all -> every active non-summary task is a target;  N -> N targets spread evenly over them
"""
from __future__ import annotations

import sys
import time
from decimal import Decimal
from pathlib import Path

from schedule_forensics.engine.driving_slack import compute_driving_slack
from schedule_forensics.importers.mspdi import parse_mspdi
from schedule_forensics.reports import schedule_read as R
from schedule_forensics.reports import schedule_slack as S


def spread(items: list[int], n: int) -> list[int]:
    if n >= len(items):
        return items
    step = len(items) / n
    return sorted({items[int(i * step)] for i in range(n)})


def one(path: Path, mode: str) -> tuple[int, int, int, list[str]]:
    faults: list[str] = []
    t0 = time.time()
    prod = parse_mspdi(path)
    t1 = time.time()
    mine = R.read_mspdi(path.read_bytes(), path.name)
    t2 = time.time()
    # --- reader vs importer: the things a slack is built on -------------------------------
    ptasks = {t.unique_id: t for t in prod.tasks}
    mtasks = {t.uid: t for t in mine.tasks}
    if set(ptasks) != set(mtasks):
        faults.append(f"TASK-SET differs: only product {sorted(set(ptasks)-set(mtasks))[:8]} "
                      f"only replica {sorted(set(mtasks)-set(ptasks))[:8]}")
    for uid in sorted(set(ptasks) & set(mtasks)):
        p, m = ptasks[uid], mtasks[uid]
        for label, a, b in (
            ("start", p.start, m.start), ("finish", p.finish, m.finish),
            ("summary", p.is_summary, m.summary), ("active", p.is_active, m.active),
            ("milestone", p.is_milestone, m.milestone), ("calendar_uid", p.calendar_uid, m.calendar_uid),
            ("name", p.name, m.name), ("duration", p.duration_minutes, m.duration_minutes),
            ("percent", float(p.percent_complete), float(m.percent)),
        ):
            if a != b:
                faults.append(f"TASK uid={uid} {label}: product={a!r} replica={b!r}")
    plinks = sorted((l.predecessor_id, l.successor_id, l.type.value, l.lag_minutes) for l in prod.relationships)
    mlinks = sorted((l.pred, l.succ, l.kind, l.lag_minutes) for l in mine.links)
    if plinks != mlinks:
        ps, ms = set(plinks), set(mlinks)
        faults.append(f"LINKS differ: {len(plinks)} vs {len(mlinks)}; only product {sorted(ps-ms)[:5]} only replica {sorted(ms-ps)[:5]}")
    if prod.project_start != mine.project_start:
        faults.append(f"PROJECT START product={prod.project_start!r} replica={mine.project_start!r}")
    if prod.status_date != mine.status_date:
        faults.append(f"STATUS DATE product={prod.status_date!r} replica={mine.status_date!r}")
    pc = prod.calendar
    mc = mine.calendar
    for label, a, b in (
        ("minutes_per_day", pc.working_minutes_per_day, mc.minutes_per_day),
        ("weekdays", tuple(sorted(pc.work_weekdays)), tuple(sorted(mc.work_weekdays))),
        ("holidays", tuple(sorted(pc.holidays)), tuple(sorted(mc.holidays))),
        ("working_days", tuple(sorted(pc.working_days)), tuple(sorted(mc.working_days))),
        ("day_segments", tuple(pc.day_segments), tuple(mc.day_segments)),
    ):
        if a != b:
            faults.append(f"PROJECT CALENDAR {label}: product={str(a)[:80]} replica={str(b)[:80]}")
    pcals = {c.uid: c for c in prod.calendars}
    mcals = {c.uid: c for c in mine.calendars}
    if set(pcals) != set(mcals):
        faults.append(f"CALENDAR SET product={sorted(pcals)} replica={sorted(mcals)}")
    for uid in sorted(set(pcals) & set(mcals)):
        a, b = pcals[uid], mcals[uid]
        for label, x, y in (
            ("minutes_per_day", a.working_minutes_per_day, b.minutes_per_day),
            ("weekdays", tuple(sorted(a.work_weekdays)), tuple(sorted(b.work_weekdays))),
            ("holidays", tuple(sorted(a.holidays)), tuple(sorted(b.holidays))),
            ("working_days", tuple(sorted(a.working_days)), tuple(sorted(b.working_days))),
            ("day_segments", tuple(a.day_segments), tuple(b.day_segments)),
        ):
            if x != y:
                faults.append(f"CALENDAR uid={uid} {label}: product={str(x)[:80]} replica={str(y)[:80]}")
    # --- slack vs engine ------------------------------------------------------------------
    scheduled = sorted(u for u, t in ptasks.items() if t.is_active and not t.is_summary)
    targets = scheduled if mode == "all" else spread(scheduled, int(mode))
    values = 0
    refused = 0
    nonzero = 0
    for target in targets:
        try:
            eng = compute_driving_slack(prod, target)
            eng_err = None
        except Exception as exc:  # noqa: BLE001
            eng, eng_err = None, f"{type(exc).__name__}"
        try:
            tab = S.driving_slack(mine, target)
            my_err = None
        except S.SlackUnavailable as exc:
            tab, my_err = None, f"SlackUnavailable[{exc.kind}]"
        except Exception as exc:  # noqa: BLE001
            tab, my_err = None, f"CRASH {type(exc).__name__}: {exc}"
        if eng is None or tab is None:
            if my_err and my_err.startswith("CRASH"):
                faults.append(f"target={target}: replica {my_err} (engine {eng_err})")
            elif eng is None and tab is not None:
                faults.append(f"target={target}: engine refused ({eng_err}) but replica ANSWERED")
            else:
                refused += 1
                if eng is not None:
                    faults.append(f"target={target}: replica refused ({my_err}) where engine answers [over-refusal]")
            continue
        mine_map = dict(tab.minutes)
        if set(eng) != set(mine_map):
            faults.append(f"target={target}: TRACE differs only-engine {sorted(set(eng)-set(mine_map))[:6]} only-replica {sorted(set(mine_map)-set(eng))[:6]}")
        for uid in sorted(set(eng) & set(mine_map)):
            values += 1
            e = eng[uid]
            if e.driving_slack_minutes != mine_map[uid]:
                faults.append(f"target={target} uid={uid}: engine={e.driving_slack_minutes} replica={mine_map[uid]}")
            if e.driving_slack_minutes != 0:
                nonzero += 1
            d = tab.days(uid)
            if Decimal(e.driving_slack_days) != d:
                faults.append(f"target={target} uid={uid}: DAYS engine={e.driving_slack_days} replica={d}")
            if tab.of(uid) != mine_map[uid]:
                faults.append(f"target={target} uid={uid}: of() {tab.of(uid)} != minutes {mine_map[uid]}")
        if tab.of(-987654321) is not None or tab.days(-987654321) is not None:
            faults.append(f"target={target}: of()/days() answer for a uid not on the trace")
        if tab.per_day != prod.calendar.working_minutes_per_day:
            faults.append(f"target={target}: per_day {tab.per_day} != {prod.calendar.working_minutes_per_day}")
    t3 = time.time()
    print(f"{path.name}: tasks={len(ptasks)} scheduled={len(scheduled)} links={len(plinks)} cals={len(pcals)} "
          f"targets={len(targets)} values={values} nonzero={nonzero} refused_both={refused} FAULTS={len(faults)} "
          f"[product parse {t1-t0:.1f}s, replica read {t2-t1:.1f}s, slack {t3-t2:.1f}s]", flush=True)
    for f in faults[:25]:
        print("   FAULT", f, flush=True)
    return len(targets), values, nonzero, faults


def main() -> int:
    mode = sys.argv[1]
    total_t = total_v = total_n = total_f = 0
    for name in sys.argv[2:]:
        t, v, n, f = one(Path(name), mode)
        total_t += t; total_v += v; total_n += n; total_f += len(f)
    print(f"TOTAL targets={total_t} values={total_v} nonzero={total_n} FAULTS={total_f}")
    return 1 if total_f else 0


if __name__ == "__main__":
    raise SystemExit(main())
