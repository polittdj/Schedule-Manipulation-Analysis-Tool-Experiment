# NEXT SESSION CARD (ADR-0564 decision 3) — pick these BEFORE you start the session
- MODEL: Opus 5.5 · EFFORT: high · ULTRACODE: ON (G6 is a build stage: builder, verifiers and fixes run as agents).
- AFTER Thursday 2026-12-10 12:00 AM ET (Fable's weekly reset): for STAGE E pick Fable 5.2, effort high, Ultracode ON.
- WHY: Opus builds and runs the first checks at about half Fable's price; Fable is kept for the one check of numbers and LAW 1.

# STATE AT 2026-12-08 ~15:40Z (10:40 AM ET) — THIS BLOCK WINS over everything below it (the text below was written after G4)

- Branch `claude/nice-fermi-vwsjau`, draft PR #738. G5 {Pj, D2e} is JOINED: commit e60ccf4f (both stages passed two independent
  verifies; the lead read every changed line; R-55). It is pushed only once the whole suite (3 chunks) passes: check `git
  ls-remote`, READ CI ON THE BRANCH HEAD FIRST, and S12-lead.md's last lines for what happened after this block was written.
- The OPERATOR said YES to all eleven items of the 2026-12-08 rules audit (ADR-0564, on its OWN branch
  `claude/modest-davinci-vttuyi` / its own PR from main, because new sessions start from main): a model per agent, ONE
  verify-fix-reverify loop per verifier with a `lead_ruling_needed` stop, a 1M window and idle compaction off in
  `.claude/settings.json`, gates that match CI, the lead merges PRs. NEW WORKFLOW SCRIPTS FOLLOW ADR-0564 (see
  `session12/briefs/` for the newest script). An A/B replay (Opus on Pj-v1's brief, blind) decides whether the first verifier
  may stay on Opus for good.
- NEXT, in order: (1) the rules PR to green, then the lead merges it; (2) G6 {Pe} under ADR-0564's loop; (3) stage E on FABLE
  after Thursday 05:00Z; ruling 16, ZF-09, the slack numbers; (4) stage F (its list: `lodestar/README.md` :54, :105-106,
  `docs/USER-GUIDE.md` :354; the comments in `web/onepager.py` / `onepager_compare.py` that say "until that stage no printed
  sheet … says it"; H's "1 items" / "1 rows"; R-55's standing records).
- A NEW SESSION starts on a new machine: the scratch folder `$B` is gone. Re-make it from `session12/` (briefs/, notes/, the
  rulings), set B to the new scratchpad path in `_COMMON-R4.txt` and the workflow script, `pip install -e '.[dev,browser]'`,
  `uv python install 3.10`.
- RECORDS for the operator (not yet asked): R-35, R-40 (swap time 1.975 s → 4.722 s), R-44's cost (notes, link list and table no
  longer print from POLARIS²), the new words (STAGE-E-G5.md, W1-W6), `web/i18n.py` :1008 (the Spanish marking lacks "No"; POLARIS
  frozen), a schedule pair's line says "121 rows", R-55's records (a dark view's sheet prints dark; a Compare sheet names each
  file twice).

---

Session A179 — LODESTAR 2.5.0, lead and merge coordinator, after session A178. Continue draft PR #738 on branch
claude/nice-fermi-vwsjau (merge commits only: never rebase, never force, never a new branch FOR BUILD WORK; process and rule
changes go in their own PR from main — ADR-0564). A178 built, verified and pushed G4
{Pb (LODESTAR's studio on the deck: pager, keys, full screen, every page printed on its own marked sheet, /api/state pages /
continued / more — null at one slide), Pq (POLARIS²'s page on the deck: page 1 in #opData / #opcData, every page in #opPages /
#opcPages at K >= 2, the left-off block gone, an interim "This page draws slide 1 of K" notice)} on top of G3 (d20f393d).
If A178 went on past G4, the LAST lines of docs/STATE/lodestar-2.4-build/wip/notes/session12/S12-lead.md say where it stopped:
start there.

THE OPERATOR RESET THE WEEKLY LIMITS on 2026-12-07 (~11:10 AM ET) and said: "If you want to go back to Fable Ultracode we can. Plan
and execute accordingly. It will still reset again Thursday at 12am." So: agents on FABLE at high effort through the Workflow tool,
the FULL chain per stage (builder; independent verifier + up to 2 fix rounds; a SECOND independent verify of anything that makes a
number + up to 2 fix rounds); the lead re-runs every result before it lands. Stage E (the Fable check of every NUMBERS / LAW 1
line), ruling 16, ZF-09's final word and the slack numbers on the real pair NO LONGER wait for Thursday (R-48's order). POLARIS PRs
stay FROZEN (this LODESTAR PR may touch shared product files).

Start: (1) the session-token-guardian meter and get_session — say which model the lead runs on; (2) git fetch origin; check out
the branch; READ CI's OWN RESULT on the branch head (gh api .../commits/<head>/check-runs) before anything else; (3) pip install
-e '.[dev,browser]' build and uv python install 3.10; (4) read session12/S12-lead.md WHOLE, then session12/LEAD-RULINGS-A178.md
WHOLE (R-27 … R-55; with session11/LEAD-RULINGS-A177.md and session10/LEAD-RULINGS-A176.md they OVERRIDE every brief), then
session9/planR/PLAN-R.md. Set B to YOUR scratchpad's build/ and copy session9/planR, planP, session11/briefs and session12/briefs
into it. The tree, ls-remote and the API are the truth; every document is testimony.

NEXT (R-48): Ps = G5a, ALONE (R-42: the exports' source string exposed once in web/onepager_common.py; the four export actions
call it, every export byte unchanged; POLARIS²'s page carries it as data-source on #opHost / #opcHost; a NEW test that the page's
word equals the source= captured at the export route) -> carry in -> G5 {Pj (R-44/R-45: POLARIS²'s pager, one marked landscape
sheet per slide with the source line, K = 1 included), D2e (R-43/R-46: the studio's source line on every printed sheet, built by
script; plan9's page line; the five-painter judge per slide)} -> G6 {Pe} -> stage E -> ruling 16, ZF-09, the slack numbers ->
stage F (version bump: the installers embed v1.0.313 with changed code). The G5 drafts are session12/briefs/G5/Pj.md, D2e.md as
AMENDED by R-42 … R-47 (their attack files: session12/notes/ATK-Pj-RETURN.md, ATK-D2e-RETURN.md, G5-CRITIC-RETURN.md).

RECORDS for the operator (in the rulings): R-35 (a continued swimlane's change summary counts its whole swimlane on every part; no
sentence says so since G3/G4 — stage E); R-40 (the studio's /api/swap on the SSI pair: 2.0 s -> 4.7 s, the deck's cost, Pa's
code); R-44's cost (POLARIS²'s print no longer prints the page's notes, link list and table); R-17 (one name column); OS-1 / OS-2.

CARRY-IN, every group: every changed source line read by the lead; red on the old source, green on the new; the archive rebuilt
ONCE (python tools/lodestar/build_lodestar.py, then --check); the static gate (ruff check ., ruff format --check ., mypy src/,
bandit -q -r src, node --check); THE WHOLE SUITE as CI's test job runs it, with LODESTAR_PYTHON310 set, ALWAYS via
run_in_background, in a FROZEN tree, in chunks whose counts sum to pytest --collect-only -q's total: A178 split tests/web
tests/lodestar tests/desktop tests/test_*.py | tests minus those (--ignore=… and NOT --ignore-glob='tests/test_*.py', whose * crosses
"/" and drops tests/test_projects — run it as a third chunk) — each chunk with its own COVERAGE_FILE, then coverage combine and
coverage report --fail-under=70. Any change under src/ also needs the embedded wheel and the nine installers rebuilt (pip install
build; python -m build --wheel --outdir dist/wheel; git fetch origin <MPXJ commit> then SF_MPXJ_REF=<that sha> python
tools/installer/build_installers.py dist/wheel/schedule_forensics-*.whl; MPXJ_REF must equal HEAD's). In a git worktree set
PYTHONPATH=<tree>/src:<tree>/tests and print schedule_forensics.__file__. New round() calls need a ledger row and the audit census.

KNOWN, environment-only here (also red on HEAD; CI skips them: playwright not installed there): the 2 pdfdetach tests,
caption_browser [3] / [40], r10 performance [jarvis]; and test_mutation_schedule_forms_left_to_navigate_are_counted hangs about 3
runs in 50 (re-run it alone). KNOWN, findings: cc165f5's reader refuses a 2.5 export with any complete task; the record reader
refuses a negative Unique ID that the schedule reader accepts (UNVERIFIED that a real file carries one).

STOPPING A WORKFLOW (A178's lesson): stop it only while the agents in flight are read-only verifiers — a fixer stopped mid-edit
leaves a half-changed worktree. Commit with GIT_AUTHOR_* / GIT_COMMITTER_* unset. Keep notes between pushes in the scratchpad.
Update docs/STATE/LESSONS-LEARNED.md Part VIII the day a lesson is learned.

How to talk to the operator: begin every message with "YOU DO:" and the one thing they must do — usually "Nothing." Times in
ET. Plain, short words. PowerShell: one command at a time, no explanation beside it.
