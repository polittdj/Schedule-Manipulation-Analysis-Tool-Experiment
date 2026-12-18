# WP4 — RETURN (user documents true for LODESTAR 2.5.0; lead A186, session 20)

Tree: /tmp/claude-0/s/633146967856/scratchpad/build/wt/WP4 @ 419c1e0. Patch (4 files, docs only, 0 bytes under src/):
/tmp/claude-0/s/633146967856/scratchpad/build/patches/WP4-on-419c1e0.patch. Notes (every probe and its printed result):
/tmp/claude-0/s/633146967856/scratchpad/build/notes/WP4.md. Probes: /tmp/claude-0/s/633146967856/scratchpad/build/runs/WP4/s/.
Nothing committed, nothing pushed, /home/user/b738 not edited.

## The freeze holds
- lodestar/README.md is NOT an archive member (not in build_lodestar.py; no .md in the pyz). After the edits
  `python tools/lodestar/build_lodestar.py --check` -> "lodestar/LODESTAR.pyz is current (2,016,613 bytes)"; sha256 still
  4f34c4f2e4e2b186e234f0bb6815053b8711f69e6b569e402268a35b5c55cf1b; `git diff --name-only -- src` empty.
- The root README.md is the WHEEL's long description (pyproject `readme`): its bytes reach the wheel's METADATA. The embedded-
  wheel lockstep skips dist-info by design, so nothing goes red; WP-6's wheel + installers rebuild carries it.

## What changed (each sentence re-derived: run the archive / render the page / read the code — notes list each probe)
lodestar/README.md
- Intro and Timeline: a schedule (.mpp or its XML) is read; a long list makes a few slides.
- Compare: R3's per-file headings (`Prior Stage (Text2)` / `Current Phase (Text2)`), the "named differently" notice, the
  `Duration (d = 8 h)` heading on page, Excel and slide (P13).
- Restore: "every slide of a deck"; ":54 the rows the slide left off" -> "the rows a date window left off the slide" (P12:
  alt-text-only restore of a windowed export brings 59 of 300); the restored-shading sentence (RESTORED_SHADING); a new
  paragraph: 20 MB, nesting 64, rows 1,048,576, width 16,384, grid 20,000,000 — refused by name, page untouched (P16, P17, code).
- 2.1 paragraph: 2.5 list exports as 2.2/2.4; a schedule's pptx/pdf refused ("format 4; this program reads format 1"), its
  xlsx an empty slide (P5c, 2.1.0 = 64643f3).
- NEW "Opening a 2.5 export in LODESTAR 2.2 or 2.4" — MEASURED on the released archives (2.2.1 aaea250, 2.2.2 92d6427,
  2.4.0 bb33bd2; identical results in all three): list exports restore (pptx/xlsx/pdf, Timeline + Compare); a 6-slide deck
  comes back whole but is drawn on one slide, 107 drawn / 193 left off by name; a schedule export is refused "Nothing
  restored from …: the record is format 4; this program reads formats 1 and 2."; a record-less schedule pptx is rebuilt from
  its shapes with its one-day tasks as milestones (6 milestones / 0 activities; 2.5: 6 activities). No 2.2.x number spelled.
- The slide paragraph: "never split onto a second slide … last rows off … Split such a list" was FALSE in 2.5 (P3: 300 rows ->
  6 slides, nothing left off) -> the deck: 5-pt rule, "slide k of n", "(continued)" (P19), ‹ › pager, PPTX/PDF/Print carry
  every slide; the date window; a link across slides is not drawn and named (P18).
- Print bullet: the nothing-to-print sheet (P20); the not-loaded sheet (P7); its limits from R-201 — after the 3 retries only
  the Print button asks again, Ctrl+P keeps the sheet until Print or reload (P7 a3/c); an answer that never comes leaves the
  button waiting (P7b: window.print not called in 15 s); PRT-V TEXT 2 — two sheets, one strip each, on A6 from 140 % and
  A5 at 200 % (P7c). "Selection only" text kept as it was (lane P's, unchanged by 2.5's PRT).
- What you need: the false "Python 3.10 or newer — nothing else" fixed: Java 17+ (pin / JAVA_HOME / PATH / jre beside /
  install folders, full paths only — code) and the mpxj folder beside LODESTAR.pyz; the Save-As-XML way round (page words).
- Start it: keep mpxj with the folder.
- Desktop shortcut: "measured on Linux with 2.2, 2.4 and 2.5" (P6); `--shortcut` "starts LODESTAR as well" (P6: served 200).
  The icon-cache sentence keeps its UNVERIFIED wording, untouched.
- Excel list: 20 MB; rows outside 0002-01-01 … 9998-12-31 skipped by name (P4).
- NEW "A schedule (.mpp or MS Project XML)": the fields (page's SCHEDULE_HELP), driving slack + ADR-0554's verbatim sentence
  (CONTRACT §F item 2), the converter pin and its limits (P1, P21, P22; Java options and Windows ACLs from code/CONV),
  SF_MPXJ_HOME refusal (P21), 64 MB / 200,000 tasks / 5,000,000 elements / UTF-8 only / dates (P4, P17).
- "Your data stays on this computer": the FALSE "serves its pages only to this computer's own browser" replaced by the
  exposure in plain words (P8: another local program loads a file, reads the state and a PPTX, switches the marking,
  retitles, quits LODESTAR); another site's form refused (P15); the browser's own features and the page's opt-outs (P8 +
  code; Edge/Chrome honouring them UNVERIFIED, said so); the FALSE "live only in memory" fixed: the .mpp temp copy, its
  removal, the 5-minute sweep, a forced kill says nothing, names on Quit (P9 + code). The marking sentence kept verbatim.
- NEW "Limits of 2.5" — one sentence each, the R-194 / R-197 OUT items a user can meet: OLD-2 (old browsers; server half
  measured P15, the browser half UNVERIFIED and said so), OLD-1 (P11b: 16,000 chars 5.5 s, 32,767 about 20 s; 2.4.0 18.8 s),
  OLD-7 ("1 swimlanes", seen P4), R-9 (P5d: pptx/pdf vs xlsx order), OLD-3 + OLD-4 (code) + OLD-5 (P23: 400 digits -> 500,
  also on 2.4.0, session kept), X-2 (sweep at now+301 s removes a fresh folder), ruling 16 not in 2.5 and ruling 18 = 2.6.
root README.md: Step 10 item 5 (Python-only false for .mpp); the troubleshooting row (CONV-3: SF_MPXJ_HOME makes LODESTAR
  refuse every .mpp — P21).
docs/USER-GUIDE.md: POLARIS² One-Pager "last rows off … Never a second slide" was FALSE (P14: POLARIS² 300 rows -> 6 slides,
  PPTX 6) -> the deck; R4's date bound on POLARIS²'s pages (code: shared set_today / risks / rows); lane X's Excel/Word marking
  sentence in "Exporting to Excel and Word" (pinned behaviour: test_workbook_marking green); LODESTAR's Python-only line,
  ":354 Print (the slide alone …)" (STAGEF-087), and a LODESTAR 2.5 paragraph.
docs/DESIGN-SYSTEM.md: "Never a second slide" and "a list past capacity leaves its LAST rows off" were false -> the Deck
  (build_deck / paginate, slide_of, CONTINUED, ON_SLIDE_REASON); "LODESTAR no longer loads Polaris²'s … scripts" now names its
  ONE exception, printguard.js, first script of both heads (P24; ADR-0569 amends ADR-0543); the done tones `--lane-N-done` /
  `--viz-N-done` (the +12 / +37 token lines vs main were unrecorded — B-DS).

## Tests that read these docs — all green, none edited
405 passed, 43 xfailed (all pre-existing xfails, no XPASS), 0 failed, 124 s: test_lodestar_surface_uid, test_lodestar_pyz,
test_docs, test_audit_20260923_{tst,doc,cui,web,imp}, test_operator_kit, test_workbook_marking, test_precommit_blocklist,
test_dd_line_ledger, test_launch_sequence, test_onepager_bar_ink, and test_lodestar_frame_browser's two copy-census tests.
"Version 2.5.0." kept; no 2.2.2 / 2.2.1 / 2.2.0 / 2.1.0 anywhere; the LibreOffice sentence and its context untouched; no
"every export … marking" sentence; no remote link added (`git diff | grep http` empty).

## UNVERIFIED (not settled by me; stated so, or kept out of the docs)
- ADR-0554's SSI figures (3,181 / 3,163 / 11 / 7) are carried verbatim as the contract owed them — ADR-0554's numbers, not
  re-run here; the two-decimal / half-away / never −0.00 part was run on the archive's module.
- The Print button printing the not-loaded sheet in the LOST case, and "10 presses -> 10 sheets": PRT-B / PRT-V testimony
  (I measured the hung case, the healed case and the button's ask, not the button's sheet after a lost answer).
- "(continued)", a cross-slide link and the pager rendered on POLARIS²'s page: shared module, measured on LODESTAR only.
- Windows / macOS: the console-close sweep path, the .lnk icon refresh, the Task-Manager kill, macOS ACLs (README says macOS
  "not tried").
- Edge / Chrome honouring translate="no" / writingsuggestions=false on a loopback page (README says "has not been checked").
- ZF-08 (a date box's 4th Tab stop without a focus ring, STAGEF-055): not measured; NOT added.
- OLD-9 (a one-slide list on screens wider than ~1436 px): which program and what it looks like is not established in the
  record (A178 R-55 speaks of POLARIS²'s H5 full screen; EF-SCOPE files it under lodestar_studio.css); NOT added.
- E-08-T3 (R-197 (2): a PATH `<base>/link/../bin` names a java that does not exist as "can be changed by another user"):
  NOT reproduced in two tries on the frozen archive (the .mpp was read both times); NOT added — the ADR (WP-5) carries it.
- R-7, R-8, R-10 (record-key echo; a 4,301-digit / non-ASCII row number -> 500; a 3,000-deep alt text): reachable only
  through a crafted file; NOT measured, NOT in the README (ADR-0570's limits carry them). R34-4, left_off_block, P-7: no user
  can meet them; not in the README.
- STAGEF-002's developer details (SIGQUIT / SIGUSR1 as hard kills; a kill -9'd converter blamed on the file; the
  java -version child outliving LODESTAR): not operator-level, not measured, not added.

## Findings
- NOTE (pre-existing, NUMBERS-adjacent, outside my files): a list cell written as TEXT "1/15/0001" is read as 2001-01-15 and
  "1/15/0099" as 2099-01-15 (`reports.onepager.parse_date`, the same on the released 2.4.0 archive; "0001-01-15" ISO is year 1
  and is skipped by R4's bound). So a text date of years 0002-0099 in m/d/yyyy is drawn 2,000 years late with no word. Excel
  itself cannot hold such a date as a date, so only a text cell reaches it. Not disclosed anywhere I read; NOT put in the
  README (not ruled). Measured: P4 ("Far past" row) and a direct call on both trees.
- TEXT (fixed here): the five false sentences — README "Python 3.10 … nothing else", "never split onto a second slide /
  last rows off", "serves its pages only to this computer's own browser", "live only in memory", USER-GUIDE / DESIGN-SYSTEM
  "Never a second slide" and "LODESTAR no longer loads Polaris²'s … scripts".
- TEXT (not mine, frozen): the rail's Print sentence (lodestar_studio.py :2133) still does not name the not-loaded sheet
  (PRT-V TEXT 1's src half) — an archive member; the README now says it.
