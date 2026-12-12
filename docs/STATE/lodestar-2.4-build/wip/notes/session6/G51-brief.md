# Brief G51 — task 0, the project summary, is left out by `select()` (ruling 13)

Read /tmp/claude-0/s/860729141718/scratchpad/build/COMMON-S6.md FIRST, then
docs/STATE/lodestar-2.4-build/wip/notes/session5/PLAN-COMMON.md, then in the MAIN tree's
docs/STATE/lodestar-2.4-build/CONTRACT.md: the new section "The operator's rulings of 2026-12-04" (rulings 12-14,
verbatim), G51, G35 (left-out tasks leave by count and Unique ID only; the Title never enters a document, record,
sentence or export), G28, G29; then STAGE-RULES.md and the finished stages' notes B1.md (select()'s structured
`left_out` and its kinds) and B2.md (the derivation, its test population: `std:Active` as the flag draws task 0 in 9 of
the 29 MSPDI fixtures) under docs/STATE/lodestar-2.4-build/wip/notes/session5/. All of it is testimony.

YOUR WORKTREE: /tmp/claude-0/s/860729141718/scratchpad/wt/G51 (detached at bc5728d4). It runs BESIDE B6 (wt/B6) and B8
(wt/B8). Notes: /tmp/claude-0/s/860729141718/scratchpad/build/G51.md. Scratch: /tmp/claude-0/s/860729141718/scratchpad/build/G51/.

## The ruling, and what to build
Operator, 2026-12-04: "G51 — (a), leave task 0 out". G51's option (a): "Left out by `select()` under a reason of its
own, named on the page only — the safe default for Law 1". So: a FLAGGED project summary task is never drawn; it is
listed in `Selection.left_out` under a NEW kind of its own (not reused from another kind); the Title it carries as its
name never enters the document, the slide, a sentence, the record or an export. An UNFLAGGED task 0 is not selected
today and stays as it is (verify what "left out" means for an unflagged task before you decide).

QC-3 first — re-check each premise on the pristine tree and write the answers in your notes before the first edit:
1. Where `select()` (src/schedule_forensics/reports/schedule_read.py, ~:1605) builds `left_out`, what the kinds are,
   and every consumer of a kind (grep the whole src/ and tests/): which turns a kind into words on the PAGE, which into
   an EXPORT (G35: count and Unique ID), which into the record. "Named on the page only" — establish from G35 and the
   consumers what that means here (the REASON named on the page; the exports treating it as any left-out task, by count
   and Unique ID) and write your reading down; if the text does not settle it, mark it UNVERIFIED and build the reading
   that sends LESS off the machine.
2. How stage A's reader and the product's importer identify the project summary (G51 says `uid == 0`, a summary). Use
   the ONE predicate the code already has — never a second rule (never the name, never "name == Title").
3. Measure the population BEFORE the change, with B2's flag (`std:Active`) and any other flag field the fixtures carry:
   every tracked MSPDI the reader reads (the 29 under tests/fixtures and the 14 under 00_REFERENCE_INTAKE/; recount
   them). For each: is task 0 present, flagged, a summary, drawn; its name == the file's Title? Keep the probe in your
   scratch dir and its table in your notes.

## Files you OWN
- src/schedule_forensics/reports/schedule_read.py — ONLY `select()` and its left-out kind vocabulary.
- tests/reports/test_schedule_read.py, tests/reports/test_onepager_schedule_model.py, and a NEW
  tests/reports/test_schedule_task0.py.
- tests/lodestar/test_lodestar_schedule.py (B2's; its next owner B9 is not running) — ONLY pins that MOVE BY NAME
  because task 0 is no longer drawn (old -> new in your return).
NOT yours: src/schedule_forensics/web/lodestar_schedule.py (B8 owns it now), any page/sentence module (B11's), the
painters, the record. If the new kind needs words on the page or handling there that the existing machinery does not
give generically, STOP at the boundary and say exactly what B9 / B11 must add — do not edit those files.

## Proof owed
- RED first: a test of the ruling fails on the pristine src (PYTHONPATH=/tmp/claude-0/s/860729141718/scratchpad/wt/pristine/src)
  BY NAME, then green on yours. Cover: a flagged task 0 left out with the new kind; its name (the Title) in NO field of
  the selection, the document B2 derives from it, or the document's repr/str; an unflagged task 0 unchanged; a flagged
  ordinary summary still drawn (G28 / ruling 7 untouched); a uid-0 task's left-out entry carries Unique ID 0.
- The population AFTER: task 0 drawn in 0 files; left out with the new kind exactly where it was drawn before; every
  OTHER task's selection identical before/after (diff the selections, uid 0 excluded) on every file.
- Mutants in a scratch COPY of your src, each killed by name: (a) leave out by name == Title instead of the predicate;
  (b) reuse an existing kind; (c) leave out every summary; (d) drop the uid-0 entry from left_out entirely.
- schedule_read.py is an archive member (check tools/lodestar/build_lodestar.py::MODULES): run select() on a fixture
  under Python 3.10 with a std-lib probe; say REBUILD NEEDED.
- Gate: your test files + tests/lodestar/test_lodestar_schedule.py + tests/reports/test_record_2_2.py (the TRIPWIRE)
  + tests/reports/test_schedule_slack.py if it exists, then whole-tree ruff check . / ruff format --check . / mypy src/
  / bandit -q -r src in your worktree.

RETURN (under 250 words): status; the kind's name; your reading of "named on the page only"; the population before /
after (counts); each red/green pair; the mutants and kills; pins moved by name; what B9/B11 must add (if anything);
REBUILD NEEDED; UNVERIFIED items (MS Project's own XML naming task 0 stays UNVERIFIED unless a real file settles it).
