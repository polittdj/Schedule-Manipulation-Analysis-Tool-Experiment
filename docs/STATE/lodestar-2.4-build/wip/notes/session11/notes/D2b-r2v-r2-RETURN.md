# D2b-r2v-r2 RETURN — FIX-NEEDED (two oracle defects, tests only)
Scratch `$S=$B/scratch/D2b-r2v-r2`: head, build, merge (+Pa, cmp OK). wt/D2b untouched.

DEFECTS
1. R-7's `_expect_faults` gives each row the FIRST `left_off` entry holding its name.
   - `probes/sub.py`: rows `464` and `R1464`, both left off, R1464's entry first.
   - build: `["item_missing [expect] 'R1464' of 'Logistics': not drawn, not named"]`. head: `[]`.
   - A NEW false fault. Fix: maximum matching or an exact entry match.
   - Product reach UNVERIFIED.
2. Mutant MA (`_unmatched` greedy) survives: rules `23 passed`.
   - `probes/ma.py`: build `d14: []`. MA: `field_not_shown … lacks ' · Stage A · Phase B'`.
   - Fix: add this twin.

RAN
- Rules at HEAD's oracles: `18 failed, 6 passed`.
- Red by name: MD, ML, MK, MG, MF, MP1 `[zero]`, MP2 `[past-one]`, MP3.
  - MB survives here; red at carry-in (221/324).
  - ME is equivalent: d.12 holds the page byte-equal to the old slide.
- LENS A (`lensA.py`, `r8.py`, `s8judge.py`):
  - R-6: HEAD faults S8. Build is clean. The four twins and the dropped run are `dates_not_once`.
  - R-7: HEAD misses or false-faults 8 cases; build has all correct.
  - R-8: a new fault, a changed detail, K=2/3, and no old slide each give `page_fault`.
- Census on merge, 728 decks: `FAILING {}`. My own old-slide judgement over 561 cases equals the yielded set equals LEDGER.
- Must-hold:
  - record_2_2 `22 passed`
  - rules 24
  - progress 34
  - deck 42+6 skips
  - page_space 203
  - date_runs 92+1 skip (env)
  - eight more green
- Lens B:
  - Test diffs are additions only; no skips, no pin moved.
  - Gate: ruff, format, mypy (195) and bandit 0 are clean.
  - Each file parses on py3.10.

UNVERIFIED
- OS-2 holds only by tracked-mono advance: 19.2 against a pitch of 18.9/18.6. Helvetica clears.
- d2b (R-1).
- Browser users.
