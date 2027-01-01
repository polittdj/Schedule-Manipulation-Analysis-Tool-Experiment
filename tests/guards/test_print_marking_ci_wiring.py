"""The CI job that witnesses LAW 1 on paper is in ``check``'s needs, runs all four print modules
(POLARIS's two and LODESTAR's two), fails on a skip and on too few PASSED tests, and carries
none of the keys that can switch it or ``check`` off (R-104 / R-116 Q4 / R-119 T1 / R-128,
ADR-0568).

What ``check``'s needs buy, exactly: a red ``print-marking`` leaves ``check`` SKIPPED — it never
RUNS, so it never says "all matrix jobs passed" over a red sheet. That does NOT make GitHub refuse
the merge: GitHub counts a skipped required check as passing ("A job that is skipped will report
its status as Success. It will not prevent a pull request from merging, even if it is a required
check": its own documentation, HOT-V2 N-ci1). So the merge waits on the lead reading every
context (ADR-0564), not on GitHub alone. What this file holds is the WIRING only: R-128 ruled that
no ``if:`` may sit on the job, its steps or ``check`` (``if: always()`` on ``check`` would RUN it,
and pass it, whatever ``print-marking`` did), and the tests below read the workflow for those keys
and the others each test names. They do not, and cannot, hold GitHub's own merge rule.

``tests/web/test_cui_marking_every_sheet_browser.py`` and
``tests/web/test_print_guard_non_chromium_browser.py`` read every printed sheet of a POLARIS page.
They are a LAW 1 witness only where CI runs them in a job a merge waits for: the ``browser`` job
runs them too, but it is outside ``check``'s ``needs`` for its render flakes. So ``ci.yml`` has a
``print-marking`` job, in ``check``'s ``needs``, that runs ONLY the print modules and fails when
pytest reports a skip (every module skips without playwright: a skipped witness read no sheet).

LODESTAR 2.5's lane P adds its own two (R-187 P-V2 TEETH-CI): ``tests/lodestar/
test_lodestar_print_sheets_browser.py`` and ``tests/lodestar/test_lodestar_print_guard_browser.py``
read every printed sheet of a LODESTAR page (a deck, one slide, a Compare deck, the launch page)
the same way, and ran only in the ``browser`` job, outside ``check``'s ``needs`` — the hole
ADR-0568 closed for POLARIS, open for LODESTAR until the job named all four. The sheets module
holds one test that needs Java (it reads a schedule through the real converter): without a JDK it
SKIPS, which the job turns into a failure, so the job carries the ``browser`` job's JDK step.

HOT-V1 (T1) measured that nothing held that wiring: the job taken out of ``check``'s ``needs``, cut
to one module, or with its skip-is-a-failure block removed, and every test stayed green. Each of
those is a test here, red by its own name. HOT-RV1 (T-ci, R-122) then found three edits that ran
no test and passed it all the same: ``--co`` on the pytest line, ``PYTEST_ADDOPTS=--co`` on the
step, and a skip check whose pattern can never match. So the job also reads pytest's own summary
line and fails below a floor of PASSED tests — and the tests below hold that, by running the
step's own checks under bash on pytest's own output (a real pytest run of a scratch module), not
on a line this file made up. The workflow is read as text (no YAML library: the CI
matrix installs none), by indentation — enough for this file's own block style, and a shape this
reader does not know fails the test rather than passing it.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github" / "workflows" / "ci.yml"

#: the job, and the print modules it must run — named here, not read from the workflow
JOB = "print-marking"
#: the fewest tests the job must see PASSED: what the four modules hold (POLARIS's cui 89 + guard
#: 122, measured on this tree: 83 + 122 = 205 at R-122, + 6 at R-128 = 211; LODESTAR's sheets 18 +
#: guard 182 = 200, R-187 P-FIX4 — 411 in all, each module's count read from a full run of the
#: four on this tree with every one PASSED, none skipped). Named here, not read from the workflow.
#: RE-PINNED by name (PRT-B, R-199, lead note): it was ``MIN_PASSED = 411``; 2.5.0's freeze
#: candidate 96097ce already held 445, and R-199's W15 adds 11 to the sheets module — measured on
#: PRT's tree: cui 97 + guard 133 (POLARIS) and sheets 38 + guard 188 (LODESTAR) = 456 PASSED,
#: 0 skipped ("456 passed in 583.66s").
#: RE-PINNED by name again (WP-3, lead note): it was ``MIN_PASSED = 456``; WP-3's witnesses (PRT-V's
#: T1-T8, the P-6 harness twins, WL-1 / WL-2) add 29 — measured on the WP3 tree, the four modules in
#: the job's own order: POLARIS's cui 98 + guard 152 and LODESTAR's sheets 45 + guard 190 = 485
#: PASSED, 0 skipped ("485 passed in 679.84s").
#: RE-PINNED by name a third time (LODESTAR 2.6 build 1, lead A187, ADR-0577): it was
#: ``MIN_PASSED = 485``; the job now also runs tests/reports/test_onepager_marking_strips.py (11
#: tests: the PDF / PPTX strips at 9 pt, on the page, and SEEN — the verifier's F2), with
#: poppler-utils installed so its render tests cannot skip: 485 + 11 = 496.
#: RE-PINNED by name a fourth time (ADR-0612): it was ``MIN_PASSED = 496``; the job now also reads
#: the sheets of Marco's pages inside POLARIS², 10 tests; the other five hold what they held.
MIN_PASSED = 506
MODULES = (
    "tests/web/test_cui_marking_every_sheet_browser.py",
    "tests/web/test_print_guard_non_chromium_browser.py",
    "tests/lodestar/test_lodestar_print_sheets_browser.py",
    "tests/lodestar/test_lodestar_print_guard_browser.py",
    "tests/lodestar/test_lodestar_in_polaris_print_browser.py",
    "tests/reports/test_onepager_marking_strips.py",
)


def _jobs() -> dict[str, list[str]]:
    """Each job under ``jobs:`` (two-space keys) -> its lines (comments kept, blank lines kept)."""
    lines = WORKFLOW.read_text(encoding="utf-8").splitlines()
    start = lines.index("jobs:")
    jobs: dict[str, list[str]] = {}
    name = ""
    for line in lines[start + 1 :]:
        if line and not line.startswith(" ") and not line.startswith("#"):
            break  # the next top-level key
        key = re.fullmatch(r"  ([\w-]+):\s*", line)
        if key:
            name = key.group(1)
            jobs[name] = []
        elif name:
            jobs[name].append(line)
    return jobs


def _code(lines: list[str]) -> list[str]:
    """The lines with YAML comments dropped (a ``#`` line, or ``  # …`` after the content)."""
    out = []
    for line in lines:
        if line.lstrip().startswith("#"):
            continue
        out.append(re.sub(r"\s+#\s.*$", "", line))
    return out


def _runs(lines: list[str]) -> str:
    """Every ``run:`` of the job — its block scalar's lines, or its one line — as one text."""
    out: list[str] = []
    block = -1
    for line in _code(lines):
        indent = len(line) - len(line.lstrip())
        if block >= 0:
            if line.strip() and indent <= block:
                block = -1
            else:
                out.append(line.strip())
                continue
        m = re.match(r"\s*(?:- )?run:\s*(.*)$", line)
        if m:
            if m.group(1) in ("|", ">", "|-", ">-"):
                block = indent
            else:
                out.append(m.group(1))
    return "\n".join(out)


def _job(name: str) -> list[str]:
    jobs = _jobs()
    assert name in jobs, (f"ci.yml has no job {name!r}", sorted(jobs))
    return jobs[name]


def test_the_print_job_is_in_checks_needs() -> None:
    """``check`` — the one context a merge waits for — waits for ``print-marking``. Red on HOT-V1's
    ``ciNeeds`` (the job dropped from the list)."""
    needs = [line for line in _code(_job("check")) if re.match(r"\s{4}needs:", line)]
    assert len(needs) == 1, ("check's needs is not one inline line this reader knows", needs)
    listed = re.fullmatch(r"\s{4}needs:\s*\[([^\]]*)\]\s*", needs[0])
    assert listed, ("check's needs is not an inline list", needs[0])
    assert JOB in [n.strip() for n in listed.group(1).split(",")], needs[0]


def test_the_print_job_runs_the_six_print_modules_and_only_them() -> None:
    """The job's pytest runs exactly the six print modules (POLARIS's two, LODESTAR's two, its
    pages inside POLARIS and the exported PDF's marking strips, ADR-0577), with
    nothing deselected and no node id narrowing a module (``module.py::test_x``: the module is
    still NAMED, so the module list alone cannot see it — WP-3's P-3). Red on HOT-V1's
    ``ciOneModule`` (the guard module alone), on lane P's ``ciNoLodestar`` (the job as it stood
    before R-187: POLARIS's two modules only; P-FIX4's notes call it ``dropBothLodestar``) and on
    a node id appended to a module (``ciNodeId``).

    RENAMED by name (lead note, WP-3 / P-RV4 TEXT-1): it was
    ``test_the_print_job_runs_both_print_modules_and_only_them`` and said "both" for four — it
    says "four" since lane P's R-187 made it four; nothing but session notes names it.
    RENAMED again (lead A187, ADR-0577, the re-verify's TEXT-2): it was
    ``test_the_print_job_runs_the_four_print_modules_and_only_them``; the marking-strips module made
    it five. And again (ADR-0612): Marco inside POLARIS² made it six."""
    for module in MODULES:
        assert (ROOT / module).is_file(), module
    runs = _runs(_job(JOB))
    calls = [line for line in runs.splitlines() if re.search(r"\bpytest\b", line)]
    assert len(calls) == 1, ("one pytest call", calls)
    named = re.findall(r"tests/\S+\.py", calls[0])
    assert sorted(named) == sorted(MODULES), named
    assert "::" not in calls[0], "a node id narrows a module: " + calls[0]
    for narrowing in ("-k", "-m", "--deselect", "--ignore", "--lf", "--last-failed"):
        assert not re.search(r"(?<!\S)" + re.escape(narrowing) + r"(?=[\s=]|$)", calls[0]), (
            narrowing,
            calls[0],
        )


def test_the_print_job_gives_lodestars_java_test_a_jdk_only_root_can_change() -> None:
    """LODESTAR's sheets module reads a schedule through the real converter (one Java-gated test:
    it skips without a ``java``, and the converter's guard refuses a JDK any account can write —
    the runner image ships its JDKs world-writable). The job carries the ``browser`` job's step,
    BEFORE its pytest line. Red on lane P's ``ciNoJdk`` (the step removed, or moved after it)."""
    runs = _runs(_job(JOB))
    step = re.search(r"(?m)^sudo chmod -R go-w /usr/lib/jvm$", runs)
    call = re.search(r"(?m)^pytest\b", runs)
    assert step and call, (bool(step), bool(call), runs)
    assert step.start() < call.start(), "the JDK step runs after pytest"


def test_a_skipped_print_run_fails_the_job() -> None:
    """pytest's output goes (under ``pipefail``, so pytest's own exit code still counts) to a file,
    and a skip in that file exits the step non-zero. Red on HOT-V1's ``ciNoSkipFail`` (the
    ``if grep … skipped …; then … exit 1; fi`` block removed)."""
    runs = _runs(_job(JOB))
    assert re.search(r"(?m)^set -o pipefail$", runs), runs
    tee = re.search(r"\bpytest\b.*\|\s*tee\s+(\S+)\s*$", runs, re.M)
    assert tee, ("pytest's output is not kept in a file", runs)
    report = re.escape(tee.group(1))
    block = re.search(
        r"(?ms)^if grep -q\S* \"([^\"]*)\" " + report + r"; then$(.*?)^fi$", runs[tee.end() :]
    )
    assert block, ("no skip check on " + tee.group(1), runs)
    assert "skipped" in block.group(1) and "SKIPPED" in block.group(1), block.group(1)
    assert re.search(r"(?m)^exit 1$", block.group(2)), block.group(2)


def test_the_print_job_installs_chromium_and_cannot_be_switched_off() -> None:
    """The job installs the browser it prints with, and has no job-level ``if:`` and no
    ``continue-on-error`` anywhere that could turn a red sheet into a green check."""
    lines = _code(_job(JOB))
    assert re.search(r"(?m)playwright install --with-deps chromium$", _runs(lines)), _runs(lines)
    # ADR-0577 (the re-verify's TEETH note): the marking-strips module renders with poppler; without
    # it those tests skip — the job would still fail on the skip, but say so here, by name.
    assert re.search(r"(?m)apt-get install -y poppler-utils$", _runs(lines)), _runs(lines)
    assert not [line for line in lines if re.match(r"\s{4}if:", line)], "a job-level if:"
    assert not [line for line in lines if "continue-on-error" in line], "continue-on-error"


#: pytest options that run no test, or not all of them, and still exit 0
_NO_RUN = ("--co", "--collect-only", "--setup-only", "--setup-plan", "--fixtures", "--markers")


def _after_pytest() -> str:
    """The step's script after its pytest line: the checks the job makes on pytest's output."""
    runs = _runs(_job(JOB))
    tee = re.search(r"\bpytest\b.*\|\s*tee\s+(\S+)\s*$", runs, re.M)
    assert tee, ("pytest's output is not kept in a file", runs)
    assert tee.group(1) == "print.txt", tee.group(1)
    return runs[tee.end() :]


def _pytest_output(tmp: Path, passed: int, skipped: int = 0, *extra: str) -> str:
    """What pytest ITSELF prints (``-q -rs``, as the job runs it) for a scratch module of
    ``passed`` passing and ``skipped`` skipping tests — the oracle is pytest, not this file."""
    # A FRESH folder per call (R-140): two scratch modules of one name, one size and one mtime
    # second (range(211) then range(210)) let Python reuse the first one's cached bytecode, and
    # the 210-test run then reported "211 passed" (HOT-CLOSE-REVIEW F1: 6 of 8 runs red).
    tmp = Path(tempfile.mkdtemp(prefix="run-", dir=tmp))
    module = tmp / "test_scratch_print_count.py"
    source = (
        f"import pytest\n\n@pytest.mark.parametrize('i', range({passed}))\n"
        "def test_pass(i):\n    pass\n"
    )
    if skipped:  # an EMPTY parameter set is itself reported as a skip
        source += (
            f"\n@pytest.mark.parametrize('i', range({skipped}))\n"
            "def test_skip(i):\n    pytest.skip('no playwright')\n"
        )
    module.write_text(source, encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.startswith("PYTEST_")}
    env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    argv = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-rs", *extra]
    done = subprocess.run(
        [*argv, module.name],
        cwd=tmp,
        env=env,
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    return done.stderr + done.stdout  # the summary stays the LAST line, as under `2>&1`


def _job_exit(tmp: Path, output: str, script: str) -> int:
    """``script`` run as GitHub runs a step (``bash -e``, with the step's ``pipefail``) in a
    directory whose ``print.txt`` holds ``output``."""
    (tmp / "print.txt").write_text(output, encoding="utf-8")
    done = subprocess.run(
        ["bash", "-e", "-o", "pipefail", "-c", script],
        cwd=tmp,
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )
    return done.returncode


def test_the_print_job_fails_unless_enough_tests_passed(tmp_path: Path) -> None:
    """R-122 T-ci: the job's checks pass pytest's own report of MIN_PASSED passed tests and fail
    one test fewer, and fail a run that only COLLECTED them (``--co``: "N tests collected", no
    "skipped"). Red when the count check is removed or its floor lowered."""
    script = _after_pytest()
    full = _pytest_output(tmp_path, MIN_PASSED)
    assert re.search(rf"(?m)^{MIN_PASSED} passed\b", full), full[-300:]
    assert _job_exit(tmp_path, full, script) == 0, full[-300:]
    short = _pytest_output(tmp_path, MIN_PASSED - 1)
    assert _job_exit(tmp_path, short, script) != 0, ("one test fewer passed the job", short[-300:])
    listed = _pytest_output(tmp_path, MIN_PASSED, 0, "--co")
    assert "collected" in listed and "skipped" not in listed, listed[-300:]
    assert _job_exit(tmp_path, listed, script) != 0, ("a collect-only run passed", listed[-300:])


def test_the_print_job_runs_the_tests_it_collects() -> None:
    """R-122 T-ci: nothing turns the job's pytest into a run of no test — no collect-only family
    option on its line, and no ``PYTEST_ADDOPTS`` anywhere in the job or the workflow (an option
    set there reaches pytest without appearing on its line). Red on HOT-RV1's ``rvCollectOnly``
    and ``rvAddopts``."""
    calls = [line for line in _runs(_job(JOB)).splitlines() if re.search(r"\bpytest\b", line)]
    assert len(calls) == 1, ("one pytest call", calls)
    for option in _NO_RUN:
        assert not re.search(r"(?<!\S)" + re.escape(option) + r"(?=[\s=]|$)", calls[0]), (
            option,
            calls[0],
        )
    code = _code(WORKFLOW.read_text(encoding="utf-8").splitlines())
    assert not [line for line in code if "PYTEST_ADDOPTS" in line], "PYTEST_ADDOPTS is set"


def test_the_skip_check_matches_pytests_own_skip_report(tmp_path: Path) -> None:
    """R-122 T-ci: the skip check (``if grep … print.txt; then … exit 1; fi``) fires on what pytest
    itself prints for a skipped test — its ``-rs`` line and its summary — and not on a run where
    every test passed. Red on HOT-RV1's ``rvGrepNever`` (a pattern that can never match)."""
    block = re.search(r"(?ms)^if grep -q\S* \"[^\"]*\" print\.txt; then$.*?^fi$", _after_pytest())
    assert block, ("no skip check on print.txt", _after_pytest())
    skipped = _pytest_output(tmp_path, 3, 1)
    assert re.search(r"(?m)^SKIPPED ", skipped) and "1 skipped" in skipped, skipped[-300:]
    assert _job_exit(tmp_path, skipped, block.group(0)) != 0, ("a skip passed", skipped[-300:])
    passed = _pytest_output(tmp_path, 3)
    assert _job_exit(tmp_path, passed, block.group(0)) == 0, passed[-300:]


#: YAML keys that switch a job or a step off, or hand its script to another shell, wherever they
#: sit on a line (block or flow style, quoted or not) — ``if`` / ``shell`` / ``defaults`` /
#: ``needs`` / ``continue-on-error``
_KEY = r"(?:^|[\s{{,\[-])[\"']?(?:{})[\"']?\s*:(?=\s|$)"


def _keyed(lines: list[str], *keys: str) -> list[str]:
    """The code lines of ``lines`` that carry one of ``keys`` as a YAML key."""
    pattern = re.compile(_KEY.format("|".join(re.escape(k) for k in keys)))
    return [line for line in _code(lines) if pattern.search(line)]


def test_nothing_on_the_print_job_or_its_steps_can_switch_it_off() -> None:
    """R-128 (HOT-V2 T-ci2 / T-ci3): no ``if:`` on the job or on ANY of its steps, no ``shell:``
    and no ``defaults:`` (a step or a job default shell of ``true {0}`` runs nothing and passes),
    no ``needs:`` (a red ``browser`` it waited for would SKIP it, and ``check`` with it), no
    ``continue-on-error``. Red BY NAME on ``cvStepIf``, ``cvStepIfHashFiles``, ``cvStepShell``,
    ``cvJobDefaultsShell`` and ``cvPrintNeedsBrowser``."""
    lines = _job(JOB)
    for key in ("if", "shell", "defaults", "needs", "continue-on-error"):
        assert not _keyed(lines, key), (f"{key}: on the print job", _keyed(lines, key))


def test_check_has_no_if() -> None:
    """R-128 (HOT-V2 T-ci2, N-ci1): ``check`` carries no ``if:`` — ``if: always()`` there runs it,
    and passes it, whatever ``print-marking`` did. Red BY NAME on ``cvCheckAlways``."""
    assert not _keyed(_job("check"), "if"), _keyed(_job("check"), "if")


def test_the_workflow_sets_no_default_shell() -> None:
    """R-128 (HOT-V2 T-ci3): no workflow-level ``defaults:`` — its ``run.shell`` reaches every
    step of every job, the print job's included, from ABOVE ``jobs:`` (outside every job's
    lines). Red BY NAME on ``cvWfDefaultsShell``."""
    lines = WORKFLOW.read_text(encoding="utf-8").splitlines()
    top = [line for line in _code(lines) if line and not line[0].isspace()]
    assert "jobs:" in top, top
    assert not [line for line in top if re.match(r"[\"']?defaults[\"']?\s*:", line)], top
