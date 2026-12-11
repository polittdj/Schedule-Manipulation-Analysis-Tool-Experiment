# HOT-B RETURN — builder, POLARIS print hotfix (DESIGN-H-v3 v5), 2026-12-11 05:52Z
STATUS: BUILT; one STOP for the lead (a file outside the lane).
QC-3: defect red on main by the cheap route (`help-L-0 23, no_top 2..23`) AND the real dialog (`main-help-L-None 23, no_top 2..23`, ticket None/Letter/100/hf off/bg off); rule Z red on v4 (cheap 43 no_top 1..43; dialog 43) and green on v5 (26 all marked; guarded 175 % whole). All survived.
BUILT in T: base.css = H-v3.patch rules verbatim (comments-stripped == v5) with full why-comments; W1-W7, W9, W10 + twins mR mClone mPx mFix mInset mH mInk mImp mZ (cui module); W8, W11 + twins mG mZ (guard module); CI job `print-marking` (browser job's install, two modules only, skip = failure) in `check`'s needs.
RED FIRST: on a main archive 30 of 30 cui witnesses red ("sheet 2 of 23: no marking wholly on the sheet at the top"); W8/W11 green on main as designed. Every twin red BY NAME in a file-level mutant copy; the in-page twins' check itself proven (size + under checks deleted -> 5 twin tests red).
PINS MOVED: none. REBUILD NEEDED: no.
GATE: statics clean; 42 files one per run all green except tst_004 (below) and env-only r10[jarvis].
STOP: `tests/audit/test_audit_20260923_tst.py::test_a0923_tst_004…` red on T, green on main: the new job is a 12th context; `.claude/skills/session-close/SKILL.md` :139-149 must say twelve / ten and list `print marking (Law 1, every sheet)` and print-marking in check's needs. Not mine to edit.
UNVERIFIED: CI's Chromium/fonts (playwright unpinned); non-158 Chromium; physical printer; full dialog battery (verifiers).
Notes: notes/HOT-B.md.
