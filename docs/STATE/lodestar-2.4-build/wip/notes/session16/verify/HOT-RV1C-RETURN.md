# HOT-RV1C RETURN — third re-verifier, loop 1, POLARIS print hotfix (lead A182, R-125). 2026-12-11 12:33Z
STATUS: PASS (0 PRODUCT). Notes: notes/HOT-RV1C.md. Scratch: scratch/HOT-RV1C/.
(a) The carried diff (T vs RV1B's pre-carry tar) touches 4 files. Its changed lines, sorted, are IDENTICAL to RP1-printguard.patch:
printguard.js IIFE, +3 tests, floor 202 -> 205. No assert touched; nothing beyond R-125.
(b) Real dialog on T (full Chromium headed, xvfb). Two readers agree on all 23 runs. Every sheet is marked top and bottom in
these cases: /analysis at rest, scrolled 1380, at None (window.print and Ctrl+P), Min+hf, Default; A4 scrolled 400 Ctrl+P;
full screen at 175 % and 150 %, Letter and A4, None (both routes), Min+hf, Default; /help scrolled 3000 at None and at Min+hf.
The scroll is given back after the print. RED control (pre-carry tree): nb 1..12 in both cases.
(c) Guard (noUAD) x2 and scripting off x2: ONE sheet each, with both bars in the flow (57 / 190 pt) and the notice.
(d) All of these are red BY NAME: mTopF, mBack, vYonly (mine), mExitF, mFsF, vZidx, vRbot, and the design ten (mR, mClone, mPx,
mFix, mInset, mH, mInk, mImp, mZ, mG). (RV1's names). The 12 CI-wiring mutants (+2 new: stale-202, or-echo) are red by name.
(e) GATE, one file per run: cui 83, guard 122 (= floor 205), wiring 7, precommit census 179 (it now covers the patched
printguard.js), and 10 reader files green. The only red is installers lockstep: base.css, chartframe.js and now
printguard.js drift. That is close-out work. ruff, format, mypy, bandit, node and yaml are all clean.
TEXT-1 (minor): the IIFE comment says the clip hits "EVERY sheet". In fact it is page-dependent (/help is not clipped).
NOTE: ADR-0566 l.36 "reads nothing of the page" is now stale and goes to ADR-0568.
UNVERIFIED: a horizontal scroll, inner scrollers, the clip's trigger, a desktop browser, the CI runner.
