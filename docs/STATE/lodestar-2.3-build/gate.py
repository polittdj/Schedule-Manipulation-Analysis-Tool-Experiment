"""The between-stage gate of the LODESTAR 2.3 build (ADR-0546) - the LEAD's instrument.

A stage's "done" is testimony. After every builder stage this script runs ONE fixed population
of test files on the COMMITTED tree, one pytest process at a time, and compares the outcome of
every test with the last gate the ledger accepted. It names, each as a PROBLEM:

    new red         failing now; not a known red, not declared as owed by a later stage
    owed, due       declared by an earlier stage as owed by THIS stage, and still failing
    newly skipped   ran at the last gate, skipped or xfailed now (a red is never "fixed" so)
    gone            a test of the last gate that no longer exists, in a file the stage did not
                    declare as changed (the five instrument files are role O's and exempt)
    not declared    a file under ``tests/`` (or a ``conftest.py``, or the pytest configuration)
                    added, changed or deleted since the last accepted gate that the stage did
                    not declare - so that every edit of a test is on a list a reviewer reads
    statics         ruff, ruff format, mypy, bandit, node --check, check_instruments.py, an
                    uncommitted or unpushed tree
    chunk           a pytest process that did not end as a test run ends

The population is every ``tests/**/test_*.py`` whose text matches PATTERN, plus EXTRA. It is
recomputed at every gate: a new test file joins by itself and a deleted one is seen to go.

    python gate.py run <gate id> [--stage S2b] [--declare FILE] [--budget SECONDS] [--final]
    python gate.py accept <gate id> --why "..."     (the LEAD only: take a gate with problems)
    python gate.py show [<gate id>]
    python gate.py files                            (the population; writes nothing)

``run`` is resumable: it runs the chunks not yet run, stops before starting another once the
budget is spent (it prints ``MORE``) and prints the verdict and ``DONE`` when all have run. A
verdict with no problem is accepted by itself. FILE is JSON, the stage's own declarations::

    {"owed": [{"test": "<node id, or a prefix ending in *, or a test file>", "by": "S3a",
               "why": "..."}],
     "changed_files": [{"file": "tests/... (every test or configuration file touched)",
                        "why": "..."}]}

Standard library, git and the repository's own tools only. Deleted at close-out with this
directory.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess  # nosec B404 - pytest, git and the repo's linters, fixed argument lists
import sys
import time
import xml.etree.ElementTree as ET  # nosec B405 - junit files this script's own pytest wrote
from pathlib import Path

PATTERN = re.compile(
    r"onepager|lodestar|pptx|session_payload|reports\.pdf|reports import pdf|page_space"
    r"|deck_oracle"
)
EXTRA = ("tests/test_standing_rules.py", "tests/web/test_monolith_split_contract.py")
INSTRUMENTS = (
    "tests/reports/page_space_oracle.py",
    "tests/reports/deck_oracle.py",
    "tests/reports/test_onepager_page_space.py",
    "tests/reports/test_onepager_deck.py",
    "tests/reports/page_space_population.py",
)
#: The build's stages in order: a red is "owed by" one of these, and by one that comes LATER.
ORDER = (
    "S1a",
    "S1b",
    "S2a",
    "S2b",
    "S2c",
    "S2d",
    "S2e",
    "S2f",
    "S2g",
    "S2h",
    "S2i",
    "S3a",
    "S3b",
    "S3c",
    "S3d",
    "S3e",
    "S4a",
    "S4b",
    "S4c",
    "S4d",
    "S5a",
    "S5b1",
    "S5b2",
    "S5c",
    "S7",
    "S8a",
    "S8b",
    "S8c",
    "S9",
    "S10",
)
CHUNK = 20
CHUNK_TIMEOUT = 2400
HERE = "docs/STATE/lodestar-2.3-build"
SCRATCH = Path(
    "/tmp/claude-0/-home-user-Schedule-Manipulation-Analysis-Tool-Experiment/"  # nosec B108
    "f4c2be1c-7a82-5681-b6db-ec9da3490bb2/scratchpad/build23/gate"
)


def population(root: Path) -> list[str]:
    """The test files of the gate, sorted, as paths relative to ``root``."""
    found = set()
    for path in (root / "tests").rglob("test_*.py"):
        if PATTERN.search(path.read_text(encoding="utf-8", errors="replace")):
            found.add(path.relative_to(root).as_posix())
    found.update(extra for extra in EXTRA if (root / extra).is_file())
    return sorted(found)


def node_id(classname: str, name: str, modules: dict[str, str]) -> str:
    """A junit test case as a pytest node id (``tests/x/test_y.py::Class::name``)."""
    dotted = classname or name
    best = ""
    for module in modules:
        if (dotted == module or dotted.startswith(module + ".")) and len(module) > len(best):
            best = module
    if not best:
        return f"{classname}::{name}"
    if not classname:
        return modules[best]
    rest = dotted[len(best) + 1 :]
    return "::".join([modules[best], *([rest.replace(".", "::")] if rest else []), name])


def read_junit(xml: Path, modules: dict[str, str]) -> dict[str, str]:
    """Every test case of one junit file: node id -> P / F / S (skipped) / X (xfailed)."""
    out: dict[str, str] = {}
    for case in ET.parse(xml).iter("testcase"):  # nosec B314 - written by our own pytest
        kids = {child.tag: child for child in case}
        if "failure" in kids or "error" in kids:
            verdict = "F"
        elif "skipped" in kids:
            verdict = "X" if "xfail" in (kids["skipped"].get("type") or "") else "S"
        else:
            verdict = "P"
        tid = node_id(case.get("classname") or "", case.get("name") or "", modules)
        out[tid] = "F" if out.get(tid) == "F" else verdict
    return out


def run(cmd: list[str], cwd: Path, env: dict[str, str] | None = None) -> tuple[int, str]:
    done = subprocess.run(  # nosec B603 - no shell; the arguments are built in this file
        cmd, cwd=cwd, env=env, capture_output=True, text=True, check=False
    )
    return done.returncode, (done.stdout + done.stderr).strip()


def statics(root: Path, work: Path) -> dict[str, int]:
    """Exit codes of the repository's static checks and of the tree's own state (0 = good)."""
    env = dict(os.environ, PYTHONPATH=str(root / "src"))
    checks: dict[str, list[str]] = {
        "ruff": ["ruff", "check", "."],
        "format": ["ruff", "format", "--check", "."],
        "mypy": [sys.executable, "-m", "mypy", "src/"],
        "bandit": ["bandit", "-q", "-r", "src"],
        "instruments": [sys.executable, f"{HERE}/check_instruments.py"],
    }
    codes: dict[str, int] = {}
    for name, cmd in checks.items():
        code, text = run(cmd, root, env)
        codes[name] = code
        (work / f"static-{name}.txt").write_text(text + "\n", encoding="utf-8")
    bad_js = []
    for js in sorted((root / "src/schedule_forensics/web/static").glob("*.js")):
        code, text = run(["node", "--check", str(js)], root)
        if code:
            bad_js.append(f"{js.name}: {text[:300]}")
    codes["node"] = len(bad_js)
    (work / "static-node.txt").write_text("\n".join(bad_js) + "\n", encoding="utf-8")
    code, text = run(["git", "status", "--porcelain"], root)
    codes["tree_clean"] = 1 if code or text else 0
    (work / "static-tree_clean.txt").write_text(text + "\n", encoding="utf-8")
    here = run(["git", "rev-parse", "HEAD"], root)
    there = run(["git", "rev-parse", "@{u}"], root)
    codes["pushed"] = 0 if here[0] == 0 and here == there else 1
    return codes


CONFIG = ("pyproject.toml", "pytest.ini", "tox.ini", "setup.cfg")


def touched(root: Path, since: str) -> list[str]:
    """The test and pytest-configuration files that differ between ``since`` and HEAD."""
    code, text = run(["git", "diff", "--name-only", since, "HEAD"], root)
    if code:
        return [f"(git diff {since} HEAD failed: {text[:120]})"]
    names = [line.strip() for line in text.splitlines() if line.strip()]
    return sorted(
        name
        for name in names
        if name.startswith("tests/") or name in CONFIG or name.endswith("conftest.py")
    )


def matches(pattern: str, test: str) -> bool:
    """Whether a declared entry (a node id, a prefix ending in ``*``, or a file) names ``test``."""
    if pattern.endswith("*"):
        return test.startswith(pattern[:-1])
    return test == pattern or test.startswith(pattern + "::")


def load(path: Path, default: object) -> object:
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else default


def last_ids(ledger: Path) -> dict[str, str]:
    """The outcome of every test at the last accepted gate (empty before the first)."""
    path = ledger / "ids.txt"
    if not path.is_file():
        return {}
    rows = (line.split("\t", 1) for line in path.read_text(encoding="utf-8").splitlines())
    return {row[1]: row[0] for row in rows if len(row) == 2}


def judge(
    now: dict[str, str],
    before: dict[str, str],
    state: dict[str, object],
    declared: dict[str, object],
    stage: str,
    final: bool = False,
) -> dict[str, list[str]]:
    """What changed since the last accepted gate, by kind (see the module's docstring)."""
    known = state.get("known_red", {})
    owed = [*state.get("owed", []), *declared.get("owed", [])]  # type: ignore[misc]
    changed = {entry["file"] for entry in declared.get("changed_files", [])}  # type: ignore[union-attr]
    failing = sorted(test for test, verdict in now.items() if verdict == "F")
    new_red, due = [], []
    for test in failing:
        owners = [entry for entry in owed if matches(entry["test"], test)]
        if owners and (final or any(entry["by"] == stage for entry in owners)):
            due.append(test)
        elif test not in known and not owners:  # type: ignore[operator]
            new_red.append(test)
    skipped = sorted(
        test
        for test, verdict in now.items()
        if verdict in "SX" and before.get(test, verdict) in "PF"
    )
    gone = sorted(
        test
        for test in before
        if test not in now and test.split("::")[0] not in changed | set(INSTRUMENTS)
    )
    late = ORDER[ORDER.index(stage) + 1 :] if stage in ORDER else ORDER
    wrong = [
        f"{entry['test']} (by {entry['by']})"
        for entry in declared.get("owed", [])  # type: ignore[union-attr]
        if entry["by"] not in late
    ]
    unused = [
        entry["test"]
        for entry in declared.get("owed", [])  # type: ignore[union-attr]
        if not any(matches(entry["test"], test) for test in failing)
    ]
    return {
        "owed_unused": unused,
        "owed_by_no_later_stage": wrong,
        "failing": failing,
        "new_red": new_red,
        "owed_due": due,
        "newly_skipped": skipped,
        "gone": gone,
        "fixed": sorted(t for t, v in before.items() if v == "F" and now.get(t) == "P"),
        "appeared": sorted(t for t in now if before and t not in before),
    }


def accept(
    ledger: Path,
    gate: str,
    stage: str,
    now: dict[str, str],
    declared: dict,
    why: str,
    final: bool = False,
    head: str = "",
) -> None:
    """Make this gate the one the next is compared with."""
    state = load(ledger / "state.json", {"accepted": [], "known_red": {}, "owed": []})
    assert isinstance(state, dict)  # nosec B101 - the file's own shape
    failing = [test for test, verdict in now.items() if verdict == "F"]
    # a declared pattern is spent on the tests red NOW: it never covers a red of a later gate
    owed = list(state["owed"])
    for entry in declared.get("owed", []):
        for test in failing:
            fresh = {"test": test, "by": entry["by"], "why": entry["why"], "since": stage}
            if matches(entry["test"], test) and not any(
                old["test"] == test and old["by"] == entry["by"] for old in owed
            ):
                owed.append(fresh)
    keep = []
    for entry in owed:
        still = [test for test in failing if matches(entry["test"], test)]
        if entry["by"] != stage and not final:
            keep.append(entry)
        elif still:  # the lead took a gate whose owed reds are still red
            state["known_red"].update(dict.fromkeys(still, f"{gate}: {why}"))
    for test in failing:
        if test not in state["known_red"] and not any(matches(e["test"], test) for e in keep):
            state["known_red"][test] = f"{gate}: {why}"
    state["known_red"] = {t: w for t, w in state["known_red"].items() if now.get(t) == "F"}
    state["owed"] = keep
    state["accepted"].append(gate)
    state["head"] = head or state.get("head", "")
    ledger.mkdir(parents=True, exist_ok=True)
    (ledger / "state.json").write_text(json.dumps(state, indent=1) + "\n", encoding="utf-8")
    rows = "".join(f"{verdict}\t{test}\n" for test, verdict in sorted(now.items()))
    (ledger / "ids.txt").write_text(rows, encoding="utf-8")


def do_run(args: argparse.Namespace) -> int:
    root, ledger = Path(args.root).resolve(), Path(args.ledger or "")
    ledger = ledger if args.ledger else root / HERE / "ledger"
    work = Path(args.work or SCRATCH) / args.gate
    work.mkdir(parents=True, exist_ok=True)
    stage = args.stage or re.sub(r"-r\d+$", "", args.gate)
    if args.declare:
        (work / "declared.json").write_text(Path(args.declare).read_text(encoding="utf-8"))
    declared = load(work / "declared.json", {})
    assert isinstance(declared, dict)  # nosec B101
    in_git = (root / ".git").exists()
    head = run(["git", "rev-parse", "HEAD"], root)[1] if in_git else "no-git"
    plan = load(work / "plan.json", None)
    if plan is None:
        files = population(root)
        chunks = [files[i : i + CHUNK] for i in range(0, len(files), CHUNK)]
        plan = {"head": head, "files": files, "chunks": chunks}
        last = load(ledger / "state.json", {})
        since = last.get("head") if isinstance(last, dict) else None
        plan["touched"] = touched(root, since) if in_git and since else []
        if not args.no_statics:
            plan["statics"] = statics(root, work)
        (work / "plan.json").write_text(json.dumps(plan, indent=1), encoding="utf-8")
    assert isinstance(plan, dict)  # nosec B101
    if plan["head"] != head:
        print(f"REFUSED: HEAD moved ({plan['head']} -> {head}) since gate {args.gate} began")
        return 2
    started, ran = time.monotonic(), 0
    env = dict(os.environ, PYTHONPATH=str(root / "src"))
    for index, files in enumerate(plan["chunks"], 1):
        mark = work / f"chunk-{index}.json"
        if mark.is_file():
            continue
        if ran and time.monotonic() - started > args.budget:
            print(f"MORE: {index - 1} of {len(plan['chunks'])} chunks run; run it again")
            return 0
        xml, began = work / f"chunk-{index}.xml", time.monotonic()
        xml.unlink(missing_ok=True)
        cmd = [sys.executable, "-m", "pytest", *files, "-q", "-p", "no:cacheprovider"]
        cmd += ["--tb=short", f"--junitxml={xml}", "-o", "junit_family=xunit2"]
        cmd += ["--continue-on-collection-errors"]
        with (work / f"chunk-{index}.log").open("w", encoding="utf-8") as log:
            try:
                code = subprocess.run(  # nosec B603 - no shell; arguments built above
                    cmd,
                    cwd=root,
                    env=env,
                    stdout=log,
                    stderr=subprocess.STDOUT,
                    timeout=CHUNK_TIMEOUT,
                    check=False,
                ).returncode
            except subprocess.TimeoutExpired:
                code = -9
        ran += 1
        took = round(time.monotonic() - began)
        mark.write_text(json.dumps({"rc": code, "seconds": took, "files": len(files)}))
    modules = {f[:-3].replace("/", "."): f for f in plan["files"]}
    now: dict[str, str] = {}
    problems: list[str] = []
    chunk_rows = []
    for index in range(1, len(plan["chunks"]) + 1):
        row = load(work / f"chunk-{index}.json", {})
        assert isinstance(row, dict)  # nosec B101
        chunk_rows.append(row)
        xml = work / f"chunk-{index}.xml"
        if row.get("rc") not in (0, 1) or not xml.is_file():
            problems.append(f"chunk {index}: pytest exit {row.get('rc')} (see chunk-{index}.log)")
            continue
        now.update(read_junit(xml, modules))
    state = load(ledger / "state.json", {"accepted": [], "known_red": {}, "owed": []})
    assert isinstance(state, dict)  # nosec B101
    before = last_ids(ledger)
    found = judge(now, before, state, declared, stage, args.final)
    if problems:  # a chunk that did not run leaves its tests "gone": say the cause only
        found["gone"] = []
    told = {entry["file"] for entry in declared.get("changed_files", [])}
    found["not_declared"] = [f for f in plan.get("touched", []) if f not in told | set(INSTRUMENTS)]
    kinds = ("new_red", "owed_due", "newly_skipped", "gone", "owed_by_no_later_stage")
    for kind in (*kinds, "not_declared"):
        problems += [f"{kind.replace('_', ' ')}: {test}" for test in found[kind]]
    for name, code in plan.get("statics", {}).items():
        if code:
            problems.append(f"statics: {name} = {code} (see static-{name}.txt)")
    counts = {v: sum(1 for x in now.values() if x == v) for v in "PFSX"}
    verdict = {
        "gate": args.gate,
        "stage": stage,
        "head": head,
        "files": len(plan["files"]),
        "tests": len(now),
        "passed": counts["P"],
        "failed": counts["F"],
        "skipped": counts["S"],
        "xfailed": counts["X"],
        "seconds": sum(int(row.get("seconds", 0)) for row in chunk_rows),
        "statics": plan.get("statics", {}),
        **found,
        "declared": declared,
        "final": args.final,
        "problems": problems,
        "accepted": not problems,
    }
    (work / "results.json").write_text(json.dumps(now), encoding="utf-8")
    ledger.mkdir(parents=True, exist_ok=True)
    (ledger / f"{args.gate}.json").write_text(json.dumps(verdict, indent=1) + "\n")
    if not problems:
        accept(ledger, args.gate, stage, now, declared, "no problem", args.final, head)
    brief = {k: v for k, v in verdict.items() if k not in ("appeared", "declared", "failing")}
    brief["appeared"] = len(found["appeared"])
    print(json.dumps(brief, indent=1))
    print("DONE")
    return 0 if not problems else 1


def do_accept(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    ledger = Path(args.ledger) if args.ledger else root / HERE / "ledger"
    work = Path(args.work or SCRATCH) / args.gate
    verdict = load(ledger / f"{args.gate}.json", None)
    results = load(work / "results.json", None)
    if not isinstance(verdict, dict) or not isinstance(results, dict):
        print(f"no verdict or no results for gate {args.gate}: run it again")
        return 2
    final = bool(verdict.get("final"))
    accept(
        ledger,
        args.gate,
        verdict["stage"],
        results,
        verdict["declared"],
        args.why,
        final,
        verdict["head"] if verdict["head"] != "no-git" else "",
    )
    verdict["accepted"], verdict["accepted_why"] = True, args.why
    (ledger / f"{args.gate}.json").write_text(json.dumps(verdict, indent=1) + "\n")
    print(f"accepted {args.gate}: {args.why}")
    return 0


def do_show(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    ledger = Path(args.ledger) if args.ledger else root / HERE / "ledger"
    name = f"{args.gate}.json" if args.gate else "state.json"
    print((ledger / name).read_text(encoding="utf-8"))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("verb", choices=("run", "accept", "show", "files"))
    parser.add_argument("gate", nargs="?", default="")
    parser.add_argument("--stage", default="")
    parser.add_argument("--declare", default="")
    parser.add_argument("--why", default="")
    parser.add_argument("--budget", type=int, default=100000)
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[3]))
    parser.add_argument("--ledger", default="")
    parser.add_argument("--work", default="")
    parser.add_argument("--no-statics", action="store_true")
    parser.add_argument("--final", action="store_true", help="every owed red is due (S8c)")
    args = parser.parse_args()
    if args.verb == "show":
        return do_show(args)
    if args.verb == "files":  # the population, for a stage to run by itself (no ledger written)
        print("\n".join(population(Path(args.root).resolve())))
        return 0
    if not args.gate or (args.verb == "accept" and not args.why):
        parser.error("a gate id is required (and --why to accept)")
    return do_run(args) if args.verb == "run" else do_accept(args)


if __name__ == "__main__":
    sys.exit(main())
