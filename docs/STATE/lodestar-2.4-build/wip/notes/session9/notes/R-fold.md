# R-fold — rule on R-attack's RA-01..RA-09, fold into PLAN-R + G1 briefs (session 9 / A175's workflow)
Tree: $B/scratch/R-fold/t = `git -C $M archive HEAD src tests tools pyproject.toml lodestar`, HEAD 1425f526 (import proven:
`.../scratch/R-fold/t/src/schedule_forensics/__init__.py`). Proto (scratch only): $B/scratch/R-fold/proto (RA-09 sentence).
Probes: $B/scratch/R-fold/probes/ (ra01.py, ra01b.py, ra02.py, ra04.py, ra05.py, ra07.py; corner_geo.py+shade.py copied from R-attack).
Nothing in M edited; no git write.

## Re-runs (each printed line)
- RA-01 ra01.py: `Hard_File_updated4_24h 267 99.0 … Stop 2026-10-27 13:00:00 0.0`; `302 … 1.0`; `385 … 1.0`; `389 67.0 … 0.75`;
  `Large_Test_File2 4593 1.0 … 0.002286`; `6997 52.0 … 0.091498`; `4136 79.0 … 0.164845`. ra01b.py: with
  FieldMapping(lane="std:WBS", include="std:Active") → 24h `items 141` (267/302/385/389 all items), LTF2 `items 2124` (6997, 4593 items);
  without include → items 0. ACCEPTED.
- RA-02 lighter.py: `polaris:daylight darker tone on hues [1, 3, 4, 7, 8, 9, 10] | if forced LIGHTER: min inside-ink ratio 2.52`;
  every other view `[]`. ra02.py: 35 % to white with BLACK ink on the done part: 6.44..8.32; largest white mix keeping the hue's own
  white ink >= 4.5: hue 1 17 %, 3 5 %, 4 18 %, 7 19 %, 8 12 %, 9 6 %, 10 3 % (sep 1.055). ACCEPTED -> L-14 + operator Q3.
- RA-03 census.py: `complete summaries 117 items 117` (both files). ACCEPTED. The record's shape cell is "milestone"/"task" only
  (lodestar_schedule.py:218) — no summary carrier, confirmed.
- RA-04 ra04.py: as briefed `'DS: driving slack to  (working days)'`; folded `'DS: driving slack to Unique ID 4 (working days)'`. ACCEPTED.
- RA-05 ra05.py: `'.5' _NUMBER: not a number between 0 and 1 | float: no export writes`; also '1E-06', ' 0.5' differ the same way. ACCEPTED.
- RA-06 census.py: `in-progress summaries 162 items 161`, left_out `{'project': 1}`. ACCEPTED.
- RA-07 corner_geo.py: `{'bars': 29376}` (0 floored-and-cut, 0 DISAGREE). ACCEPTED, and EXTENDED: ra07.py — a hand corner exists only
  as "days say hidden, points say a sliver" (e.g. `x0 112.0 window 365d dur 1d part 0.9: days say False, points say True (raw 112.427
  vs x0 112.000, floored True)`); the reverse cannot happen (the floor only widens b-a). The brief's "clamped to p.x0 when the days
  say shown" asserted a case that does not exist -> corrected.
- RA-08 pytest tests/lodestar/test_lodestar_server.py in the archive copy: `34 failed, 162 passed, 1 skipped … in 187.41s`
  (FileNotFoundError 00_REFERENCE_INTAKE/mpp/Jacked Up Schedule 1.mpp — tracked in git: `git ls-files` prints it; a worktree has it). ACCEPTED.
- RA-09 proto (Compare finished-part clause only when "current" in marked): test_deck_fallback_schedule.py `3 failed, 22 passed`
  ([timeline], [compare], [current]); pristine `25 passed`. ACCEPTED; SAID_MIXED_THE_OTHER_WAY ([prior]) now MUST NOT move.
## Status: rulings done; folding into PLAN-R + D2a + D2t + _COMMON-R (P0 untouched: no finding is P0's).
## Folded (DONE): PLAN-R 1.1 / 3 / 4 (L-1, L-2, L-5, NEW L-14) / 5 / 6 (NEW Q3) / 7, appended section 8 (rulings) + 9 (lead's
decisions); D2a (OWNED narrowed to 3 SAID_*, witnesses, item 3 corner corrected, items 7/8/9a/11, 5 tests, mutant cap 6, RETURN);
D2t (BUILD 3 note, NEW test 6 census pin, RETURN); _COMMON-R (RA-08). P0 unchanged. Before-copy: $B/scratch/R-fold/PLAN-R.before.md.
Extra check: zero-part mutant → `0.0 kept -> shows True x 100.0` (shade.py), so the [RA-01] teeth holds.
