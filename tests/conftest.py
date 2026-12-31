"""Shared fixtures — session-scoped golden schedules, parsed once and reused.

The committed MSPDI goldens (Project2 / Project5) are ~16k lines each and were re-parsed dozens
of times across the suite. A parsed :class:`Schedule` is frozen/immutable, so one parse is safely
shared for the whole session. Use the ``golden`` callable for parametrized cases
(``golden(project)``) or the named ``golden_project2`` / ``golden_project5`` fixtures directly.
"""

from __future__ import annotations

import logging
import os
import sys
from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager, contextmanager
from functools import cache
from pathlib import Path
from typing import Any

import pytest

from schedule_forensics.importers import parse_mspdi
from schedule_forensics.model.schedule import Schedule

_GOLDEN_DIR = Path(__file__).resolve().parent / "fixtures" / "golden" / "project2_5"


@pytest.fixture
def reset_redacting_logging() -> Iterator[None]:
    """Return the ``schedule_forensics`` logger to its pristine, UNconfigured state around a test.

    ``configure_logging`` installs a process-global handler on the ``schedule_forensics`` root and
    is idempotent-by-replacement, so once ANY test (or entry point) has run, the handler lingers.
    A startup-wiring test that then asserts "the handler is present after calling my entry point"
    passes vacuously off that leftover — it would still pass if the entry point's
    ``configure_logging()`` call were deleted (audit re-review, 2026-07-17). Requesting this fixture
    clears the handlers + restores ``propagate`` + resets the module's ``_configured`` flag BEFORE
    the test, so the entry point under test must freshly install the handler for the assertions to
    hold; the prior state is restored AFTER so no cross-test leakage is introduced either way.
    """
    import schedule_forensics.logging_redaction as lr

    root = logging.getLogger("schedule_forensics")
    saved_handlers = root.handlers[:]
    saved_propagate = root.propagate
    saved_level = root.level
    saved_configured = lr._configured
    root.handlers.clear()
    root.propagate = True
    lr._configured = False
    try:
        yield
    finally:
        root.handlers[:] = saved_handlers
        root.propagate = saved_propagate
        root.setLevel(saved_level)
        lr._configured = saved_configured


@contextmanager
def _logging_put_back() -> Iterator[None]:
    """The ``schedule_forensics`` logger as it was before the block, whatever was done to it."""
    import schedule_forensics.logging_redaction as lr

    root = logging.getLogger("schedule_forensics")
    saved = (root.handlers[:], root.propagate, root.level, lr._configured)
    try:
        yield
    finally:
        root.handlers[:], root.propagate, level, lr._configured = saved
        root.setLevel(level)


@pytest.fixture(scope="session")
def put_logging_back() -> Callable[[], AbstractContextManager[None]]:
    """For a fixture of a wider scope that builds the app: it is set up BEFORE the per-test restorer
    below looks at the logger, so what it changes would be taken for how things were, and left to
    every module after it (ADR-0599's own oracle did that; CI's floor job said so)."""
    return _logging_put_back


@pytest.fixture(autouse=True)
def _restore_redacting_logging() -> Iterator[None]:
    """Undo any ``configure_logging`` a test triggers, so logging state cannot leak forward.

    ``configure_logging`` sets ``propagate = False`` on the ``schedule_forensics`` logger — correct
    and deliberate for the shipped tool (records must not escape to an unredacted root handler,
    Law 1) — and installs a process-global handler. It is reached from ``cli.main()``,
    ``launcher.main()`` and, on first use, from ``get_logger()``, so **17 tests across three
    modules** configured it and left it configured (measured 2026-08-03 by per-test bisect:
    ``tests/exhibits/test_cli_guards.py`` 1, ``tests/test_launcher.py`` 12,
    ``tests/test_logging_redaction.py`` 4).

    With ``propagate = False`` in force, pytest's ``caplog`` — which captures by propagation to the
    root logger — sees nothing, so a later test asserting on a warning reads an empty
    ``caplog.text``. That is **version-sensitive**: pytest 9.1.x additionally attaches its capture
    handler to the ``schedule_forensics`` logger itself and masks the leak, while **pytest 8.0.2
    and 8.4.2 fail** the four importer calendar-warning tests (``test_mspdi.py`` twice,
    ``test_xer.py`` twice). ``pytest>=8`` is unbounded, so which behaviour a checkout gets is
    decided by the resolver, not by this repository.

    Restoring here rather than adding a fixture request to each of the 17 sites is deliberate: the
    next test to call an entry point would otherwise reintroduce the leak silently. The
    companion :func:`reset_redacting_logging` is unrelated and stays — it *pre*-clears so a
    startup-wiring test must freshly install the handler; this one *post*-restores. Being autouse,
    this fixture is set up first and torn down last, so it runs after that fixture's own restore.
    """
    with _logging_put_back():
        yield


@pytest.fixture(autouse=True)
def _isolate_schedule_cache(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Give every test its own empty SQLite schedule cache (v4 Feature 2), so a test never reads or
    writes the operator's real ``~/.cache/schedule-forensics`` and one test's cached bytes can never
    leak into another. The upload route caches parsed schedules keyed by content hash; a cache hit
    equals a fresh compute for *real* parses, but a later test that monkeypatches a parser to fail
    on the same file must still re-parse — so we point ``$SF_CACHE_DIR`` at a per-test dir and drop
    the process-wide singleton, guaranteeing an empty cache at the start of each test."""
    import schedule_forensics.engine.cache as cache_mod

    monkeypatch.setenv("SF_CACHE_DIR", str(tmp_path / "sf-cache"))
    cache_mod._DEFAULT_CACHE = None
    # ADR-0404: AI settings persist across launches, so every `POST /settings` now writes a
    # settings file and `create_app()` with no injected state reads one. Point both at a
    # per-test dir so no test ever touches (or is polluted by) the operator's real
    # ``~/.local/state/schedule-forensics`` — same isolation contract as the cache above.
    monkeypatch.setenv("SF_SETTINGS_DIR", str(tmp_path / "sf-state"))
    # And the AI transaction log's default path (ADR-0402) shares the discipline: a gateway
    # backend a test constructs without an explicit log_path must never append to the real
    # machine-wide audit log.
    monkeypatch.setenv("SF_AI_LOG_DIR", str(tmp_path / "sf-state"))


#: The two modules that clean the process's ``PATH`` at startup and remember what it said.
_PATH_CLEANERS = ("schedule_forensics.program_lookup", "schedule_forensics.lodestar.mpp_bridge")


@pytest.fixture(autouse=True)
def _path_comes_back() -> Iterator[None]:
    """Put ``PATH`` back after each test, and forget what it said before (ADR-0561).

    ``launcher.main()`` and Marco's ``main()`` clean the process's own ``PATH`` and remember what
    was written; the suite calls both in this very process, 23 times. Left alone, the clean ``PATH``
    and the memory would reach every later test in the shard, and a test of the "Passed over"
    notice would pass or fail by the order it ran in."""
    written = os.environ.get("PATH")
    try:
        yield
    finally:
        if written is None:
            os.environ.pop("PATH", None)
        else:
            os.environ["PATH"] = written
        for name in _PATH_CLEANERS:
            if name in sys.modules:
                sys.modules[name]._path_written = None  # type: ignore[attr-defined]


@cache
def _load_golden(name: str) -> Schedule:
    return parse_mspdi(_GOLDEN_DIR / f"{name}.mspdi.xml")


@pytest.fixture(scope="session")
def golden() -> Callable[[str], Schedule]:
    """A cached loader: ``golden("Project5")`` parses each golden at most once per session."""
    return _load_golden


@pytest.fixture(scope="session")
def golden_project2() -> Schedule:
    return _load_golden("Project2")


@pytest.fixture(scope="session")
def golden_project5() -> Schedule:
    return _load_golden("Project5")


# ── route-coverage instrument (WP4, ADR-0455) — opt-in, passive, off by default ──────────────
#
# ``SF_ROUTE_COVERAGE=1`` installs ``tools/route_coverage.py``'s recorder before the first test
# and writes the report when the session ends (``route_coverage.json`` in the CWD, or the value of
# the variable when it names a ``.json`` path). Nothing is patched when the variable is absent, so
# the plain gate runs the unwrapped app. ``tools/`` is not on ``sys.path`` (only ``tests/`` is,
# through this conftest), hence the import by file path.
_ROUTE_COVERAGE_RECORDER: object | None = None


def _route_coverage_target() -> Path | None:
    value = os.environ.get("SF_ROUTE_COVERAGE", "").strip()
    if not value:
        return None
    if value.lower().endswith(".json"):
        return Path(value).expanduser()
    return Path.cwd() / "route_coverage.json"


def pytest_configure(config: pytest.Config) -> None:
    global _ROUTE_COVERAGE_RECORDER
    if _route_coverage_target() is None:
        return
    import importlib.util

    tool = Path(__file__).resolve().parents[1] / "tools" / "route_coverage.py"
    spec = importlib.util.spec_from_file_location("route_coverage", tool)
    assert spec is not None and spec.loader is not None, tool
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # dataclasses resolve annotations via sys.modules
    spec.loader.exec_module(module)
    recorder = module.Recorder()
    recorder.install()
    _ROUTE_COVERAGE_RECORDER = recorder


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    recorder = _ROUTE_COVERAGE_RECORDER
    target = _route_coverage_target()
    if recorder is None or target is None:
        return
    import json

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(recorder.report(), indent=1), encoding="utf-8")  # type: ignore[attr-defined]


def pytest_terminal_summary(terminalreporter: pytest.TerminalReporter) -> None:
    recorder = _ROUTE_COVERAGE_RECORDER
    target = _route_coverage_target()
    if recorder is None or target is None:
        return
    report = recorder.report()  # type: ignore[attr-defined]
    reached = len(report["observed"])
    terminalreporter.write_sep(
        "-",
        f"route coverage: {reached} endpoints reached across "
        f"{sum(h['n'] for h in report['observed'].values())} requests; "
        f"population {len(report['population'])}; report → {target}",
    )


@pytest.fixture
def tints_of_2_7(monkeypatch: pytest.MonkeyPatch) -> None:
    """The exporters with LODESTAR 2.7's two swimlane tints (band 7 %, name block 16 %).

    LODESTAR 2.8 made the band 16 % and the name block 28 % (the operator's report of 2026-12-21),
    which moves every PowerPoint and PDF. A test that holds an export to the bytes an EARLIER tree
    wrote asks for this fixture and keeps its old digests: it then says "the two tints and nothing
    else". It cannot see a writer that went back to 2.7's strengths: the tints as the files carry
    them are held, without this fixture, by ``tests/reports/test_onepager_band_tints.py``."""
    from schedule_forensics.reports import pdf, pptx

    for module in (pptx, pdf):
        assert (module.BAND_TINT, module.NAME_TINT) == (0.16, 0.28), module.__name__
        monkeypatch.setattr(module, "BAND_TINT", 0.07)
        monkeypatch.setattr(module, "NAME_TINT", 0.16)


#: The finished part of a bar of each swimlane colour as LODESTAR 2.5 to 2.9 painted it.
_TONES = [
    "1E3C64",
    "D99464",
    "26512C",
    "502967",
    "D1B060",
    "6DB3B3",
    "682133",
    "37461F",
    "30486B",
    "5B472E",
]


def put_back_the_tones(patch: Callable[[Any, str, Any], None]) -> None:
    """The finished part of LODESTAR 2.5 to 2.9 in the PowerPoint and the PDF: a tone of the bar's
    own colour, its mark in the bar's inside ink, under a text too, which is in that ink. 2.10
    paints one look in every swimlane (R-A196-1), which moves every slide with a finished part."""
    from schedule_forensics.reports import pdf, pptx

    def toned(module: Any, real: Callable[..., None]) -> Callable[..., None]:
        def paint(slide: Any, lay: Any, p: Any, *rest: Any) -> None:
            color = lay.lanes[p.lane].color % 10
            now = (module.DONE_PART, module.DONE_OPPOSITE)
            ink = pptx.inside_ink(lay, pptx.LANE_PALETTE[color])
            module.DONE_PART, module.DONE_OPPOSITE = _TONES[color], ink
            try:
                real(slide, lay, p, *rest)
            finally:
                module.DONE_PART, module.DONE_OPPOSITE = now

        return paint

    for module in (pptx, pdf):
        for name in ("_finished_part", "_split_bar"):
            patch(module, name, toned(module, getattr(module, name)))
        patch(module, "over_finished", lambda line, _places, _done, _ink: list(line))
        patch(module, "end_mark", lambda _lay, p, _places: pptx.finished_mark(p))
        patch(module, "DONE_PART", _TONES[0])  # the legend's key


def put_back_2_8_1(patch: Callable[[Any, str, Any], None]) -> None:
    """LODESTAR 2.8.1's order, packing and lines of a One-Pager slide, in every module that holds
    them, and its record.

    LODESTAR 2.9 orders a swimlane by FINISH, sets a flagged summary above its own tasks,
    draws one task per row (two on a long list) and rules a darker line between every two
    swimlanes, which moves every PowerPoint, PDF and layout; it draws a split task in its pieces,
    and shades one whose work stopped before its done point, which 2.8.1 left unshaded; and a
    schedule's record says where the work of a split task stopped, which flagged summary a task
    stands under and which tasks' work could not be read. A test that holds a slide to the bytes an
    EARLIER tree wrote uses this and keeps its old digest: it then says "these changes and nothing
    else". ``patch`` is ``MonkeyPatch.setattr`` (:func:`as_2_8_1`, :func:`old_rules`),
    or ``setattr`` in a script that draws nothing else.

    It cannot see a program that went back to the old rules, so nothing but a byte pin may use it,
    and each name it puts back has a partner test WITHOUT it (``tests/reports/
    test_onepager_waterfall.py`` for the order and the packing, ``test_onepager_lane_dividers.py``
    and ``test_onepager_lane_grounds.py`` for the lines, ``test_onepager_splits.py`` for the pieces
    and their shading, ``test_lodestar_record_pieces.py`` for the record, and
    ``test_onepager_percent.py`` for the % complete after a name, which LODESTAR 2.10 adds, and
    ``tests/lodestar/test_lodestar_look_exports.py`` for the finished part's one look:
    :func:`put_back_the_tones`), and ``tests/lodestar/test_lodestar_summary_black.py`` for a
    summary's finished part and the legend's words (3.1.0).
    A session that already holds a deck
    the current rules drew is refused, never silently compared."""
    import math

    from schedule_forensics.reports import onepager as op
    from schedule_forensics.reports import (
        onepager_compare,
        onepager_splits,
        pdf,
        pptx,
        session_payload,
    )
    from schedule_forensics.web import lodestar_schedule
    from schedule_forensics.web import onepager as page  # noqa: F401
    from schedule_forensics.web import onepager_common as common
    from schedule_forensics.web import onepager_compare as page_compare  # noqa: F401

    def by_start(members: Any, turns: Any, _over: Any) -> list[int]:
        return sorted(members, key=lambda i: turns[i])  # (start, finish, side, row)

    def first_fit(
        row_end: list[float],
        label_rows: set[int],
        spot: Any,
        label_pt: float,
        row_h: float,
        *_: Any,
    ) -> int:
        """``take_row`` as 2.8.1 shipped it, line for line."""
        span = op.rows_below(len(spot.lines), label_pt, row_h) if spot.below is not None else 0
        row = 0
        while True:
            if row >= len(row_end) or (row not in label_rows and row_end[row] + 4 <= spot.ext0):
                below = spot.below
                if below is None or all(
                    row + j >= len(row_end)
                    or (row + j in label_rows and row_end[row + j] + 4 <= below[0])
                    for j in range(1, span + 1)
                ):
                    break
            row += 1
        while len(row_end) < row + span + 1:
            row_end.append(-math.inf)
        row_end[row] = spot.ext1
        if spot.below is not None:
            for j in range(1, span + 1):
                row_end[row + j] = spot.below[1]
                label_rows.add(row + j)
        return row

    now = common.cached_layout
    drawn: list[Any] = []  # the slides drawn under the old rules, held so an id is never reused

    def cached(st: Any, slot: str, key: object, compute: Callable[[], Any]) -> Any:
        held = (getattr(st, "onepager_cache", None) or {}).get(slot)
        if held is not None and not any(held[1] is one for one in drawn):
            raise AssertionError(
                f"the session already holds a slide the current rules drew ({slot}): give the old "
                "rules a session of their own"
            )
        drawn.append(now(st, slot, key, compute))
        return drawn[-1]

    def under_white(lanes: Any) -> list[tuple[int, float]]:
        """``lane_dividers`` as 2.8.1 shipped it: White over White, and a White last."""
        return [
            (i, ln.y1 + op.LANE_GAP / 2)
            for i, ln in enumerate(lanes)
            if ln.ground == "White" and (i + 1 == len(lanes) or lanes[i + 1].ground == "White")
        ]

    plain = op.plain_lanes

    def unsaid(as_json: dict[str, Any]) -> dict[str, Any]:
        """2.8.1's painters worked the lines out: its layout JSON did not say them."""
        return {k: v for k, v in plain(as_json).items() if k not in op.ADDED_2_9_SLIDE}

    shaded_now = lodestar_schedule._done_part

    def unshaded_past_a_stop(task: Any, _through: Any = "") -> float | None:
        """``_done_part`` as 2.8.1 shipped it: none where work stopped before the done point, and
        none of a summary (it has one since 3.1.0: ADR-0598)."""
        part = None if task.summary else shaded_now(task)
        if part is None or not task.segments:
            return part
        done = onepager_splits.done_day(part, task.start.date(), task.finish.date())
        stopped = any(end.date().toordinal() < done for _start, end in task.segments[:-1])
        return None if stopped else part

    old = {
        "stretches": lambda _pieces, _window=None: (),  # no stop shows: every bar is solid
        "waterfall": by_start,
        "take_row": first_fit,
        "cached_layout": cached,
        "lane_dividers": under_white,
        "plain_lanes": unsaid,
        "LANE_DIVIDER": "C9D1DC",
    }
    for name, was in old.items():
        homes = {"cached_layout": common, "LANE_DIVIDER": pptx, "stretches": onepager_splits}
        home = homes.get(name, op)
        current = getattr(home, name)
        holders = [
            m
            for at, m in sorted(sys.modules.items())
            if at.startswith("schedule_forensics.") and getattr(m, name, None) is current
        ]
        assert len(holders) >= 2, (name, [m.__name__ for m in holders])
        for module in holders:
            patch(module, name, was)
    patch(op, "SHARE_MOST", 1)  # the old packing has no choice to make
    # the PDF's attachment said the older name until ADR-0597 (its FILE name still does)
    patch(pdf, "ATTACHMENT_DESC", pdf.ATTACHMENT_DESC.replace("Marco", "LODESTAR"))
    patch(op, "PERCENT_NUMBERS", False)  # LODESTAR 2.10's % complete after a name (R-A195-23)
    for module in (op, onepager_compare):  # the legend's words to 3.0.0 (ADR-0598)
        patch(module, "PROGRESS_LEGEND", "Shaded: work done through the Stop date")
    put_back_the_tones(patch)
    patch(lodestar_schedule, "_done_part", unshaded_past_a_stop)
    why_now = lodestar_schedule.unshaded_why  # to 3.0.0 no page said why a summary is not shaded
    patch(
        lodestar_schedule,
        "unshaded_why",
        lambda task, through="": "" if task.summary else why_now(task, through),
    )
    patch(lodestar_schedule, "_piece_over", lambda _task, _stop: None)  # by whole days alone
    # ...and the record's three keys, which the one module that writes a record asks for by name
    for name in ("_pieces_record", "_parents_record", "_unread_record"):
        assert callable(getattr(session_payload, name))
        patch(session_payload, name, lambda _doc: [])


#: Every test file stands under this folder.
_TESTS = Path(__file__).resolve().parent


def forget_test_caches() -> int:
    """Empty every ``functools`` cache a loaded test module holds, and say how many there were.

    A test module keeps what it builds (``@cache``): documents, slides, whole decks. What it kept
    while :func:`old_rules` was on would be read by a later test as today's — in CI ten tests of
    ``test_onepager_progress_exports.py`` read a schedule with no split task shaded, because another
    module had built it under the old rules (run on 158f1101, shard 4 of 6; each passed alone). And
    what it kept BEFORE would hand a pin of the old rules today's slide."""
    held = {
        id(value): value
        for module in list(sys.modules.values())
        if (at := getattr(module, "__file__", None)) and _TESTS in Path(at).parents
        for value in list(vars(module).values())
        if callable(getattr(value, "cache_clear", None))
    }
    for value in held.values():
        value.cache_clear()
    return len(held)


@contextmanager
def _under_2_8_1() -> Iterator[pytest.MonkeyPatch]:
    """:func:`put_back_2_8_1` while the block runs. The test modules' caches are emptied as it
    begins and again when it is over (:func:`forget_test_caches`)."""
    forget_test_caches()
    try:
        with pytest.MonkeyPatch.context() as patched:
            put_back_2_8_1(patched.setattr)
            yield patched
    finally:
        forget_test_caches()


@pytest.fixture(scope="session")
def old_rules() -> Callable[[], AbstractContextManager[pytest.MonkeyPatch]]:
    """``with old_rules():`` — :func:`put_back_2_8_1` for a part of a test (this module cannot be
    imported by name: ``tests/lodestar`` has a ``conftest`` too)."""
    return _under_2_8_1


@pytest.fixture
def as_2_8_1() -> Iterator[None]:
    """:func:`put_back_2_8_1` for one test — for byte pins only."""
    with _under_2_8_1():
        yield


@pytest.fixture
def two_per_row(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every deck and every slide packed two items to a row, whatever it gains.

    A small, readable hand-made slide keeps one task per row since LODESTAR 2.9, so it can no longer
    show what may stand BESIDE what on a row. A test of that uses this; WHEN a deck takes two a row
    is held without it (``tests/reports/test_onepager_waterfall.py``)."""
    from schedule_forensics.reports import onepager as op
    from schedule_forensics.reports import onepager_compare as oc

    def deck(engine: Any) -> Any:
        return op._plan(engine.at(op.SHARE_MOST)).draw()

    def slide(engine: Any) -> Any:
        return engine.at(op.SHARE_MOST)

    for module in (op, oc):
        monkeypatch.setattr(module, "paginate", deck)
        monkeypatch.setattr(module, "one_slide", slide)
