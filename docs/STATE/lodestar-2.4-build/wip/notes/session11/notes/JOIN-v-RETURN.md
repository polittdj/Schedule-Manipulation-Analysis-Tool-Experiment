# JOIN-v RETURN (A177, G2 join verify) — FIX-NEEDED (2 items; wt/G2 never edited: status md5 f0b81c62… start = end)
Scratch `$B/scratch/JOIN-v/` (head, join, pre copies; probes/, mut/, out/). Imports printed per tree.

DEFECTS
1. MUST-HOLD red: `test_onepager_deck.py` (wt) "1 failed, 47 passed, 0 skipped": `c3-ssi-compare-window {'slide_pair': 20}`. probes/c3.py: "missing CURRENT wholly outside 8; missing PRIOR wholly outside 12; touching the window 0". So d.19 ignores the window and these are false faults. The fix is in `deck_oracle._d19`, which R-15 does not grant. Lead to rule.
2. A mutant of OD-1 survives. M2 drops the augmenting step in `_expect_faults`. The rules file stays green: "27 passed".
   - My twin goes red under M2 (probes/m2twin.py). The rows are 'Pour' and 'Pour (phase 2)', both left off, entries in the order [phase 2, Pour]: `item_missing 'Pour (phase 2)'`. The join tree is clean in all 4 orders.
   - Cause: `_names_row` lets "Ops · Pour (phase 2) (…)" name 'Pour'.
   - Fix: add this twin.

RAN
- R-1:
  - schedule_cases() 33 = d2b 33, same idents. Population: population 648, d2b 33, deck23 49, schedule 31.
  - Pre-join: "AttributeError … 'files'", "1 failed".
- OD-1:
  - Pre oracle with the join rules: "3 failed, 24 passed".
  - My Valve 7 / Check Valve 7 twin: pre gives 700 RED, M1 (substring) 371 RED, join 0.
  - Brute-force matching: 3000 cases, 0 disagree.
- OD-2: MA "1 failed" by name.
- R-12: pre "1 failed, 110 passed"; wt "111 passed".
- Mutants (baseline c3 excepted): each red.
  - M3: c1 task_unknown.
  - M4: t3/c3 task_missing.
  - M5: task_unknown 1256.
  - M6: only in the census pin.
  - m13: compare 252/324, schedule 5/64.
  - MB: 221/324, schedule 5/64.
- LENS A (own HEAD probe, ladder ending (7.0, 5.0), chips kept):
  - One-page decision, K and size agree on 761/761 decks (164 have K≥2).
  - 526 byte-equal. The five floor cases are at 5.0.
  - Every unit drawn once. One text size per deck.
  - "(continued)" appears only in lane name, lines and lane chip.
  - HEAD old seam = joined on all inputs (738 match directly; 23 differ only in subtitle/links, and on equal inputs they match 23/23).
- K-sentence, one example per document type:
  - list: "every row of the list"
  - schedule: "every flagged task"
  - schedule pair: "every compared task"
  - mixed pair (K 7): "every compared row"
- LAW 1: 435 exported pages, 0 hits, marks escaped on every slide; the planted sentinel is caught (teeth).
- R-9: min of 5 runs, load ~0.95. LP11 0.73 s; stress 5.01 s.
- Must-hold: deck_layout 23, rules 28, page_space 203, progress_oracle 34, exports 167, painters 100, words 111, record_2_2 "22 passed". pyz 2 lockstep red: REBUILD NEEDED.
- Gate clean (mypy 195). py3.10: reports digest = 3.13; web modules parse.

UNVERIFIED: web modules' 3.10 runtime (needs uvicorn); 1a.
