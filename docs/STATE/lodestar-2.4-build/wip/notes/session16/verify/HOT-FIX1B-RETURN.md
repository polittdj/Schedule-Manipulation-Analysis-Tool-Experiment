# HOT-FIX1B RETURN — second fixer, loop 1, POLARIS print hotfix (lead A182, R-122). 2026-12-11 11:06Z
STATUS: T-ci FIXED in T. RP1: mechanism MEASURED, fix measured CLEAN in the real dialog inside the cap, but it lives in
printguard.js (not mine) -> a PATCH, not in T: STOP for the lead. Notes: notes/HOT-FIX1B.md.
RP1 MECHANISM (real dialog, probes): not full screen, not Size. At Margins None Chromium CLIPS the fixed layer at the foot of
every sheet by a band that grows with the page's SCROLL OFFSET at print time (20 px ~10 pt; >=100 px takes the bottom bar).
Top bar and content whole. At rest, Size 100 %, /analysis scrolled 1380: every sheet unmarked at the bottom, window.print and
Ctrl+P. Full screen at 175 % only scrolled the page (the button below the fold). /help scrolled is NOT clipped (trigger
unmeasured). page.pdf never clips -> CI cannot read it on paper.
FIX (scratch/HOT-FIX1B/RP1-printguard.patch): printguard.js scrolls to 0,0 on beforeprint and back on afterprint.
Dialog on the fix: R-122 matrix 32/32 marked; 12 more (at rest scrolled, Letter, A4, Ctrl+P, /help None and Min+hf) marked;
words unchanged. Witnesses + twin red first on T's printguard; mTopF, mBack red by name; cui 83 passed.
T-ci (in T): ci.yml floor `passed >= 202` from pytest's last line. The guard has +3 tests that run the step under bash on
REAL pytest output. Red by name: rvCollectOnly, rvAddopts, rvGrepNever, preFix, and 5 of mine; the old ten still red.
PINS MOVED: none. ci.yml comment scoped (TEXT). REBUILD: not needed.
GATE (T): wiring 7, cui 80, guard 122, precommit 179, audit/resolver/ledger/pins green; ruff, format, mypy, bandit clean.
UNVERIFIED: CI runner; the census on the patched tree (copy has no .git); clip trigger on /analysis; desktop.
