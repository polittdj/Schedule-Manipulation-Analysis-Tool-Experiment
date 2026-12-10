# LS-B RETURN (lane S builder, 4th launch, after R-94) — checkout wt/LS @ 1bd831ae

STATUS: DONE, items 1-7 in T. REBUILD NEEDED. lead_ruling_needed: the window (below).

- Items 1-6 VERIFIED, not rebuilt (`r4/run-verify16.txt`): doors 18, restore 11, card 1, tools 13, txlog 63 passed.
- ITEM 7 (R-94). RED first on 3.13 (`r4/red-dates-before.txt`): 12 failed — 20250207 / 2025-W06-5 / 2025W065 restored as data
  date, taken as window, through the restore form. FIX (session_payload.py): the data date and both window dates go through
  `_iso` (the positional reader's existing shape-then-parse helper; no second rule); a non-shape data date -> DATA_DATE_REFUSED.
  GREEN 35 passed, incl. the same answer under a real 3.10.
- Writer proof: read build_payload + every setter (all dt.date -> isoformat); census of 32 population files (r3 + r4 copy):
  1608 written records, all yyyy-mm-dd or None.
- Mutants (copies): data-date check removed 6 red; window check removed 7 red; `_iso` fullmatch removed 12 red — by name.
- CLASS: typed dates use `onepager.parse_date` — same answer on 3.10 and 3.13 (11 cases); `lodestar_actions.today_or` differs
  but has no caller anywhere -> lane R's list, unchanged.
- Fell in QC-3: "3.11+ reads the first five" (3.13 reads three) — test text corrected; "the window has a name to refuse by".
- Gate: 21 files green; test_lodestar_pyz 2 lockstep reds; ruff/format/mypy(195)/bandit rc 0.
- PINS MOVED: none by me (predecessor: tests/ai/test_txlog_law1.py census pin, per R-93).
UNVERIFIED: 3.11/3.12 not run; Windows/macOS (items 1, R-93).
LEAD: a record window with a non-shape date is NOT TAKEN (all dates shown — 3.10's answer). The brief's "refused by the
name the lane already uses" has no window name; confirm, or rule a named refusal.
