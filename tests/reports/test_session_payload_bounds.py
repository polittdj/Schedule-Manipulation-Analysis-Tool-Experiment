"""A record's JSON is bounded before any parser recurses, and its rows are rows of a sheet (R-110
D1 / D2 / H1, ATTACK-R A-1 / A-3; lead ruling R-177).

* **D1 / D2 — one nesting bound** (:data:`session_payload.MAX_JSON_DEPTH`, 64; a real record nests
  seven deep): :func:`session_payload.json_too_deep` counts arrays and objects by a flat scan, so
  Python 3.10 (whose parser raises past about 1,000 levels) and 3.13 (about 10,000) give ONE
  answer (MEASURED deepest nesting ``json.loads`` reads: 3.13 9,998; 3.12 9,997; 3.11 and 3.10
  about 1,000 — 993 to 995 at a script's top level, 972 or 973 from 20 frames deeper: it moves
  with the caller's stack; R12-V1, R12-V2 and R12-FIX4, on their machines' interpreters). W13
  here pins its edges and that the WHOLE text is read; the doors (a record, an alt text, a PDF
  attachment, a studio call) are run on both interpreters by
  ``tests/lodestar/test_lodestar_py310.py``.
* **A-1 — the scan is linear** (W15a): v1's string token, its closing quote required, re-scanned
  an unterminated run of escaped quotes from every quote — 32,001 characters took 3.4 s and a
  200 KB record held the session lock past any answer.
* **F-MEM — the scan is flat in memory** (W15m; R-190): the string token's unbounded escape
  repeat kept one ``re`` frame per escape — 1 MiB of escape pairs cost 79 MB on 3.13 and 100 MB
  on 3.10 inside the scan; a match now takes at most ``_ESCAPES_PER_MATCH`` escapes and a longer
  string is taken on match by match, its end where it was (a character-by-character oracle).
* **H1 + A-3 — rows of a sheet** (W16, W16b): a row numbered outside 1 .. 1,048,576 (or
  ``true``), a row wider than 16,384 cells, or a sheet (last row x widest, at least five) over
  20,000,000 cells — the workbook door's own numbers — is refused by name; the restore door's
  run (a real deck, then the workbook export) is ``test_lodestar_restore_api.py``'s W15.

Every expected sentence is typed here, never read off the module (default words, the operator's
to change). Seen red on f197e16 (no bound: every refusal here was PARSED) and on each mutant of
DESIGN-R-v2 §5-§6 run in a copy (D-M4, D-M5, D-M7, H-M2, H-M3, H-M4, H-M5): see the notes.
"""

from __future__ import annotations

import json
import random
import subprocess
import sys
import time
from typing import Any

import pytest

from schedule_forensics.reports import session_payload as spl

TOO_DEEP = "the record is nested deeper than any LODESTAR record"
NUMBERED_OUTSIDE = "the record's list rows are numbered outside a sheet's rows"
WIDER = "the record's list rows are wider than a sheet"
LARGER = "the record's list rows make a larger sheet than LODESTAR reads"


def _record(rows: list[list[Any]], **more: Any) -> bytes:
    """A minimal record the shape check reads: one list slot holding ``rows``."""
    rec = {"format": 1, "page": "timeline", "lists": {"list": {"rows": rows}}, **more}
    return json.dumps({"lodestar": rec}).encode()


def _nested(n: int) -> str:
    return "[" * n + "]" * n


# ── D1 / D2: the bound's edges (W13) ──────────────────────────────────────────────────────────


def test_w13_the_bound_is_64_levels_counted_without_a_parser() -> None:
    assert spl.MAX_JSON_DEPTH == 64
    assert not spl.json_too_deep(_nested(64))
    assert spl.json_too_deep(_nested(65))
    assert not spl.json_too_deep('{"a": ' * 63 + "1" + "}" * 63 + "")
    # a bracket inside a string is not counted; an escaped quote does not end the string
    inside = '["' + "[" * 500 + '", "\\"' + "{" * 500 + '"]'
    assert json.loads(inside) and not spl.json_too_deep(inside)
    assert spl.json_too_deep('["\\"", ' + _nested(65) + "]")
    # a backslash before the closing quote is an escaped backslash: the string ends there
    assert spl.json_too_deep('["a\\\\", ' + _nested(65) + "]")
    # brackets closed before they open count downwards: no text that starts so is JSON, and the
    # parser refuses it at its first character — before it recurses at all
    assert not spl.json_too_deep("]" * 100 + _nested(65))
    with pytest.raises(spl.PayloadError, match=r"^the record is not JSON$"):
        spl.parse_payload(("]" * 100 + _nested(65)).encode())


def test_w13_a_record_one_level_too_deep_is_refused_by_name_and_one_level_less_is_not() -> None:
    """The record's own six levels (root, the record, lists, the slot, rows, a row) plus a value:
    the bound counts the WHOLE text: ``{"lodestar": {"deep": X}}`` is two levels and X."""
    rows = [[1, ["Swimlane Name", "Task", "Start", "Finish", "Complete"]]]
    fits = json.loads(_record(rows))
    fits["lodestar"]["deep"] = json.loads(_nested(64 - 2))
    over = json.loads(_record(rows))
    over["lodestar"]["deep"] = json.loads(_nested(64 - 1))
    assert spl.parse_payload(json.dumps(fits).encode())["lodestar"]["deep"]
    with pytest.raises(spl.PayloadError) as refused:
        spl.parse_payload(json.dumps(over).encode())
    assert str(refused.value) == TOO_DEEP


def test_w13_one_answer_whatever_the_interpreters_recursion_limit() -> None:
    """The bound is judged before the parser: with the recursion limit lowered past a 1,100-deep
    record the answer is the SAME sentence — never "not JSON".

    Where this emulation of "a 3.10-like parser" BITES (MEASURED by R12-V1, limit 400, a 1,100-deep
    text): on 3.11 alone — its ``json.loads`` raises ``RecursionError`` there. On 3.12 and 3.13 the
    C scanner has its own limit and ignores ``sys.setrecursionlimit``, so on those this is the
    plain refusal test, and a check moved AFTER the parser would pass it; the rest is held by
    ``tests/lodestar/test_lodestar_py310.py``'s W10 (the real 3.10 run of the archive)."""
    text = _record([[1, ["a"]]], deep=None).replace(
        b'"deep": null', b'"deep": ' + _nested(1100).encode()
    )
    with pytest.raises(spl.PayloadError) as here:
        spl.parse_payload(text)
    limit = sys.getrecursionlimit()
    sys.setrecursionlimit(400)
    try:
        with pytest.raises(spl.PayloadError) as low:
            spl.parse_payload(text)
    finally:
        sys.setrecursionlimit(limit)
    assert str(here.value) == str(low.value) == TOO_DEEP


def _depth(obj: object) -> int:
    if isinstance(obj, dict):
        return 1 + max((_depth(v) for v in obj.values()), default=0)
    if isinstance(obj, list):
        return 1 + max((_depth(v) for v in obj), default=0)
    return 0


def _random_json(rng: random.Random, depth: int) -> object:
    if depth <= 0 or rng.random() < 0.3:
        return rng.choice([1, -2.5e10, "a[b]{c}", 'q"uo\\te', "", True, None, "\\", "]]]", "{{["])
    if rng.random() < 0.5:
        return [_random_json(rng, depth - 1) for _ in range(rng.randint(0, 3))]
    return {f"k{i}[": _random_json(rng, depth - 1) for i in range(rng.randint(0, 3))}


def test_w13_the_scan_agrees_with_a_parser_on_well_formed_json() -> None:
    """An INDEPENDENT oracle: the parser itself, its recursion limit raised, then the parsed
    object's depth — on 600 random documents, every third carrying a chain 55 to 75 deep."""
    limit = sys.getrecursionlimit()
    sys.setrecursionlimit(max(limit, 20_000))
    try:
        rng = random.Random(20261217)
        sides = set()
        for i in range(600):
            obj = _random_json(rng, rng.randint(1, 80))
            if i % 3 == 0:
                k = rng.randint(55, 75)
                obj = {"a": json.loads(_nested(k)), "b": obj}
            text = json.dumps(obj, indent=rng.choice([None, 1]))
            oracle = _depth(json.loads(text)) > spl.MAX_JSON_DEPTH
            sides.add(oracle)
            assert spl.json_too_deep(text) == oracle, text[:200]
        assert sides == {True, False}
    finally:
        sys.setrecursionlimit(limit)


@pytest.mark.parametrize("before", [100_000, 2**20 + 1], ids=["after 100 KB", "after 1 MiB"])
@pytest.mark.parametrize("pad", ["x", '\\"'], ids=["letters", "escaped quotes"])
def test_w13_the_scan_reads_the_whole_text_a_deep_value_after_a_long_string_is_counted(
    before: int, pad: str
) -> None:
    """R12-V2 T-B (R-189): nothing held the scan to the WHOLE text — a scan cut to the first
    64 KiB (D14b) or 1 MiB (D14) passed every test, and under D14b a 1,100-deep value after
    100 KB was PARSED on 3.13 and "not JSON" on 3.10 (R-110 D1 back). The value here sits after a
    string ``before`` characters long, of letters or of escaped quotes."""
    text = '{"pad": "' + pad * (before // len(pad)) + '", "deep": ' + _nested(65) + "}"
    assert len(text) > before
    assert spl.json_too_deep(text)
    with pytest.raises(spl.PayloadError) as refused:
        spl.parse_payload(text.encode())
    assert str(refused.value) == TOO_DEEP
    # one level less, the same place: read
    fits = text.replace(_nested(65), _nested(64 - 1))
    assert not spl.json_too_deep(fits)


# ── R-190 (R12-V2 F-MEM): the scan is flat in memory (W15m) ───────────────────────────────────


@pytest.mark.parametrize(
    "unit",
    ["\\\\", '\\"', "\\n", "\\u0022"],
    ids=["escaped backslashes", "escaped quotes", "escaped newlines", "u-escapes"],
)
def test_w15m_a_1_mib_string_of_escapes_is_scanned_in_flat_memory(unit: str) -> None:
    """R12-V2 F-MEM (R-190): the string token's repeat kept one ``re`` frame per ESCAPE until its
    match ended — a valid JSON string of 1 MiB of escape pairs took 79 MB (tracemalloc) on 3.13
    and 100 MB on 3.10 inside the scan, and the restore door's peak went from about 0.1 GB to 2 GB
    for a 32 KB PDF (R12-RV3's door run, before R12-FIX4: 2,069 MB, then 121 MB; the probe was a
    scratch script and is not kept, so those two door figures are testimony here — the scan's own
    figures are what this test measures). Now one match takes at most ``_ESCAPES_PER_MATCH``
    escapes (measured 36 KB on 3.13, 47 KB on 3.10): the bound below is 256 KiB, a quarter of the
    text, and constant — never a cost per escape."""
    import tracemalloc

    text = '{"lodestar": {"x": "' + unit * (2**20 // len(unit)) + '"}}'
    assert isinstance(json.loads(text), dict)  # a VALID JSON string
    tracemalloc.start()
    try:
        assert not spl.json_too_deep(text)
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    assert peak < 256 * 1024, f"the scan held {peak:,} bytes for a 1 MiB string of escapes"


@pytest.mark.parametrize("count", [255, 256, 257, 511, 512, 513, 1_000])
@pytest.mark.parametrize("unit", ["\\\\", '\\"', "\\n"], ids=["backslashes", "quotes", "newlines"])
def test_w15m_a_string_ends_where_it_ends_whatever_its_escapes_count(count: int, unit: str) -> None:
    """Past ``_ESCAPES_PER_MATCH`` escapes a string is taken on by further matches (R-190): it
    still ends at its first unescaped quote — brackets inside it are never counted, a deep value
    after it always is — and a backslash before a newline still ends it (the old token's ``.``
    matches no newline: a JSON string holds no raw newline, so the text is not JSON). The counts
    straddle the bound and its double (:func:`test_w15m_the_counts_above_straddle_the_bound`);
    the same assertions held on T's unbounded token before R-190."""
    inside = '["' + unit * count + "[{" * 40 + '"]'
    assert json.loads(inside) and not spl.json_too_deep(inside)
    after = '["' + unit * count + '", ' + _nested(65) + "]"
    assert json.loads(after) and spl.json_too_deep(after)
    assert not spl.json_too_deep(after.replace(_nested(65), _nested(63)))
    # a backslash before a newline after ``count`` escapes: the string ends; what follows counts
    assert spl.json_too_deep('"' + unit * count + "\\\n" + "[" * 65)
    assert not spl.json_too_deep('"' + unit * count + "\\\n" + "[" * 64)
    # a lone backslash at the very end: the string runs to the end, nothing after it counts
    assert not spl.json_too_deep('["' + unit * count + "\\")


def test_w15m_the_counts_above_straddle_the_bound() -> None:
    """The pin the test above leans on: a match takes 256 escapes at most, so 255 / 256 / 257
    and 511 / 512 / 513 escapes are one match, one match and its rest, two rests."""
    assert spl._ESCAPES_PER_MATCH == 256


def test_w15m_the_rest_of_a_string_is_taken_in_chunks_of_the_bound(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """R12-RV3 TEETH-1 (R-192): nothing held the chunk size of :data:`_JSON_STRING_REST` — built
    with ``{1,1}`` (one escape per match, A14) the scan stayed flat in memory and correct on every
    text and passed all 68 tests, but cost 7.6 times as long on 8 MiB of escapes (0.131 -> 0.990
    s). The pass counts the REST pattern's matches on ONE string of 4,096 escapes: the first match
    of ``_JSON_TOKEN`` takes 256, the rest 3,840 more — at most 15 matches of 256, never 3,840 of
    one."""
    calls = 0
    real = spl._JSON_STRING_REST

    class Counting:
        def match(self, text: str, pos: int) -> Any:
            nonlocal calls
            calls += 1
            return real.match(text, pos)

    monkeypatch.setattr(spl, "_JSON_STRING_REST", Counting())
    text = '"' + "\\\\" * 4_096 + '"'
    assert json.loads(text) == "\\" * 4_096
    assert not spl.json_too_deep(text)
    assert 1 <= calls <= 4_096 // spl._ESCAPES_PER_MATCH, f"{calls} rest matches for 4,096 escapes"


def test_w15m_a_scan_that_never_ends_is_a_named_failure_not_a_hang() -> None:
    """R12-RV3 NOTE-5 (R-192): the suite has no per-test timeout, so a scan that never ends (A15:
    ``finditer(text)`` for ``finditer(text, pos)`` — every string past the bound sent the scan back
    to the start of the text) was caught only as a hang that CI would cut at its job limit. The
    scan of a string of 600 escapes (past the bound, so the rest of it is taken on) and of a deep
    text runs in a CHILD process under a 30 s limit — a hang is this test's name, and the child
    imports the module this test imports (its path is compared)."""
    code = (
        "import json, sys\n"
        "sys.path[:0] = json.loads(sys.argv[1])\n"
        "from schedule_forensics.reports import session_payload as spl\n"
        "print(spl.__file__)\n"
        "print(spl.json_too_deep('[\"' + '\\\\\\\\' * 600 + '\"]'),"
        " spl.json_too_deep('\"' + '\\\\\\\\' * 600 + '\", ' + '[' * 65))\n"
    )
    try:
        done = subprocess.run(
            [sys.executable, "-I", "-c", code, json.dumps(sys.path)],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
    except subprocess.TimeoutExpired:
        pytest.fail("the scan did not end within 30 s")
    assert done.returncode == 0, done.stderr[-300:]
    path, answers = done.stdout.splitlines()
    assert path == spl.__file__, ("the child imported another copy", path, spl.__file__)
    assert answers == "False True"


def _char_by_char(text: str, limit: int) -> bool:
    """An INDEPENDENT oracle: the scan's rule written one character at a time — in a string, a
    backslash takes the next character with it unless that is a newline or there is none (then
    the string ends there), and a quote ends it; outside, only quotes and brackets matter."""
    depth = 0
    i, n = 0, len(text)
    inside = False
    while i < n:
        ch = text[i]
        if inside:
            if ch == "\\":
                if i + 1 < n and text[i + 1] != "\n":
                    i += 2
                    continue
                inside = False
            elif ch == '"':
                inside = False
        elif ch == '"':
            inside = True
        elif ch in "[{":
            depth += 1
            if depth > limit:
                return True
        elif ch in "]}":
            depth -= 1
        i += 1
    return False


def test_w15m_the_scan_agrees_with_a_character_by_character_oracle_past_the_bound() -> None:
    """600 texts, JSON or damaged, whose strings carry 200 to 1,100 escapes (the bound's
    neighbourhood, where a string is taken on match by match): the scan == the oracle, both
    answers seen."""
    rng = random.Random(20261218)
    pieces = ["\\\\", '\\"', "\\n", "\\u0022", "\\", '"', "[", "]", "{", "}", "\n", "a", ", "]
    sides = set()
    for _ in range(600):
        parts = []
        for _ in range(rng.randint(1, 6)):
            if rng.random() < 0.5:
                unit = rng.choice(["\\\\", '\\"', "\\n", "\\u0022"])
                parts.append('"' + unit * rng.randint(200, 1_100))
            parts.append("".join(rng.choice(pieces) for _ in range(rng.randint(0, 40))))
            if rng.random() < 0.4:
                parts.append("[" * rng.randint(0, 70))
        text = "".join(parts)
        for limit in (1, 8, 64):
            want = _char_by_char(text, limit)
            sides.add(want)
            assert spl.json_too_deep(text, limit) == want, (limit, text[:120])
    assert sides == {True, False}


# ── A-1: the scan is linear (W15a) ────────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    "text",
    [
        '{"lodestar":{"x":"' + '\\"' * 100_000,  # 200 KB: v1 held the lock past any answer
        '"' * 200_000,
        '"a\\\n' * 50_000,
    ],
    ids=["unterminated escaped quotes", "quotes only", "a backslash before each newline"],
)
def test_w15a_the_scan_of_a_200_kb_text_answers_within_two_seconds(text: str) -> None:
    started = time.monotonic()
    spl.json_too_deep(text)
    assert time.monotonic() - started < 2.0
    with pytest.raises(spl.PayloadError) as refused:
        spl.parse_payload(text.encode())
    assert str(refused.value) == "the record is not JSON"
    assert time.monotonic() - started < 2.0


# ── H1 + A-3: rows of a sheet (W16, W16b) ──────────────────────────────────────────────────────


@pytest.mark.parametrize(
    "number",
    [1_048_577, 0, -1, True, False, 10**400],
    ids=["past Excel's last row", "0", "-1", "true", "false", "10**400"],
)
def test_w16_a_row_numbered_outside_a_sheet_is_refused_by_name(number: object) -> None:
    rows = [[1, ["Swimlane Name", "Task"]], [number, ["Alpha", "Build"]]]
    with pytest.raises(spl.PayloadError) as refused:
        spl.parse_payload(_record(rows))
    assert str(refused.value) == NUMBERED_OUTSIDE


def test_w16_the_edges_excel_s_first_and_last_rows_are_read() -> None:
    for number in (1, 2, 1_048_576):
        rows = [[1, ["Swimlane Name", "Task"]], [number, ["Alpha", "Build"]]]
        assert spl.parse_payload(_record(rows))["lodestar"]["lists"]["list"]["rows"][1][0] == number
    # the risk register's rows are held to the same rule, by its own name
    risks = {"rows": [[1, ["Swimlane"]], [1_048_577, ["Alpha"]]]}
    with pytest.raises(spl.PayloadError) as refused:
        spl.parse_payload(_record([[1, ["a"]]], risks=risks))
    assert str(refused.value) == "the record's risks rows are numbered outside a sheet's rows"


@pytest.mark.parametrize(
    ("rows", "sentence"),
    [
        ([[1, ["a"] * 16_385]], WIDER),
        ([[1, ["a"] * 20], [1_048_576, ["b"]]], LARGER),  # 20,971,520 cells
        ([[1, ["a"] * 16_379], [1_222, ["b"]]], LARGER),  # 20,015,138
        ([[1, ["a"] * 20], [1_000_001, ["b"]]], LARGER),  # 20,000,020: one row past
        # R12-V2 T-D (R-189): one CELL past the budget — the nearest case above was 20 cells
        # past, so a budget of 20,000,001 (H12e) passed every test
        ([[1, ["a"] * 21], [952_381, ["b"]]], LARGER),  # 21 x 952,381 = 20,000,001
        # R12-FIX1 T1 (R-184): the two shapes that separate "the widest row" from "the first
        # row's width" and "the largest row number" from "the last row's number"
        ([[1, ["h"] * 5], [2, ["a"] * 300], [100_000, ["b"]]], LARGER),  # wide row SECOND
        ([[1_048_576, ["b"]], [1, ["a"] * 20]], LARGER),  # the largest row number FIRST
    ],
    ids=[
        "16,385 wide",
        "20 x 1,048,576",
        "16,379 x 1,222",
        "20 x 1,000,001",
        "21 x 952,381",
        "the wide row second",
        "the largest row number first",
    ],
)
def test_w16b_a_row_wider_than_a_sheet_or_a_sheet_over_the_budget_is_refused(
    rows: list[list[Any]], sentence: str
) -> None:
    started = time.monotonic()
    with pytest.raises(spl.PayloadError) as refused:
        spl.parse_payload(_record(rows))
    assert str(refused.value) == sentence
    assert time.monotonic() - started < 5.0  # judged, never built


@pytest.mark.parametrize(
    "rows",
    [
        [[1, ["a"] * 16_384]],
        [[1, ["a"] * 19], [1_048_576, ["b"]]],  # 19,922,944
        [[1, ["a"] * 16_379], [1_221, ["b"]]],  # 19,998,759
        [[1, ["a"] * 20], [1_000_000, ["b"]]],  # 20,000,000 exactly: AT the budget
    ],
    ids=["16,384 wide", "19 x 1,048,576", "16,379 x 1,221", "20 x 1,000,000"],
)
def test_w16b_the_edges_inside_the_budget_are_read(rows: list[list[Any]]) -> None:
    assert spl.parse_payload(_record(rows))["lodestar"]["lists"]["list"]["rows"] == rows


# ── R12-FIX1 T2 (R-184): the risk register's width and grid refusals, by its own name ──────────


@pytest.mark.parametrize(
    ("rows", "sentence"),
    [
        ([[1, ["a"] * 16_385]], "the record's risks rows are wider than a sheet"),
        (
            [[1, ["a"] * 20], [1_048_576, ["b"]]],
            "the record's risks rows make a larger sheet than LODESTAR reads",
        ),
    ],
    ids=["16,385 wide", "20 x 1,048,576"],
)
def test_w16b_the_risk_register_s_width_and_grid_are_refused_by_its_own_name(
    rows: list[list[Any]], sentence: str
) -> None:
    with pytest.raises(spl.PayloadError) as refused:
        spl.parse_payload(_record([[1, ["a"]]], risks={"rows": rows}))
    assert str(refused.value) == sentence


#: (rows, the sentence's tail after "the record's <slot> ") — the three refusals of a row set
_ROW_REFUSALS = {
    "numbered outside": (
        [[1, ["a"]], [1_048_577, ["b"]]],
        "rows are numbered outside a sheet's rows",
    ),
    "wider": ([[1, ["a"] * 16_385]], "rows are wider than a sheet"),
    "larger": (
        [[1, ["a"] * 21], [952_381, ["b"]]],
        "rows make a larger sheet than LODESTAR reads",
    ),
}


@pytest.mark.parametrize("refusal", list(_ROW_REFUSALS))
@pytest.mark.parametrize("slot", ["list", "prior", "current"])
def test_t_a_every_list_slot_s_rows_are_held_to_a_sheet_by_the_slot_s_own_name(
    slot: str, refusal: str
) -> None:
    """R12-V2 T-A (R-189): only the ``list`` slot's rows had a witness — a ``_check_rows`` run for
    that slot alone (H13c) passed the whole record set, and a Compare deck whose prior row was
    numbered 10**400 restored and then held the one lock past any answer (R-110 H1 itself). Each
    Compare slot is checked here beside a well-formed other slot, before and after it."""
    rows, tail = _ROW_REFUSALS[refusal]
    good = [[1, ["Swimlane Name", "Task"]], [2, ["Alpha", "Build"]]]
    other = {"list": None, "prior": "current", "current": "prior"}[slot]
    for lists in ({slot: {"rows": rows}}, {slot: {"rows": rows}, other: {"rows": good}}):
        if None in lists:
            continue
        for order in (lists, dict(reversed(list(lists.items())))):
            page = "timeline" if slot == "list" else "compare"
            data = json.dumps({"lodestar": {"format": 1, "page": page, "lists": order}}).encode()
            with pytest.raises(spl.PayloadError) as refused:
                spl.parse_payload(data)
            assert str(refused.value) == f"the record's {slot} {tail}"


def test_n4_the_restore_workbook_s_widest_sheet_stays_under_the_grid_budget() -> None:
    """R12-FIX1 N4 (R-184); its first words over-said (R12-RV1 F2) until R12-FIX2 F1 (R-185)
    bounded the row a workbook counts on. What holds now: the Excel carrier's record does not pass
    ``_check_rows``; instead the workbook reader refuses every row past Excel's last row
    (``LAST_ROW``), whether ``r=`` names it or it is counted on with no ``r=``
    (``test_xlsx_read_numbered.py``'s F1 test), takes rows in strictly ascending order, and reads a
    restore sheet only ``RESTORE_COLUMNS`` wide. So the sheet the workbook export builds from one
    of the record's row sets (``_rows_table``: rows 1 to the last, each padded to the widest, at
    least five) is at most max(5, RESTORE_COLUMNS) x LAST_ROW = 13,631,488 cells — under
    MAX_PADDED_CELLS, by arithmetic. Per row set: a Compare record carries three (R-184 N3,
    accepted and disclosed). A wider restore sheet would reopen A-3 (a grid built past the
    budget) in silence; this is the pin."""
    from schedule_forensics.reports.xlsx_read import LAST_ROW, MAX_PADDED_CELLS
    from schedule_forensics.web.onepager_actions import RESTORE_COLUMNS

    assert RESTORE_COLUMNS * LAST_ROW <= MAX_PADDED_CELLS, (RESTORE_COLUMNS, MAX_PADDED_CELLS)
    # R12-FIX2 (R-185): the export pads every row to at least five, so the arithmetic is this
    assert max(5, RESTORE_COLUMNS) * LAST_ROW <= MAX_PADDED_CELLS
