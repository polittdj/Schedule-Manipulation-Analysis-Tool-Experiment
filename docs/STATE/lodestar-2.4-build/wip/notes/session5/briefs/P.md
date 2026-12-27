# Brief P — the stage-B plan: amend the contract, cut the sub-stages, write their briefs

Read /tmp/claude-0/s/681654402863/scratchpad/plan/PLAN-COMMON.md, CONTRACT.md, STAGE-RULES.md, then /tmp/claude-0/s/681654402863/scratchpad/maps/M1.md and /tmp/claude-0/s/681654402863/scratchpad/maps/M2.md (testimony:
spot-check what you build on). Your scratch folder: /tmp/claude-0/s/681654402863/scratchpad/plan/p/. You OWN exactly one file in the tree:
docs/STATE/lodestar-2.4-build/CONTRACT.md.

(a) AMEND CONTRACT.md in place so that a stage reading it FIRST is told the truth:
- The sections "The operator's ask", "The operator's four rulings" (1-5) and "The operator's rulings of 2026-12-03"
  (6-11) stay BYTE FOR BYTE. Check with `git diff` afterwards.
- Title and header: the unit is LODESTAR 2.5.0, the native-.mpp unit, #738, base main @ bb33bd23 (2.4.0 = the
  dates, shipped by #744); record format 4; the product version and ADR number are the next free ones at close-out;
  the 2.3 unit is shelved and nothing reserves "format 3" (ruling 9) — remove EVERY reservation of it (header, G24, D4).
- Every G / D sentence that rulings 6-11 or a FALSE / MOVED row of the maps contradicts is rewritten true and marked
  "(amended 2026-12-04, ruling N)" or "(anchor moved, session 5)": G23's comparator (ruling 6), G28 (ruling 7),
  G34 and G24's `slack` keys (rulings 8 and 11), D4, D6's unsigned figure, the stage table (D1 / D1b / merge:
  shipped as 2.4.0; B onward: this unit), "Order as re-planned".
- Each NEW reading you must take to apply a ruling becomes a flag numbered from G38 — "one place, cheap to reverse;
  the operator's to rule on" — e.g. with "show driving slack" off, what exactly an export carries (the tables and the
  record, or the drawn slide too) and what it carries when no target is set. Do not decide silently.
- Stage F's list gains what is owed at close-out: ADR-0554's sentence for LODESTAR's README (find it in
  docs/adr/0554-*.md and quote where), the version bump to 2.5.0, the wheel and nine installers LAST.
(b) WRITE /tmp/claude-0/s/681654402863/scratchpad/plan/STAGE-B-PLAN.md: sub-stages in dependency order, each one buildable and provable ALONE by one
agent in one context (about 150k tokens of reading and work), in the MAIN tree, one after another. For each: id
(B0, B1, ...), goal, rulings covered, files OWNED (a file is owned by one sub-stage at a time; say who inherits it),
the red-first tests it leaves (named), the pins it moves by name (file::test, old -> new), measurements owed (G31 /
G36), what it leaves to C / D2 / E / F. B0 is G25's pin-before-change (RECORD_2_2 from the RELEASED 2.2.2 archive,
`git show 92d64277:lodestar/LODESTAR.pyz`, all four carriers, red under the one-key mutant) plus contract
assumption 5 as a failing-first experiment. Say who registers a new archive module / static file and who rebuilds
the archive (the LEAD rebuilds; a sub-stage says so in its return). Close with the QC-3 TABLE: every load-bearing
assumption of this plan, the executable check that could refute it, and its RESULT (run them on the pristine tree).
(c) WRITE one brief per sub-stage, /tmp/claude-0/s/681654402863/scratchpad/plan/briefs/<id>.md, self-contained, in the form of /tmp/claude-0/s/681654402863/scratchpad/plan/briefs/S23.md:
common facts first, checkout (the MAIN tree), owned files, numbered tasks, the red-first list, mutation, the gate
for its files, notes at /tmp/claude-0/s/681654402863/scratchpad/build/<id>.md, a compact RETURN.
RETURN (under 300 words): the sub-stages (id: one line each); how many contract sentences you amended; the new
flags (G38+) one line each; QC-3 assumptions that FAILED; open questions for the operator.
