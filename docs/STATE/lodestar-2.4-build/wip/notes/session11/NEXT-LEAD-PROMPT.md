Session A178 — LODESTAR 2.5.0, lead and merge coordinator, after session A177. Continue draft PR #738 on branch
claude/nice-fermi-vwsjau (merge commits only: never rebase, never force, never a new branch). A177 built, joined and pushed
G2 {Pa, D2b, D2c} (52435142: all CI green) and G3 {Px, D2p} on top of A176's G1 — and found that G1's push (e3c2e81) had
been RED on CI (four repo-wide guards its regression subset never ran); G2's push fixed them. NEXT: G4 = {Pb, Pq}. If A177 went on past G2, the LAST lines of
docs/STATE/lodestar-2.4-build/wip/notes/session11/S11-lead.md say where it stopped: start there.

SAVE FABLE until the reset (2026-12-10 05:00Z): agents on Opus at high effort through the Workflow tool (builder,
independent verifier, fixer, and a SECOND independent verify of anything that makes a number); the lead takes few turns and
re-runs every result before it lands. Nothing that makes NUMBERS (ruling 16) is built before the reset; every NUMBERS /
LAW 1 line waits for a Fable check (stage E). POLARIS PRs stay FROZEN (this LODESTAR PR may touch shared product files).

Start: (1) the session-token-guardian meter and get_session — say which model the lead runs on; (2) git fetch origin; check
out the branch; READ CI's OWN RESULT on the branch head (gh api .../commits/<head>/check-runs) before anything else;
(3) pip install -e '.[dev,browser]' and uv python install 3.10; (4) read session11/S11-lead.md WHOLE, then
session11/LEAD-RULINGS-A177.md WHOLE (R-1 … R-26; with session10/LEAD-RULINGS-A176.md they OVERRIDE every brief), then
session9/planR/PLAN-R.md (the ONE plan: G3 = {Px, D2p}, G4 = {Pb, Pq}, G5 = {Pj, D2e}, G6 = {Pe}). Set B to YOUR scratchpad's
build/ and copy session9/planR, planP and session11/briefs into it. The tree, ls-remote and the API are the truth; every
document is testimony.

Where G2 left things (details in S11-lead.md): the deck exists in the SEAM only (web/onepager.py onepager_deck,
web/onepager_compare.py onepager_compare_deck) — no page, route or export serves it yet (Pb / Pj). One name column per deck
(R-17, a default: the operator may allow names under 6 pt to save a slide on 4 of 164 long decks). OS-1 / OS-2 (R-14) are
2.4's own old-slide defects on extreme lists, recorded for the operator, not in 2.5.0's plan. The new round() family
`done_part` (tests/guards) is NUMBERS for stage E. The installers embed v1.0.313 with changed code: the version bump is the
close-out's (stage F).

Then: (A) G4 = {Pb (the LODESTAR studio on the deck: pager, keys, full screen, print every page, /api/state pages), Pq
(POLARIS²'s page model: K pages, the left-off block gone)} — WRITE their briefs from PLAN-R's G4 rows at the G3 head, ATTACK the
briefs first (as A177 did for G3: ATK per brief + a completeness critic), rule, build, verify twice where a number is made,
carry in. Then G5 {Pj, D2e}, G6 {Pe}. G3's records for later: R-21 (Q-Px1 drop for schedule decks only), R-22 (POLARIS²'s
painter half dropped: unreachable today), from G3 on POLARIS²'s EXPORTS write K slides while its PAGE lists left-off rows
until Pq. (B) After the reset: ruling 16, ZF-09, the slack numbers on the real pair, stage E,
stage F.

CARRY-IN, every group: every changed source line read by the lead; red on the old source, green on the new; the archive
rebuilt ONCE (python tools/lodestar/build_lodestar.py, then --check); the static gate (ruff check ., ruff format --check .,
mypy src/, bandit -q -r src, node --check); THE WHOLE SUITE as CI's test job runs it — python -m pytest --cov=schedule_forensics
--cov-report=term-missing --cov-fail-under=70 -q -p no:cacheprovider — with LODESTAR_PYTHON310 set, ALWAYS via
run_in_background, in a FROZEN tree (never edit a tree a run measures, docs included). One background command stops at 2 hours
and the whole suite with coverage takes longer here: run it in two chunks whose counts sum to `pytest --collect-only -q`'s total
(A177 split: tests/web tests/lodestar tests/desktop tests/test_*.py | everything else), and run any timed test under --cov too. Any change under src/ also needs the
embedded wheel and the nine installers rebuilt (python -m build --wheel --outdir dist/wheel, then
python tools/installer/build_installers.py dist/wheel/schedule_forensics-*.whl) — from a worktree the builder pins MPXJ to the
shallow boundary: check MPXJ_REF equals HEAD's. In a git worktree, set PYTHONPATH=<tree>/src:<tree>/tests and print
schedule_forensics.__file__, or you are testing the main checkout. New round() calls need a ledger row and the audit census.

KNOWN, environment-only here (also red on HEAD; CI skips them: playwright not installed there): the 2 pdfdetach tests,
caption_browser [3] / [40], r10 performance [jarvis]; and tests/lodestar/test_lodestar_schedule_page_browser.py::
test_mutation_schedule_forms_left_to_navigate_are_counted hangs about 3 runs in 50 (re-run it alone). KNOWN, a finding:
cc165f5's reader refuses a 2.5 export with any complete task; the record reader refuses a negative Unique ID that the
schedule reader accepts (UNVERIFIED that a real file carries one).

Commit with GIT_AUTHOR_* / GIT_COMMITTER_* unset. Keep notes between pushes in the scratchpad. Update
docs/STATE/LESSONS-LEARNED.md Part VIII the day a lesson is learned.

How to talk to the operator: begin every message with "YOU DO:" and the one thing they must do — usually "Nothing." Times in
ET. Plain, short words. PowerShell: one command at a time, no explanation beside it.
