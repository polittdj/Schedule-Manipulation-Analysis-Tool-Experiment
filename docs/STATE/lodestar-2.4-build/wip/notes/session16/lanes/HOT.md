# LANE HOT — the POLARIS print hotfix (LAW 1, the PRODUCT on main v1.0.318). Lead A182; rulings R-100, R-104, R-112, R-116.

THE DESIGN: `/tmp/claude-0/s/194192913051/scratchpad/build/hot/DESIGN-H-v3.md` (read WHOLE: §2 the remedy, §4 your sub-stage and witnesses W1-W11, §5 the pins, §8 what stays
UNVERIFIED) and the patch `/tmp/claude-0/s/194192913051/scratchpad/build/hot/H-v3.patch` (the CSS, verbatim). The attacks and their probes: `/tmp/claude-0/s/194192913051/scratchpad/build/hot/ATTACK-H.md`,
`ATTACK-H2.md`, `/tmp/claude-0/s/194192913051/scratchpad/build/hot/probes/` (H-A2's cheap-route witness `wtC.py` / `wit*.py`, the dialog drivers `drvC.py` / `rdC.py`, the
readers — reuse them, check what each ran against). The rulings Q1-Q9 are in R-116 (all YES; Q4 IN THIS PR; Q7's wording corrected).

THE BUILDER (H1) OWNS: `src/schedule_forensics/web/static/base.css` (the patch's rules, each with its full "why" comment — the
comments must not put a signature or a schedule word anywhere: the hook census reads comments), `tests/web/test_cui_marking_every_sheet_browser.py`
(W1-W7, W9, W10), `tests/web/test_print_guard_non_chromium_browser.py` (W8, W11: NEW tests only), `.github/workflows/ci.yml`
(ONLY the new job running the two print modules, added to `check`'s `needs`; read how the existing `browser` job installs
Chromium and fonts and copy exactly that; `node --check` nothing, `yamllint` if present, and `python -c "import yaml…"` parse).
NOT the builder's: `docs/**`, `pyproject.toml`, the wheel, the installers, `CLAUDE.md` (the lead's close-out).
QC-3 FIRST: rule Z is the newest premise, measured by its author only — re-measure it red on v4 (Z dropped) and green on v5
before building on it; and re-measure the defect red on main through the cheap route AND once through the real dialog
(the full Chromium headed under xvfb-run is allowed by name: R-104's flags).
RED FIRST per witness on a `git archive` of main, and each named twin mutant (mR, mClone, mPx, mFix, mInset, mH, mInk, mG,
mImp, mZ) red BY THAT NAME in a copy. LAW 1 GUARDS of this lane (every re-verify re-runs them): W1, W4, W5, W8, W10, W11 and the
real-dialog battery of DESIGN-H-v3 §4 "WHERE". The gate: the two print modules, `test_ui_scale.py`,
`test_ui_chrome_controls_browser.py`, every non-browser reader of `base.css` (grep `base.css` under tests/), `test_airgap.py`,
`test_sec_hardening.py`, `test_print_noprint.py`, the browser files ATTACK-H2 §e / §g ran; ruff, format, mypy, bandit.
The hook census: `tests/guards/test_precommit_blocklist.py`. Nothing here is a LODESTAR archive member (no rebuild).
