import logging, sys, time
logging.disable(logging.CRITICAL)
sys.path.insert(0, "/tmp/claude-0/-home-user-Schedule-Manipulation-Analysis-Tool-Experiment/1eaa49fa-a386-5323-a882-02cf8bd1bf72/scratchpad/build/V")
from mk import calendar, project, task
from schedule_forensics.importers.mspdi import parse_mspdi_text
from schedule_forensics.reports import schedule_read as R
exc = [(f"{1990 + i}-01-01T00:00:00", f"{1990 + i}-12-31T23:59:00", False) for i in range(300)]
n = 40
cals = [calendar(1, exceptions=exc)] + [calendar(100 + i, f"c{i}", base=1, weekdays_xml="") for i in range(n)]
tasks = [task(i + 1, "2026-03-02T08:00:00", "2026-03-02T17:00:00", cal=100 + i) for i in range(n)]
doc = project(tasks, cals)
t0 = time.perf_counter(); R.read_mspdi(doc.encode()); t1 = time.perf_counter()
parse_mspdi_text(doc); t2 = time.perf_counter()
print(f"{len(doc)/1e6:.2f} MB, {n} task calendars on a 300-year-holiday base: replica {t1-t0:.2f}s, PRODUCT importer {t2-t1:.2f}s")
