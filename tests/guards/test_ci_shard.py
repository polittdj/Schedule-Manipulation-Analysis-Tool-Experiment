"""CI's test split loses no test module and runs none twice (ADR-0576).

CI no longer runs the suite in one job: ``test-shard`` deals the modules into six shards per
Python, and ``floor-shard`` into three, through ``tools/ci_shard.py``. A split can fail quietly in
three ways, and each has a test here, red by its own name:

* the tool's LISTING misses a module pytest would collect — it never runs, and nothing is red.
  Held to pytest's OWN collection (a child pytest with a recorder plugin), never to a second copy
  of the tool's rule: an oracle built from the rule under test cannot judge it.
* the ASSIGNMENT drops or doubles a module. ``check`` re-lists and compares; a mutated ``assign``
  must be refused, naming the module.
* the WIRING runs fewer shards than the tool deals (a matrix of five beside ``--of 6`` drops a
  sixth of the suite, every job green), narrows a shard's pytest, or lets a red shard read as a
  pass (a verdict job without ``if: !cancelled()`` is SKIPPED after a red shard, and GitHub reports
  a skipped job as a success). The workflow is read as text, by indentation (the CI matrix
  installs no YAML library), and each wiring rule is run on a mutated copy that it must refuse.
"""

from __future__ import annotations

import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "tools" / "ci_shard.py"
WORKFLOW = ROOT / ".github" / "workflows" / "ci.yml"

#: shard job -> its verdict job (the context the unsplit job posted, and ``check``'s need)
SPLITS = {"test-shard": "test", "floor-shard": "floor"}


def _tool() -> ModuleType:
    spec = importlib.util.spec_from_file_location("sf_ci_shard_guard", TOOL)
    assert spec is not None and spec.loader is not None, TOOL
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


# ── the listing, against pytest's own collection ──────────────────────────────────────────────

_ORACLE = """
import json, os

SEEN = {}


def pytest_collectreport(report):
    if "::" not in report.nodeid and report.nodeid.endswith(".py"):
        SEEN[report.nodeid] = report.outcome


def pytest_sessionfinish(session):
    with open(os.environ["SF_CI_SHARD_ORACLE_OUT"], "w", encoding="utf-8") as fh:
        json.dump(SEEN, fh)
"""


def test_the_listing_is_what_pytest_collects(tmp_path: Path) -> None:
    """Every module pytest's own collection visits (a module skipped at collection included: it
    is still a module a shard must name) is in the tool's listing, and nothing else is."""
    (tmp_path / "sf_ci_shard_oracle.py").write_text(_ORACLE, encoding="utf-8")
    out = tmp_path / "seen.json"
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith(("COV_CORE_", "PYTEST_", "COVERAGE_")) and k != "SF_ROUTE_COVERAGE"
    }
    env["PYTHONPATH"] = os.pathsep.join([str(tmp_path), env.get("PYTHONPATH", "")]).rstrip(
        os.pathsep
    )
    env["SF_CI_SHARD_ORACLE_OUT"] = str(out)
    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "--collect-only",
            "-q",
            "-p",
            "no:cacheprovider",
            "-p",
            "sf_ci_shard_oracle",
        ],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
        timeout=900,
    )
    assert proc.returncode == 0, proc.stdout[-2000:] + proc.stderr[-2000:]
    seen: dict[str, str] = json.loads(out.read_text(encoding="utf-8"))
    assert len(seen) > 600, ("the oracle saw too few modules to be the suite", len(seen))
    failed = sorted(m for m, outcome in seen.items() if outcome == "failed")
    assert not failed, failed
    listed = set(_tool().collected_modules())
    assert set(seen) == listed, (
        f"only pytest collects: {sorted(set(seen) - listed)}; "
        f"only the tool lists: {sorted(listed - set(seen))}"
    )


# ── the assignment ─────────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("n", [1, 2, 3, 6, 7])
def test_every_module_lands_in_exactly_one_shard(n: int) -> None:
    tool = _tool()
    assert tool.check(n) == []
    modules = tool.collected_modules()
    shards = tool.assign(modules, n)
    flat = [m for shard in shards for m in shard]
    assert len(shards) == n and all(shards)
    assert sorted(flat) == modules  # the same modules, each once
    assert tool.assign(list(reversed(modules)), n) == shards, "the split depends on input order"


def test_the_check_refuses_a_dropped_module(monkeypatch: pytest.MonkeyPatch) -> None:
    tool = _tool()
    real = tool.assign
    shards = real(tool.collected_modules(), 6)
    dropped = shards[2][0]

    def drop(modules: list[str], n: int, root: Path = ROOT) -> list[list[str]]:
        out = real(modules, n, root)
        out[2] = [m for m in out[2] if m != dropped]
        return out

    monkeypatch.setattr(tool, "assign", drop)
    problems = tool.check(6)
    assert [p for p in problems if dropped in p and "no shard" in p], problems


def test_the_check_refuses_a_module_run_twice(monkeypatch: pytest.MonkeyPatch) -> None:
    tool = _tool()
    real = tool.assign
    doubled = real(tool.collected_modules(), 6)[4][0]

    def double(modules: list[str], n: int, root: Path = ROOT) -> list[list[str]]:
        out = real(modules, n, root)
        out[0] = sorted([*out[0], doubled])
        return out

    monkeypatch.setattr(tool, "assign", double)
    problems = tool.check(6)
    assert [p for p in problems if doubled in p and "twice" in p], problems


def test_the_check_refuses_a_path_that_is_not_a_test_module(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    tool = _tool()
    real = tool.assign

    def extra(modules: list[str], n: int, root: Path = ROOT) -> list[list[str]]:
        out = real(modules, n, root)
        out[1] = sorted([*out[1], "tests/conftest.py"])
        return out

    monkeypatch.setattr(tool, "assign", extra)
    problems = tool.check(6)
    assert [p for p in problems if "tests/conftest.py" in p], problems


def test_the_check_refuses_an_empty_shard() -> None:
    """More shards than modules leaves one empty — and pytest given no path runs everything."""
    tool = _tool()
    n = len(tool.collected_modules()) + 1
    assert [p for p in tool.check(n) if f"shard {n} of {n} is empty" in p]


def test_the_listing_follows_pyproject_and_refuses_what_it_cannot_honour(tmp_path: Path) -> None:
    """Against a scratch tree, not this one: ``python_files`` and ``norecursedirs`` are read, the
    defaults apply when unset, and an ``--ignore`` in addopts is refused rather than mis-listed."""
    tool = _tool()
    tests = tmp_path / "tests"
    for rel in ("a/test_x.py", "a/y_test.py", "a/helper.py", "build/test_z.py", ".hid/test_h.py"):
        (tests / rel).parent.mkdir(parents=True, exist_ok=True)
        (tests / rel).write_text("", encoding="utf-8")
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text('[tool.pytest.ini_options]\ntestpaths = ["tests"]\n', encoding="utf-8")
    assert tool.collected_modules(tmp_path) == ["tests/a/test_x.py", "tests/a/y_test.py"]
    pyproject.write_text(
        '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npython_files = ["*.py"]\n'
        'norecursedirs = ["a"]\n',
        encoding="utf-8",
    )
    assert tool.collected_modules(tmp_path) == [
        "tests/.hid/test_h.py",
        "tests/build/test_z.py",
    ]
    pyproject.write_text(
        '[tool.pytest.ini_options]\ntestpaths = ["tests"]\naddopts = "--ignore=tests/a"\n',
        encoding="utf-8",
    )
    with pytest.raises(tool.ShardError):
        tool.collected_modules(tmp_path)


# ── the wiring ─────────────────────────────────────────────────────────────────────────────────


def _jobs(text: str) -> dict[str, list[str]]:
    """Each job under ``jobs:`` (two-space keys) -> its lines, comments dropped."""
    lines = text.splitlines()
    start = lines.index("jobs:")
    jobs: dict[str, list[str]] = {}
    name = ""
    for line in lines[start + 1 :]:
        if line and not line.startswith((" ", "#")):
            break
        if line.lstrip().startswith("#"):
            continue
        key = re.fullmatch(r"  ([\w-]+):\s*", line)
        if key:
            name = key.group(1)
            jobs[name] = []
        elif name:
            jobs[name].append(re.sub(r"\s+#\s.*$", "", line))
    return jobs


def _wiring_problems(text: str) -> list[str]:
    """Every way the workflow's split could drop, narrow or hide a shard; empty when sound."""
    jobs = _jobs(text)
    problems: list[str] = []
    for shard_job, verdict in SPLITS.items():
        if shard_job not in jobs or verdict not in jobs:
            problems.append(f"no {shard_job!r} / {verdict!r} job")
            continue
        body = "\n".join(jobs[shard_job])
        m = re.search(r"(?m)^\s{8}shard:\s*\[([^\]]*)\]\s*$", body)
        if not m:
            problems.append(f"{shard_job}: no inline `shard: [...]` matrix axis")
            continue
        shards = [int(s) for s in m.group(1).split(",") if s.strip()]
        n = len(shards)
        if shards != list(range(1, n + 1)):
            problems.append(f"{shard_job}: shards {shards} are not 1..{n}")
        ofs = [int(x) for x in re.findall(r"--of\s+(\d+)", body)]
        if not ofs or any(x != n for x in ofs):
            problems.append(f"{shard_job}: --of {ofs} beside a matrix of {n} shards")
        if f"--check --of {n}" not in body:
            problems.append(f"{shard_job}: the split is not checked (`ci_shard.py --check`)")
        if not re.search(
            r'(?m)^\s+FILES="\$\(python tools/ci_shard\.py --shard \$\{\{ matrix\.shard \}\} '
            rf'--of {n}\)"$',
            body,
        ):
            problems.append(f"{shard_job}: the shard's modules are not read into FILES")
        if not re.search(r'(?m)^\s+test -n "\$FILES"$', body):
            problems.append(f"{shard_job}: an empty FILES is not refused")
        calls = [ln for ln in body.splitlines() if re.search(r"\bpytest\b.*\$FILES\b", ln)]
        if len(calls) != 1:
            problems.append(f"{shard_job}: {len(calls)} pytest calls on $FILES, not one")
        for call in calls:
            for narrowing in ("-k", "-m", "--deselect", "--ignore", "--lf", "--co", "-x"):
                if re.search(r"(?<!\S)" + re.escape(narrowing) + r"(?=[\s=]|$)", call):
                    problems.append(f"{shard_job}: `{narrowing}` narrows the shard: {call.strip()}")
        vbody = "\n".join(jobs[verdict])
        if not re.search(r"(?m)^\s{4}if:\s*\$\{\{\s*!cancelled\(\)\s*\}\}\s*$", vbody):
            problems.append(f"{verdict}: no `if: ${{{{ !cancelled() }}}}`: a red shard SKIPS it")
        if not re.search(rf"(?m)^\s{{4}}needs:\s*{re.escape(shard_job)}\s*$", vbody):
            problems.append(f"{verdict}: does not need {shard_job}")
        if not re.search(
            rf'\[ "\$\{{\{{ needs\.{re.escape(shard_job)}\.result \}}\}}" != "success" \]', vbody
        ):
            problems.append(f"{verdict}: never reads {shard_job}'s result")
    test_shard = "\n".join(jobs.get("test-shard", []))
    if "--cov-fail-under=0" not in test_shard:
        problems.append("test-shard: pyproject's fail_under=70 would judge each shard alone")
    verdict_body = "\n".join(jobs.get("test", []))
    m = re.search(r"(?m)^\s{8}shard:\s*\[([^\]]*)\]\s*$", test_shard)
    n = len([s for s in m.group(1).split(",") if s.strip()]) if m else 0
    if f"for k in {' '.join(str(k) for k in range(1, n + 1))}; do" not in verdict_body:
        problems.append(f"test: the coverage data check does not name shards 1..{n}")
    if f'if [ "$n" -ne {n} ]; then' not in verdict_body:
        problems.append(f"test: the coverage data check does not count {n} files")
    for gate in (
        "coverage combine cov",
        "coverage report --fail-under=70",
        "coverage report --include='*/schedule_forensics/engine/*' --fail-under=85",
    ):
        if not re.search(rf"(?m)^\s+(?:- )?run:\s*{re.escape(gate)}\s*$", verdict_body):
            problems.append(f"test: no `{gate}`")
    check = [ln for ln in jobs.get("check", []) if re.match(r"\s{4}needs:", ln)]
    listed = re.fullmatch(r"\s{4}needs:\s*\[([^\]]*)\]\s*", check[0]) if len(check) == 1 else None
    needs = {s.strip() for s in listed.group(1).split(",")} if listed else set()
    for job in [*SPLITS, *SPLITS.values()]:
        if job not in needs:
            problems.append(f"check: does not need {job}")
    return problems


def test_the_workflow_runs_every_shard_and_hides_no_red_one() -> None:
    assert _wiring_problems(WORKFLOW.read_text(encoding="utf-8")) == []


#: (mutation name, old text, new text) — each a way to lose tests or a red shard, quietly
_MUTANTS = [
    ("fiveOfSix", "shard: [1, 2, 3, 4, 5, 6]", "shard: [1, 2, 3, 4, 5]"),
    ("ofSeven", "--shard ${{ matrix.shard }} --of 6)", "--shard ${{ matrix.shard }} --of 7)"),
    ("noCheck", "run: python tools/ci_shard.py --check --of 6", "run: echo skipped"),
    (
        "noEmptyGuard",
        '          test -n "$FILES"\n          echo "shard ${{ matrix.shard }} of 6',
        '          echo "shard ${{ matrix.shard }} of 6',
    ),
    ("deselect", "-p no:cacheprovider $FILES", "-p no:cacheprovider -k not_slow $FILES"),
    ("shardFailUnder", "--cov-fail-under=0 ", ""),
    (
        "noCancelGuard",
        "    needs: test-shard\n    if: ${{ !cancelled() }}\n",
        "    needs: test-shard\n",
    ),
    (
        "floorNoCancelGuard",
        "    needs: floor-shard\n    if: ${{ !cancelled() }}\n",
        "    needs: floor-shard\n",
    ),
    ("noResultRead", '"${{ needs.test-shard.result }}" != "success"', '"success" != "success"'),
    ("fiveDataFiles", "for k in 1 2 3 4 5 6; do", "for k in 1 2 3 4 5; do"),
    ("noEngineGate", "--fail-under=85", "--fail-under=0"),
    ("checkDropsShards", "needs: [test, test-shard, floor, floor-shard,", "needs: [test, floor,"),
    ("floorTwoOfThree", "shard: [1, 2, 3]\n", "shard: [1, 2]\n"),
]


@pytest.mark.parametrize(("name", "old", "new"), _MUTANTS, ids=[m[0] for m in _MUTANTS])
def test_each_wiring_rule_refuses_its_mutant(name: str, old: str, new: str) -> None:
    """The wiring check has teeth: each mutant (a real edit of the real workflow) is refused."""
    text = WORKFLOW.read_text(encoding="utf-8")
    assert text.count(old) >= 1, f"{name}: the workflow no longer holds {old!r}"
    assert _wiring_problems(text.replace(old, new)), f"{name}: the mutant passed the wiring check"


def test_the_tool_itself_runs_from_the_command_line() -> None:
    """CI runs the FILE (``python tools/ci_shard.py``), not an import: the same entry point here.
    A shard prints one module per line, and ``--check`` exits 0 on this tree."""
    run = [sys.executable, str(TOOL)]
    ok = subprocess.run([*run, "--check", "--of", "6"], capture_output=True, text=True, timeout=120)
    assert ok.returncode == 0, ok.stderr
    printed = []
    for k in range(1, 7):
        out = subprocess.run(
            [*run, "--shard", str(k), "--of", "6"], capture_output=True, text=True, timeout=120
        )
        assert out.returncode == 0, out.stderr
        printed += out.stdout.split()
    assert sorted(printed) == _tool().collected_modules()
    bad = subprocess.run([*run, "--shard", "7", "--of", "6"], capture_output=True, timeout=120)
    assert bad.returncode != 0
