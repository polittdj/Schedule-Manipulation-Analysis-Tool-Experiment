"""Stage V: does read_mspdi / driving_slack scale linearly on shapes a 64 MB file can hold?"""
import sys, time
sys.path.insert(0, "/tmp/claude-0/-home-user-Schedule-Manipulation-Analysis-Tool-Experiment/1eaa49fa-a386-5323-a882-02cf8bd1bf72/scratchpad/build/V")
from mk import calendar, link, project, task
from schedule_forensics.reports import schedule_read as R, schedule_slack as S

def t(label, data):
    t0 = time.perf_counter()
    try:
        s = R.read_mspdi(data); out = f"tasks={len(s.tasks)} links={len(s.links)} hol={len(s.calendar.holidays)}"
    except R.ScheduleError as e:
        s = None; out = f"refused: {e}"
    print(f"{time.perf_counter()-t0:7.2f}s {len(data)/1e6:6.1f} MB  {label}: {out}", flush=True)
    return s

for n in (100_000, 200_000, 400_000):
    t(f"{n} minimal tasks", ("<Project><StartDate>2026-03-02T08:00:00</StartDate><Tasks>" + "".join(f"<Task><UID>{i}</UID></Task>" for i in range(n)) + "</Tasks></Project>").encode())
for n in (2_000, 8_000, 32_000):
    exc = [(f"{1990 + (i % 7000)}-01-01T00:00:00", f"{1990 + (i % 7000)}-12-31T23:59:00", False) for i in range(n)]
    t(f"{n} year-long holiday exceptions on the project calendar", project([task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00")], [calendar(1, exceptions=exc)]).encode())
# chain: every task on its own calendar, each based on one big calendar
exc = [(f"{1990 + i}-01-01T00:00:00", f"{1990 + i}-12-31T23:59:00", False) for i in range(300)]
for n in (50, 200):
    cals = [calendar(1, exceptions=exc)] + [calendar(100 + i, f"c{i}", base=1, weekdays_xml="") for i in range(n)]
    tasks = [task(i + 1, "2026-03-02T08:00:00", "2026-03-02T17:00:00", cal=100 + i) for i in range(n)]
    t(f"{n} task calendars each based on a 300-year-holiday base", project(tasks, cals).encode())
# a long chain for slack: n tasks in a line, all on one day
for n in (20_000, 80_000):
    tasks = [task(i + 1, "2026-03-02T08:00:00", "2026-03-02T17:00:00", links=[link(i)] if i else []) for i in range(n)]
    s = t(f"{n}-task FS chain", project(tasks).encode())
    t0 = time.perf_counter()
    tab = S.driving_slack(s, n)
    print(f"{time.perf_counter()-t0:7.2f}s          driving_slack to the last task: trace={len(tab.minutes)}", flush=True)
