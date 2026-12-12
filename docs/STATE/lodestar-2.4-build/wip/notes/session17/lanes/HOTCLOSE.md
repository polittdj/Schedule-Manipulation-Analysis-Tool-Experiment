# LANE HOTCLOSE — the POLARIS print hotfix's CLOSE-OUT (LAW 1, main v1.0.318 -> 1.0.319). Lead A183; rulings R-104, R-116, R-119,
# R-122, R-125, R-128, R-136 (read each whole). T = `$B/wt/HOT` (main a6e81648 + the hotfix, UNCOMMITTED; the lead commits).

THE BUILDER (CLOSE, Opus high) OWNS in T: the docstring of `tests/guards/test_print_marking_ci_wiring.py` (X-rv2-1 only),
`pyproject.toml`'s version and every other place the session-close skill says a version lives, `dist/` / the wheel and the nine
installers, `docs/adr/0568-*.md` (NEW), dated AMENDMENT sections appended to `docs/adr/0565-*.md` and `docs/adr/0566-*.md`,
`docs/STATE/HANDOFF.md` / `HANDOFF-ARCHIVE.md` / `SESSION-LOG.md` / `LESSONS-LEARNED.md`, `README.md` / `docs/**` ONLY where a
sentence about printing POLARIS is now false. NOTHING ELSE: base.css, the JS, the tests' asserts, ci.yml are VERIFIED — a defect
you find there is a STOP for the lead, never an edit.
Follow `T/.claude/skills/session-close/SKILL.md` WHOLE for the shape (the handoff rotation that fails a test if done wrong; the
wheel; the installers — S16 regenerated them with `SF_MPXJ_REF` set to the tools/mpxj commit 163d1942…: read how, in the skill
and in `tools/installer/`). Its commit / push / PR steps are the LEAD's: stop before them.
1. X-rv2-1 (HOT-RV2's one TEXT): make the wiring guard's docstring true ("check can never report success over a red sheet" is
   wider than what the guard holds — say exactly what it holds). Read `$B/notes/HOT-RV2*.md` for the finding's words.
2. THE GATE on T (the hotfix's own list, `$B/lanes/HOT.md` "The gate", plus `tests/guards/test_print_marking_ci_wiring.py`,
   `tests/audit/test_audit_20260923_tst.py`, `tests/test_state_docs.py`, `tests/test_standing_rules.py`, the installer tests);
   the two print modules (`tests/web/test_cui_marking_every_sheet_browser.py`, `tests/web/test_print_guard_non_chromium_browser.py`)
   in the BACKGROUND with output on disk, read their summary lines — the passed count must be >= the floor ci.yml asserts
   (R-125's 202, or what HOT-FIX2 moved it to: read ci.yml); ruff check / format, mypy, bandit, `node --check` on the changed JS.
3. ADR-0568, in the measured words of the notes (`$B/notes/HOT-*.md`, `$B/hot/DESIGN-H-v3.md`, ATTACK-H2) — NEVER a sentence a note
   does not support; a claim no note measured is written UNVERIFIED. It MUST say: the defect (sheets 2..n unmarked at Margins None /
   Minimum; Size > 100 % pushing the marking off; fullscreen; a scrolled page losing its bottom line at None; "Selection only"),
   each remedy rule (H Z B T U R G F, the beforeprint exit from fullscreen, scroll to top, clear the selection) and why; Q1-Q9 as
   ruled (R-116) with Q7's DISCLOSED list in its corrected words (R-128 X-q7a/b) and rule Z's measured cost (R-119 Z1/Z2); the CI
   job `print-marking` in `check`'s needs, its PASSED floor and that the floor must move when the modules gain tests (R-125), the
   no-`if:` rule (R-128 N-ci1); CI runs the faithful page.pdf simulation, the headed real dialog ran here only (R-116 Q6) and
   page.pdf never shows the scroll clip (R-125); Chromium 158 only; the FIRST verifier was Fable, the SECOND ran on Opus because
   Fable's week was spent (R-128) — ADR-0564's routing not met on that step; the session-close skill's check list edit (R-118).
   Dated amendments to ADR-0565 and ADR-0566 saying what 0568 changes in each.
4. State docs per the skill (HANDOFF rotation: MOVE the current section to the top of HANDOFF-ARCHIVE, never stack; SESSION-LOG
   append; LESSONS-LEARNED Part VIII dated 2026-12-11 entries: list GOOD inputs not bad ones (R-114); a test of PATH contents is a
   test of the machine (R-120); "page.pdf shows it" is a claim about page.pdf (R-125); the lead's own wording slips (R-123, R-133/
   R-135: the installed POLARIS folder's converter is not the version the desktop icon shows). The operator's workaround stays in
   the handoff until the PR merges: Margins Default, Size 100 %, no full screen, scrolled to the TOP, never "Selection only".
5. THE TRIAL MERGE (R-104): in a scratch clone (`git worktree add` under `$B/scratch/CLOSE/merge` at `$B/wt/b738`'s HEAD daee665),
   merge T's change (commit it ONLY in that scratch worktree's own detached HEAD, or apply the diff) and report conflicts; then
   PRINT LODESTAR's deck and studio under the merged tree (the full Chromium headed under xvfb-run, as HOT-V1 did — read its notes
   for the driver) and the cheap page.pdf route: every sheet marked, the deck pixel-equal to #738's own. Print the lines.
6. RETURN: files changed; the gate's lines; the merge result; UNVERIFIED; `lead_ruling_needed`.
THE REVIEWER (REVIEW, Opus high, independent, edits nothing): read the WHOLE diff of T against a6e81648; re-run the gate's
statics and the non-browser tests and ONE background run of the two print modules; check every sentence of ADR-0568 and the
amendments against the notes and the tree (a sentence the notes do not support is a TEXT finding); check the handoff rotation
shape and `tests/test_state_docs.py`; check that NO tracked file outside CLOSE's list changed since the patches (diff the
patches' files against `$B/wip/HOT-*.patch`); the wheel / installers rebuilt from T (their version string 1.0.319; the installer
tests). Verdict CLEAN / FINDINGS (PRODUCT / TEETH / TEXT / NOTE), notes `$B/notes/HOT-CLOSE-REVIEW.md`.
