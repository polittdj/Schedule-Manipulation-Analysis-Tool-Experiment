> **SUPERSEDED 2026-12-10 ~00:50Z by `session14/NEXT-LEAD-PROMPT.md` (A180's hand-off: #757 merged as 54c5c962, #738 merged main as 8bdeb674 + deck guard tests 811be591; rulings R-70 … R-73). Read that one; this file is A179's record.**

# NEXT SESSION CARD (ADR-0564 decision 3) — pick these BEFORE you start the session
- Until Thursday's reset: MODEL Opus 5.5 · EFFORT high (CI, records, the operator's two questions; no NUMBERS / LAW 1 work).
- From Thursday 2026-12-10 12:00 AM ET (05:00Z, Fable's weekly reset) for STAGE E: Fable 5.2, effort high, Ultracode ON.
- WHY: stage E is the one check of every NUMBERS and LAW 1 line (G1-G6) — the strongest model's job.

# STATE AT 2026-12-09 ~03:30Z (10:30 PM ET 12-08) — THIS BLOCK WINS over everything below it (A179's hand-off)

- #738 head 24dd5a92 = G6 JOINED (its 3 test files + LESSONS 2026-12-09 + these notes); CI on 24dd5a92: 11/11 GREEN
  (the whole-suite check of the join). A docs-only commit after it records this line: read CI on the CURRENT head first.
- #738 (claude/nice-fermi-vwsjau) head 7be803ab: R-60 landed (2668bf89, CI 11/11), #756 MERGED into it (83b56373, the nine
  installers regenerated at v1.0.317, SF_MPXJ_REF=163d1942…), session13 notes (7be803ab). CI on 7be803ab: 11/11 GREEN.
- #756 (ADR-0565, every printed sheet carries the CUI marking) MERGED by A179 on the operator's yes (R-62): main @ 59ca3053, squash
  tree == green head 8c22741c's tree; main's CI #2204 and installer-smoke #915 GREEN. A Codex review (started when the draft was
  marked ready, finished after the merge) left ONE P1: Firefox / Safari ignore @page margin boxes — the documented LIMIT (A178's CUI
  ruling 8). Taken to the operator (question 1 below).
- G6 / Pe: DONE and JOINED by A179 (R-68). Three NEW test files (tests/reports/test_onepager_deck_render.py,
  tests/lodestar/test_lodestar_deck_page.py, tests/web/test_onepager_deck_render.py; 31 tests): built, first verify + 2 fix
  rounds (R-65 closed the CUI-only CLASS), second verify + 1 fix round (R-67, K = 1), final re-verify. PRODUCT CLEAN in every
  check (the last oracle: 1428 checks, 0 faults); every named mutant red. The lead made the browser module's R-56 and K = 1
  sentences true on the merged tree (#756 fixed the no-slide middle sheets). Read session13/S13-lead.md's LAST lines for the
  join's runs and the pushed head; CI on that head is the whole-suite check (ADR-0564 decision 7).
- STAGE E backlog from G6 (costed, R-68): LODESTAR's printed strips' LEGIBILITY on paper is held by no test (print-color-adjust
  and ink on ground — mutants N6a / N6b / N6c survive; today every sheet is legible) — extend STAGE-E-G5's L10, ~30 min;
  Polaris²'s every-text contrast sweep in C2 (V3, ~1 h).
- Rulings R-61 … R-68: `session13/LEAD-RULINGS-A179.md` (with A178's R-27 … R-60, A177, A176 — they override every brief).
- THE OPERATOR ANSWERED ("1. Y 2. N", R-69): (1) YES — a POLARIS fix so a print from a browser that does not paint @page margin
  boxes (Firefox / Safari) gives ONE marked sheet saying print from Edge or Chrome, fail closed: ADR-0566, v1.0.318, branch
  claude/polaris-print-guard-non-chromium from main 59ca3053. BUILT, verified twice (PASS, PASS), re-run by A179 and
  PUSHED as DRAFT PR #757 (head d54ec39e after a test-only fix: the shipped-static census pin 79 -> 80 for printguard.js).
  At A179's stand-down its CI was green but for one test job still running and macOS py3.10 'not acquired by Runner' (0 steps):
  re-run that job ONCE when the run completes (the operator's standing OK; tell them). NEXT: subscribe to #757; read its CI; when green, mark it ready, wait ~6 min
  for the Codex review, then squash-merge (the lead's job, R-69); then #738 merges main (rebuild its wheel + nine installers)
  and re-runs its print files — #757 adds a print guard that hides page content in a non-Chromium print (Pj's sheets too). Merging it: the lead, when its gates
  hold (the operator's standing ask). (2) NO — the Polaris² export record's "cui" in an UNCLASSIFIED session (R-66) stays a
  RECORD.
- RECORDS for the operator (not yet asked): R-35, R-40 (swap time 1.975 s -> 4.722 s), R-44's cost, the new words (STAGE-E-G5.md,
  W1-W6), web/i18n.py :1008 (the Spanish marking lacks "No"), "121 rows", R-55's records; NEW from A179: the workbook's print
  header / footer says CUI in an UNCLASSIFIED session too (reports/xlsx.py :69-78, over-marking); the CLI exhibit pack
  (exhibits/report_html.py) carries no marking at all (latent: `--inputs` exits 4 until the CP-basis engine lands); the studio
  footer reads "LODESTAR 2.4.0" at H6 (stage F's bump).
- BACKLOG for stage E (costed): C2's POLARIS² every-text contrast sweep (~1 h; V3 survives, disclosed); CUI-r64-v's reader nit
  (first-run alpha); the A0923 items carried by earlier rulings.

# ENVIRONMENT (this machine type; A179 paid for each)
- `pip install -e '.[dev,browser]'` brings Playwright 1.65.3, which cannot launch here: `pip install 'playwright==1.63.0'`
  (Chromium 158 at /opt/pw-browsers/chromium-1243). CI runs Chrome 159.
- CI's font set: `apt-get update; apt-get download fonts-ipafont-mincho; dpkg -x <deb> $B/scratch/PjCI-fix/fonts/mincho`, then
  `session12/notes/PjCI-fonts-ci3.conf.txt` with B re-pointed -> `FONTCONFIG_FILE=…/fonts-ci3.conf`.
- The container restarted THREE times in A179 (about every 1-2 h). /tmp, the worktrees and pip survive; workflows stop. Resume:
  `Workflow({scriptPath, args, resumeFromRunId})` — finished agents come from cache; a stopped agent re-runs from its notes.
- A newer push cancels the older CI run (one concurrency group per ref). Marking a draft ready starts a Codex review: wait for it
  (~6 min) before a merge, or read it after.

# THEN (R-48's order, unchanged): stage E (Fable: every NUMBERS / LAW 1 line G1-G6; ruling 16; ZF-09's final word; the slack
numbers on the real pair) -> stage F (the version bump: LODESTAR 2.5.0, the installers, the README / USER-GUIDE lines R-52 (7)
lists, the records above). How to talk to the operator: begin with "YOU DO:" and the one thing they must do. Times in ET.
