"""Stage V attack 3 driver: one mutant at a time in a scratch copy of the package; the BUILDERS'
tests run against it from the repo root (PYTHONPATH = the scratch src). Resumable."""
from __future__ import annotations

import os
import re
import subprocess
import sys
import time
from pathlib import Path

V = Path("/tmp/claude-0/-home-user-Schedule-Manipulation-Analysis-Tool-Experiment/1eaa49fa-a386-5323-a882-02cf8bd1bf72/scratchpad/build/V")
REPO = Path("/home/user/Schedule-Manipulation-Analysis-Tool-Experiment")
SRC = V / "mut" / "src"
PKG = SRC / "schedule_forensics"
RESULTS = V / "mut" / "results.tsv"
sys.path.insert(0, str(V))
from mutants import M  # noqa: E402

TESTS = {"reports/schedule_slack.py": ["tests/reports/test_schedule_slack.py", "tests/reports/test_schedule_read.py"],
         "reports/schedule_read.py": ["tests/reports/test_schedule_read.py", "tests/reports/test_schedule_slack.py"]}
env = dict(os.environ, PYTHONPATH=str(SRC), PYTHONDONTWRITEBYTECODE="1")


def pytest(files: list[str]) -> tuple[int, str]:
    done = subprocess.run([sys.executable, "-u", "-m", "pytest", *files, "-x", "-q", "-p", "no:cacheprovider", "--no-header", "-o", "addopts="],
                          cwd=REPO, env=env, capture_output=True, text=True, timeout=240)
    return done.returncode, done.stdout + done.stderr


def first_failure(out: str) -> str:
    m = re.search(r"^(?:FAILED|ERROR) (\S+)", out, re.MULTILINE)
    if m:
        return m.group(1)
    m = re.search(r"^_{3,} (\S+) _{3,}$", out, re.MULTILINE)
    return m.group(1) if m else "?"


def main() -> None:
    only = set(sys.argv[1:])
    done_ids = set()
    if RESULTS.exists():
        done_ids = {line.split("\t")[0] for line in RESULTS.read_text().splitlines()}
    if "BASE" not in done_ids:
        where = subprocess.run([sys.executable, "-c", "import schedule_forensics as s; print(s.__file__)"], cwd=REPO, env=env, capture_output=True, text=True).stdout.strip()
        t0 = time.time()
        code, out = pytest(TESTS["reports/schedule_read.py"])
        tail = out.strip().splitlines()[-1]
        with RESULTS.open("a") as fh:
            fh.write(f"BASE\t{'GREEN' if code == 0 else 'RED'}\t{time.time() - t0:.0f}s\t{tail}\timports from {where}\n")
        print("BASE", code, tail, where, flush=True)
        if code != 0:
            print(out[-1500:])
            return
    for mid, rel, old, new, what in M:
        if mid in done_ids or (only and mid not in only):
            continue
        path = PKG / rel
        pristine = path.read_text()
        n = pristine.count(old)
        if n != 1:
            with RESULTS.open("a") as fh:
                fh.write(f"{mid}\tANCHOR-{n}\t0s\t-\t{what}\n")
            print(mid, f"ANCHOR occurs {n} times", flush=True)
            continue
        t0 = time.time()
        try:
            path.write_text(pristine.replace(old, new))
            verdict, by = "SURVIVED", "-"
            for test_file in TESTS[rel]:
                code, out = pytest([test_file])
                if code != 0:
                    verdict, by = "killed", first_failure(out)
                    if code not in (1,):
                        verdict = f"killed(exit {code})"
                    break
        finally:
            path.write_text(pristine)
        with RESULTS.open("a") as fh:
            fh.write(f"{mid}\t{verdict}\t{time.time() - t0:.0f}s\t{by}\t{what}\n")
        print(f"{mid}\t{verdict}\t{time.time() - t0:.0f}s\t{by}\t{what}", flush=True)


if __name__ == "__main__":
    main()
