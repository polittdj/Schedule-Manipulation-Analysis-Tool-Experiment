# NEXT SESSION CARD (ADR-0564 decision 3) — pick these BEFORE you start the session
- STAGE E: MODEL Fable 5.2 · EFFORT high · Ultracode ON — from Thursday 2026-12-10 12:00 AM ET (05:00Z, Fable's weekly reset).
- WHY: stage E is the one check of every NUMBERS and LAW 1 line (G1-G6, and now the print guard merged into the build) —
  the strongest model's job.

# STATE AT 2026-12-10 ~00:50Z (7:50 PM ET 12-09) (A180's hand-off) — THIS BLOCK WINS over everything below it and over session13's block

- #757 (ADR-0566 + R-70 … R-72: the POLARIS print guard FORCES its two marking bars and the notice, and its hide rule
  wins over a page's print CSS both ways; v1.0.318) MERGED by A180 (the lead's job; the operator's R-69 yes): main @
  54c5c962, squash tree == green head 210f999f's tree. CI 2213 on 210f999f 11/11 green (the macOS py3.10 job got a
  runner on that run). main's own CI 2214 (48441619540) and installer-smoke 925 (48441619504) for 54c5c962 were IN PROGRESS at A180's push — READ IT FIRST.
- #738 (claude/nice-fermi-vwsjau) merged main 54c5c962 as 8bdeb674 (LESSONS-LEARNED: both sides' entries kept,
  newest first; the nine installers regenerated at v1.0.318 with SF_MPXJ_REF=163d1942…; LODESTAR.pyz current,
  1,848,003 bytes) + 811be591, tests only: H_CENSUS 627 -> 629 / 977 -> 979, PROVEN to be exactly main's
  printguard `<script>` and `.sf-print-guard` `<div>`; the deck under main's guard — a browser not shown to be Chromium
  prints K = 1, 2, 3 (Letter, A4) as ONE sheet with both bars and the notice, the deck's own print rule in effect; its
  twin (force rules removed: the two bar faults by name); the no-layer case (R-73: the unlayered force rule alone holds)
  + these notes (the docs-only commit after 811be591: the branch head A180 pushed). CI on #738's CURRENT head: read it first (whole suite = this join's check, ADR-0564
  decision 7).
- WHY THE MERGE TOOK FOUR ROUNDS (rulings R-70 … R-73, `session14/LEAD-RULINGS-A180.md`, overriding every brief with A179's
  R-61 … R-69): a verifier printing #738's deck on a LOCAL trial merge with #757 found ONE sheet with the notice and NO
  marking — the deck's print rule `body.op-paged>:not(.op-print-pages){display:none!important}` hid the guard's bars,
  which the guard had only exempted. Fixed at the source, in #757, before the merge (latent on `main`, live with #738).
- STAGE E — what A180 adds to the backlog (costed): (a) the guard's DISCLOSED limits, LAW 1: a page rule with two or more
  ids out-ranks the unlayered copies in a browser that does not parse `@layer`; `visibility` / `opacity` / an inline
  `!important` / an earlier page `@layer` are outside the class (none exist in `src/`); no real Firefox / Safari print was
  ever run (UNVERIFIED); (b) TEETH noise in tests/web/test_print_guard_non_chromium_browser.py: a locator that fails
  inside a playwright route handler shows as `Page.goto` timeouts and cascades into later tests (fails closed; ~30 min,
  tests only); (c) the empty-window One-Pager is no longer hostile-tested by the guard's class tests (~10 min);
  (d) FF-v2's TEXT items: a printguard.js comment's grammar, the German notice "aus" -> "mit", optional wording for an
  Edge / Chrome user whose guard stays on (scripting off).
- RECORDS for the operator (not yet asked) — A179's list below, PLUS from A180: LODESTAR's own pages
  (`web/lodestar_shell.py`, `web/lodestar_launch.py`) carry NO print guard — R-69 was "a POLARIS fix" — so whether a
  LODESTAR print from Firefox / Safari marks every sheet is UNVERIFIED (ask whether LODESTAR needs the same guard);
  `lodestar_studio.css` has two print rules that force a body child shown (harmless while LODESTAR has no guard).
- The operator was told (A180, in chat): the macOS standing-OK re-run was spent on d54ec39e's job (not acquired twice);
  the fix push's fresh run got a runner — no second re-run was needed.

# CARRIED FROM SESSION13 (A179's hand-off; still true unless the block above says otherwise)

- STAGE E backlog from G6 (costed, R-68): LODESTAR's printed strips' LEGIBILITY on paper is held by no test
  (print-color-adjust and ink on ground — mutants N6a / N6b / N6c survive; today every sheet is legible) — extend
  STAGE-E-G5's L10, ~30 min; Polaris²'s every-text contrast sweep in C2 (V3, ~1 h); CUI-r64-v's reader nit (first-run
  alpha); the A0923 items carried by earlier rulings.
- R-69 (2): the Polaris² export record's "cui" in an UNCLASSIFIED session (R-66) stays a RECORD.
- RECORDS for the operator (A179's, not yet asked): R-35, R-40 (swap time 1.975 s -> 4.722 s), R-44's cost, the new
  words (STAGE-E-G5.md, W1-W6), web/i18n.py :1008 (the Spanish marking lacks "No"), "121 rows", R-55's records; the
  workbook's print header / footer says CUI in an UNCLASSIFIED session too (reports/xlsx.py :69-78, over-marking); the
  CLI exhibit pack (exhibits/report_html.py) carries no marking at all (latent: `--inputs` exits 4 until the CP-basis
  engine lands); the studio footer reads "LODESTAR 2.4.0" at H6 (stage F's bump).

# ENVIRONMENT (this machine type; A179 and A180 paid for each)
- `pip install -e '.[dev,browser]'` brings Playwright 1.65.3, which cannot launch here: `pip install 'playwright==1.63.0'`
  (Chromium 158 at /opt/pw-browsers/chromium-1243). CI runs Chrome 159.
- An editable install points EVERY worktree at one tree: run with `PYTHONPATH=<tree>/src` (it wins over the editable path
  entry) and print `schedule_forensics.__file__` in each run.
- The clone is SHALLOW: before `tools/installer/build_installers.py` with `SF_MPXJ_REF=163d1942030851cae63bbf6cb50e8ed37795bb5a`,
  run `git fetch --depth=1 origin 163d1942030851cae63bbf6cb50e8ed37795bb5a` (it refuses an unverifiable ref).
- CI's font set: `apt-get update; apt-get download fonts-ipafont-mincho; dpkg -x <deb> $B/scratch/PjCI-fix/fonts/mincho`,
  then `session12/notes/PjCI-fonts-ci3.conf.txt` with B re-pointed -> `FONTCONFIG_FILE=…/fonts-ci3.conf`.
- The container restarted three times in A179 and once in A180 (~00:36Z). /tmp, the worktrees, the venv and pip
  survive; background tasks and workflows stop. Resume: `Workflow({scriptPath, args, resumeFromRunId})`.
- A newer push cancels the older CI run (one concurrency group per ref). Marking a draft ready starts a Codex review
  (~5 min; it re-reviews only on open, ready, or an "@codex review" comment).
- `pull_request` CI uses the default event types: marking ready does NOT start a CI run.

# THEN (R-48's order, unchanged): stage E (Fable: every NUMBERS / LAW 1 line G1-G6 and the guard-in-the-build; ruling
16; ZF-09's final word; the slack numbers on the real pair) -> stage F (the version bump: LODESTAR 2.5.0, the
installers, the README / USER-GUIDE lines R-52 (7) lists, the records above). How to talk to the operator: begin with
"YOU DO:" and the one thing they must do. Times in ET.
