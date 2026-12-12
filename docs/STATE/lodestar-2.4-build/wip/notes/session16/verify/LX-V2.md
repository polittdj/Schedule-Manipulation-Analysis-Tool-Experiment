# LX-V2 notes (verifier 2 of 2, lane LX) — SECOND RUN, session 16 (lead A182), started 2026-12-11 00:04Z
(The first run's notes are kept at the foot, verbatim, under "PREDECESSOR". Its scratch and the operator's .mpp are GONE: everything
it measured on that file is "carried, not re-run"; everything else below is VERIFIED BY RUNNING in this container.)
T = build/wt/LX (detached 2c32671f, the lane STAGED). I edit no tracked file. Scratch: build/scratch/LX-V2/.
## done
- read _COMMON-S16, STAGE-RULES, LEAD-RULINGS-A181 WHOLE (R-74..R-100; R-77, R-89, R-92, R-97 bear), LEAD-RULINGS-A182 WHOLE (R-101..R-104),
  lanes/LX.md + both amendments, LX-B / V1 (md, json, RETURN) / FIX1 / RV1 / the predecessor's LX-V2.md (all testimony), the whole
  `git diff HEAD` (11 files, 476+/32-), both new test modules.
- import trap: `cd T; PYTHONPATH=T/src:T/tests python -c "import schedule_forensics as s; print(s.__file__)"` ->
  /tmp/claude-0/s/194192913051/scratchpad/build/wt/LX/src/schedule_forensics/__init__.py
- tools: Python 3.13.18, real 3.10.20, openpyxl 3.1.5, LibreOffice (soffice), pdftotext, 4 cores.
- copies: scratch/LX-V2/pre (git archive 2c32671f) and post (T's tracked tree); archive built in each COPY:
  pre sha256 ae3c69fb… == T's committed lodestar/LODESTAR.pyz; post 693da9cb… (59 members each).
## ITEM 1 — the original defect, MY reproducer, the ARCHIVE as a program under python3.10 -I (VERIFIED BY RUNNING, 00:08-00:10Z)
(`scratch/LX-V2/probes/lsdrv.py` driver, `gen_inputs.py`, `ls_v2.py <pre|post> <port>`, readers `hfread.py`, `ls_analyze.py` ->
run/ls-analyze.log; exports kept under run/pre, run/post with manifest.json.) Inputs neither V1 nor the lane's tests use: Excel lists
written by OPENPYXL (K=1; 260 rows -> K=2), a Compare of openpyxl lists at K=1, a Compare of two 400-task schedules (K=7, 13 sheets),
and the COMMITTED native `00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp` through the Java bridge (mapped Text9 / Flag7 — the twin has no
Flag13 / Text4, R-101; 7 sheets). File names and titles hold the five marks and the sentinel. Marking by the real POST /marking:
cui -> unclassified -> cui -> unclassified; the strip sentence read from /api/state at every step.
- PRE (archive sha ae3c69fb… == the committed pyz): 44 workbook exports; ALL say ADR-0113's words, the 22 of the UNCLASSIFIED steps
  included (strip there 'Unclassified • no CUI controls asserted') — DEFECT REPRODUCED.
- POST (693da9cb…): 22 of 22 UNCLASSIFIED workbooks: every sheet's WHOLE `<headerFooter>` block == the block I typed for the
  UNCLASSIFIED sentence (1 / 6 / 7 / 11 / 13 sheets); 22 of 22 CUI workbooks BYTE-IDENTICAL to pre's; in the 22 only
  xl/worksheets/* moved and only inside headerFooter. OPENPYXL's own parse (44 of 44): centre section of odd header and odd footer
  == the words; NOTHING in left / right, no even / first header or footer, differentFirst / differentOddEven unset, on every sheet.
  PPTX 20 / PDF 20: every slide / page carries the session's strip twice and never the other (K = 1, 2, 7); byte-identical pre == post.
  Both programs: exit 0, nothing left in cwd / HOME, 5 console lines, no feed text in the console log.
- CARRIED, NOT RE-RUN (the operator's own .mpp is gone): the predecessor's 24 exports on the operator's route (Text4 / Flag13) and its
  12 restores. The committed twin stands in above.
## LENS (a) — what a spreadsheet program PRINTS (VERIFIED BY RUNNING, 00:10-00:15Z)
- LODESTAR (`probes/lo_print.sh`, `lo_pages.py` -> run/lo-ls.log): LibreOffice printed the 22 post workbooks of steps cui +
  unclassified (list K=1 / K=2, .mpp schedule, Compare K=1 / K=7, both templates) to PDF; pdftotext PER PAGE: 302 pages, on 302 the
  FIRST and the LAST line are the session's words, the words appear exactly twice, the other marking on none (the 13-sheet Compare:
  77 pages — sheets that run over several pages carry it on every one, odd and even).
- first / even variants: every sheet's WHOLE headerFooter block equals the typed block (no attribute, exactly oddHeader + oddFooter);
  openpyxl reads differentFirst / differentOddEven unset, evenHeader / evenFooter / firstHeader / firstFooter empty — so the odd
  pair is the only header a sheet has, and OOXML applies it to every page. No sheet can carry a first or even header the lane did not set.
- POLARIS² call sites RE-COUNTED by syntax tree (`probes/pol_callsites.py` -> run/pol-callsites.log): 42 `_export_response(...)`
  calls in 41 route functions = 41 routes (`/export/{fmt}/mission` has two); none outside a route; `render_xlsx` is called NOWHERE
  else in web/app.py. (V1's 42 confirmed; the app object lists 43 /export/ paths, 2 of them pptx-only.)
- POLARIS² ALL 41 routes (`probes/pol_v2.py <root> <tag>`, `pol_analyze.py` -> run/pol-analyze.log): `create_app()` with NO injected
  state, Project2 + Project5 + one-pager lists (a hostile file name) + an asked question; marking flipped MID-SESSION by the real
  POST /settings: CLASSIFIED -> UNCLASSIFIED -> CLASSIFIED -> UNCLASSIFIED; the page's strip read at every step. 164 of 164 HTTP 200.
  PRE (2c32671f copy): all 164 say ADR-0113 (82 in an UNCLASSIFIED session: the defect, on all 41 routes). POST: 82 UNCLASSIFIED —
  every sheet's whole block == the typed UNC block, only headerFooter moved vs pre; 82 CLASSIFIED byte-identical to pre; step 2 ==
  step 0 and step 3 == step 1 byte for byte (41 + 41); openpyxl agrees on all 164 (1..11 sheets). No feed text in any block.
- ITEM 4 (.docx, not this lane's): 39 routes x 2 markings: word/header1.xml and footer1.xml say 'CONTROLLED UNCLASSIFIED INFORMATION
  (CUI)' in BOTH markings; bytes pre == post (78 of 78).
- POLARIS² printed (run/lo-pol.log): the 82 workbooks of steps CLASSIFIED + UNCLASSIFIED (all 41 routes) through LibreOffice:
  560 pages, 560 with the session's words as first AND last line, twice, the other marking on none.
- NOTE Na (found by openpyxl's reading of the cells, pre-existing, NOT the lane's file): POLARIS²'s One-Pager workbook carries the
  record sheet "LODESTAR" whose row `marking` says `cui` in EVERY session (`reports/session_payload.py`:
  `getattr(st, "unclassified", False)` — POLARIS's SessionState has no such field). After this lane an UNCLASSIFIED POLARIS session's
  workbook prints "Unclassified • no CUI controls asserted" on that very sheet above a cell that says `marking | cui`
  (run/pol-post/1-unclassified--export_xlsx_onepager). Over-marking direction (restored into LODESTAR it RAISES to CUI and says
  so); the same disagreement already exists in POLARIS's PPTX (strip Unclassified, record cui). LODESTAR's own workbooks agree
  (header UNC + `marking | unclassified`; header ADR-0113 + `cui`).
## LENS (d) — Excel's header codes as a sink (VERIFIED BY RUNNING; `probes/hostile_d.py` under python3.10 -I from the POST archive)
- NO SESSION CAN PRODUCE these: both call sites hand a module constant (`htmlkit.UNCLASSIFIED_MARKING`) or None. Fed directly:
  `&P of &N &D &T &F &A &Z`, `A && B`, `&"Arial,Bold"&14BIG &KFF0000red &B&I&U&S&X&Y&E`, `<b>x</b> > "q" 's ]]> &amp; &#38; &lt;`,
  the five marks + the sentinel, `&L left &C mid &R right`, `ends in &`, `a &&& b &G &12 &+ &- &[Page]`, the real sentence.
  Each `&` is doubled then XML-escaped (raw blocks in lod/in/manifest.json). LibreOffice PRINTS each one LITERALLY as typed, header
  and footer, on 4 of 4 pages (3 pages of a 130-row sheet + a second sheet): no page number, date, file name, font change or
  section split. openpyxl does not un-double `&&` (it shows the raw text) and mis-splits `&&R` as a right section — openpyxl's
  parser has no `&&` rule (ECMA-376 §18.3.1.39 has); it reads the lane's REAL blocks (no `&` in the sentence) exactly.
- INSTRUMENT TEETH (two controls doctored by hand): `<headerFooter differentOddEven="1">` -> LibreOffice marks 2 of 4 pages;
  `differentFirst="1"` -> 3 of 4. So the per-page reading CAN fail, and it reported 0 bad pages of 862 above.
- edges (unreachable): "" -> `&C` and no words (V1's N2 stands); 300 characters are written whole (Excel's limit is 255);
  a control character (\x0b) is written RAW by `_esc` (the sheet XML would then not parse); a newline is kept.
- UNVERIFIED: real Microsoft Excel (none here).
## LENS (e) — R-97's order rule MEASURED on this tree (`probes/e_probe.py <pre|post>` -> run/e-probe.log; archive, python3.10 -I)
- E-14-F1's ground: a CUI workbook export, its record's `today` cell re-typed `2/7/2025`, restored in an UNCLASSIFIED session ->
  HTTP 500, the list IS on the session, strip 'Unclassified…'. The workbook exported next: PRE "ADR-0113 (CUI)"; POST "UNCLASSIFIED
  sentence". E-14-F2's ground: CUI session with a Compare pair; an UNCLASSIFIED Timeline export restored (303) -> strip Unclassified;
  the Compare workbook of the same two CUI lists: PRE ADR-0113; POST the UNCLASSIFIED sentence. So on this tree (lane S absent)
  lane X REMOVES the over-marking that masked both bugs: R-97's order (S first, or together) is backed by measurement.
- WHAT LETS A CARRY-IN WITHOUT LANE S GO UNNOTICED: nothing in lane X's two test modules names the dependency — all 12 tests are
  green on THIS tree, where F1's ground under-marks a workbook. A JOIN test is missing: "a CUI record whose restore fails (the
  re-typed date) leaves NO workbook that says Unclassified over its list" — red on this tree, green only with lane S's E-14-F1 fix.
## LENS (b) — the marking read PER REQUEST (VERIFIED BY RUNNING)
- LODESTAR (`probes/b_ls.py` -> run/b-ls.log; T's source in-process, the builder slowed 1.5 s by a patch in the probe only):
  POST /marking sent DURING the export is answered 1.5 s later, AFTER the export's reply (GET and POST both hold `st.lock`); the
  workbook of that export carries the marking the session had when it began, header and the record's `marking` row AGREE
  (ADR-0113 + cui; UNC + unclassified); the next export follows the flip. V1's N3 (the flag read twice) is UNREACHABLE: both
  reads sit under the session lock (executed, both directions). Undo / redo of the switch: the workbook follows each
  (UNC -> undo ADR-0113 -> redo UNC). Two sessions in one process stay independent in both directions.
  Seen, not the lane's (lodestar_actions.py, pre-existing, by design of the one-button form): a POST /marking with a word that is
  neither `cui` nor `unclassified` TOGGLES the marking.
- POLARIS² (`probes/b_pol.py` -> run/b-pol.log): POST /settings DURING a slow One-Pager export (tables built, response not yet
  written) is answered at once (no session lock); the workbook then carries the marking the session has WHEN ITS BYTES ARE WRITTEN
  = the page strip at that moment (CLASSIFIED->UNCLASSIFIED during: UNC; UNCLASSIFIED->CLASSIFIED during: ADR-0113 — never
  "Unclassified" under a session that is CUI at delivery). `_cui_marking(session())` is ONE read, so class and words cannot split.
  A launch that loads a saved UNCLASSIFIED setting: strip UNC, first workbook UNC; re-marked CLASSIFIED: ADR-0113; the NEXT launch
  (saved CLASSIFIED): ADR-0113. An unknown classification word (`PUBLIC`) -> CUI from either marking. Two apps, two states:
  independent in both directions.
## LENS (c) — every other producer of a workbook or a header (VERIFIED by grep + by running, 00:19Z)
- `render_xlsx` callers in src: web/app.py `_export_response` (1), lodestar/server.py `_get` (2: risks template, the loop),
  web/lodestar_actions.py `_workbook` (the page's example list — fed to `load_list` / `load_compare`, never served; in an
  UNCLASSIFIED session the list it loads is then EXPORTED through the loop and says UNC — run, break-post.log).
  `headerFooter` / `oddHeader` are written by reports/xlsx.py alone; zip writers in src: xlsx.py, pptx.py, docx.py — no other writer
  of an `xl/` member; no JavaScript builds a workbook (panelkit.js fetches the server's /export URL and saves that blob). So NO
  producer can run in an UNCLASSIFIED session without the marking, and NO caller hands a marking in a CUI session (both call sites:
  `text if <unclassified> else None`; measured: 82 + 22 CUI workbooks byte-identical to pre).
## LENS (f) — the sentences fixer 1 corrected, each MEASURED at this head (00:18Z)
- tour ("The pages, every PowerPoint and PDF, and the Excel files' printed header and footer carry the CUI marking until you switch
  it."): served by the POST archive under 3.10 (pre served "…the Excel exports always keep it."); TRUE — item 1 measured page strip,
  PPTX, PDF and all four Excel downloads following the switch through four steps.
- switch title "Switch the marking of the page, PowerPoint, PDF and Excel": served by the POST archive; TRUE (same measurement).
- lodestar/README.md :194-196 "…and all of them follow": TRUE (list, compare, template, risks-template; PPTX; PDF).
- README.md :400-405: Word = CUI header + footer in every session (39 routes x 2 markings); Excel follows the session (41 routes x 2);
  the One-Pager PowerPoint carries the page's marking (measured: CUI strip x2 / UNC strip x2). TRUE.
- docs/DESIGN-SYSTEM.md :223-225, :359-362: TRUE (the title holds the quoted words; None -> the CUI header).
- ANY OTHER shipped sentence that says the Excel export always keeps CUI: `git grep` over the whole tree (docs, src, the vendored JS,
  lodestar/, README) — NONE in a shipped file. Left, and known: the toast "Marked {word} — the page bars and every PowerPoint now
  carry it." (web/lodestar_actions.py, lane S's file: incomplete, not false); test COMMENTS now false
  (tests/lodestar/test_lodestar_frame_browser.py: `_OVERCLAIM`'s comment and
  `test_no_lodestar_copy_says_the_marking_reaches_every_export`'s docstring say "the Excel exports keep their fixed CUI header");
  history (ADR-0539 / 0540 (a) / 0543, HANDOFF-ARCHIVE, the 2026-09-23 audit: records of their day, the ADR at close-out supersedes).
## ITEM 2 — the smallest true fix (the whole `git diff HEAD` read: 11 files, 476+/32-)
- src: 5 files, 52+/16-: xlsx.py (`_header_footer`, the `marking` keyword, `_sheet_xml`'s second argument, one comment), server.py
  (`_get`'s two call sites), app.py (`_export_response`), the title, the tour sentence. No other behaviour moved: CUI exports are
  byte-identical on 104 workbooks + 78 .docx + 20 PPTX + 20 PDF (pre vs post). No existing assert deleted or loosened (one pin moved
  BY NAME: SWITCH_TITLE, its old value in the comment; `_title_problem` untouched). Added lines hold no open / subprocess / socket /
  log / print / import (grep of the `+` lines: empty); the header takes a module constant; the program left nothing in cwd / HOME.
## ITEM 5 — what a user does today (run/break-post.log; the POST archive under 3.10)
- the UNCLASSIFIED template dropped back as a list: 303, 6 items, a slide; the UNCLASSIFIED risk template dropped as risks: 303,
  4 risks; the UNCLASSIFIED workbook restored into a fresh CUI session: 303 and the re-export is BYTE-IDENTICAL to the restored
  file; the example list in an UNCLASSIFIED session exports UNC. (That restore lowered the marking with the banner saying only
  "List cleared." — E-14-F2, lane S's.) LibreOffice opens and prints all 126 workbooks. Nothing found broken.
## ITEM 6 — TEETH (`probes/mutants.py list | run ID…`: each mutant a (file, old, new) replacement applied to the COPY scratch/LX-V2/mut,
one at a time, the copy restored after — `diff -rq post/src mut/src` empty; log run/mutants.log, 00:21-00:24Z)
- THE BUILDERS' 12 (LX-B's 11 + its run-2 m7), RE-CREATED FROM THEIR DESCRIPTIONS: B-mA, B-mB_ls_loop, B-mB_ls_risk, B-mB_pol, B-mC_ls,
  B-mC_pol, B-mD, B-mE, B-mF, B-mG_ls, B-mG_pol, B-m7 — 12 of 12 RED BY NAME. FIXER 1's two (V1's V7 "read once at create_app", V11
  "config copied at create_app"), re-created from V1's JSON: both RED in BOTH tests of test_workbook_marking_per_request.py.
- MINE (12 with the two survivors below): W2 (LODESTAR: the template handed the strip sentence in a CUI session), W3 (footer keeps CUI, header follows), W4
  (differentFirst=1 on the marked block), W5 (differentOddEven=1), W6 (POLARIS reads the SAVED settings file, not the session), W7
  (risks template: test inverted), W8 (the workbook's TITLE in the header's right section), W9 (LODESTAR: the first Unclassified
  marking kept for later exports), W10 (the writer's DEFAULT under-marks), W11 (POLARIS: "Unclassified" whenever no schedule is
  loaded) — these 10 RED BY NAME.
- SURVIVORS: **W1a** (`if renderer is render_xlsx and stem.startswith("one-pager")`: the other 38 POLARIS routes keep the ORIGINAL
  DEFECT) and **W1b** (the WORST direction: every route but the One-Pager's three prints "Unclassified" in a CUI session) pass
  test_workbook_marking (10), test_workbook_marking_per_request (2), test_exports (17). BEHAVIOUR (`probes/w1_behaviour.py`,
  run/w1-behaviour.log): "[mutW1b] session CLASSIFIED: page strip CUI | /export/xlsx/analysis/Project5 header: 'Unclassified • no
  CUI controls asserted' | /export/xlsx/trend: 'Unclassified • no CUI controls asserted'"; unmutated: "ADR-0113 (CUI)" for both.
  CAUSE: every test that reads a POLARIS workbook's header fetches one of the One-Pager's three stems; `git grep` finds the
  header's words (oddHeader / headerFooter / the ADR-0113 sentence) in exactly three test files. 38 of the 41 routes R-92 told the
  lane to "show each in both markings" are shown by probes only, held by no test.
- W1b AGAINST THE WIDE SET (00:24-00:44Z; `probes/wide.sh mutW1b run/wide.txt run/wide-W1b.txt`: the standing copy mutW1b, one
  pytest process per file): the 85 test files that fetch a POLARIS export (`/export/xlsx`, `/export/{fmt}`, `_export_response`;
  browser-named and tests/lodestar files left out — LODESTAR's server is not mutated) — 82 files green; reds in 3 files, 9 tests,
  and the SAME 9 are red on the UNMUTATED copy (run/wide-base.txt: 3 test_audit_20260923_cpm + 5 test_ssi_path_page_slack — my
  partial copy has no 00_REFERENCE_INTAKE — + the named env-only `…performance_tile[jarvis]`). So W1b SURVIVES every one of them.
- W1a wider (run/w1a-wide.txt): + test_app (32), test_export_endpoints (7), test_coverage_app_extra (26), test_airgap (5) green;
  test_audit_findings.py's two `test_hook01_*` reds are the git hook's — the SAME 2 red on the unmutated copy (2 failed, 19 passed). W1a SURVIVES.
## ITEM 7 — the gate on T (00:47-00:52Z; `probes/gate.sh` -> run/gate-results.txt; statics run by hand)
- `python -m ruff check .` All checks passed (rc 0); `python -m ruff format --check .` 2289 files already formatted (rc 0);
  `python -m mypy src/` Success: no issues found in 195 source files (rc 0); `bandit -q -r src` rc 0.
- one file per pytest run: test_workbook_marking 10 passed · test_workbook_marking_per_request 2 passed · test_exports 17 ·
  test_record_2_2 22 · test_onepager_deck_exports 30 · test_export_endpoints 7 · test_app 32 · test_lodestar_server 197 ·
  test_lodestar_py310 11 (real 3.10.20) · test_lodestar_frame_browser 49 · test_lodestar_pyz 2 failed / 34 passed = the EXPECTED
  lockstep reds (…byte_identical_to_a_fresh_build, …members_are_exactly_the_allowlist…): REBUILD NEEDED.
- red before green RE-SEEN: the two new modules against the PRE source: 7 failed / 3 passed, and 2 failed; `_TODAY_SHA` == sha256 of
  the pre copy's `render_xlsx(_TS)` (9503e16b…, computed by me).
- T at the end: `git status --short` the same 11 staged files, `git diff` (unstaged) EMPTY; only ignored caches (.ruff_cache, .mypy_cache).
- the proxy refused www.google.com / redirector.gvt1.com a few times during my runs: other agents' Chromium and the repo's own
  Playwright tests of my wide run were up; my probes start no browser. Not attributed (R-98 N6 settled LODESTAR itself).
## STATUS (00:53Z): DONE — FAIL. 0 PRODUCT in the lane's code. 1 TEETH on a LAW 1 guard (T-W1: W1a / W1b survive — 38 of POLARIS's 41
workbook routes are held by no test). NOTES J1 (no test names the lane-S dependency), Na, Nb, Nc, Nd, Ne. TEXT X2 (the toast, lane
S's file), X3 (two test comments). T-X1 (RV1's) carried, not re-run. LX-V2.json and LX-V2-RETURN.md written.
## UNVERIFIED: real Microsoft Excel (print, its reading of `&&`); the operator's own .mpp (gone — the first run's 24 exports and 12
restores on it are CARRIED, NOT RE-RUN); Windows / macOS.

# PREDECESSOR (LX-V2, first run, session 15 — testimony; its scratch is gone)
# LX-V2 notes (verifier 2 of 2, lane LX, lead A181) — 2026-12-10
T = build/wt/LX (detached 2c32671f; M README.md, docs/DESIGN-SYSTEM.md, lodestar/README.md, lodestar/server.py, reports/xlsx.py,
web/app.py, web/lodestar_shell.py, web/lodestar_studio.py, tests/lodestar/test_lodestar_frame_browser.py; ?? the two new test modules).
I edit no tracked file. Scratch: build/scratch/LX-V2/.
## done
- read _COMMON, STAGE-RULES, LEAD-RULINGS-A181 WHOLE (R-77, R-92, R-97), lanes/LX.md + both amendments, LX-B / V1 / FIX1 / RV1 notes
  and returns (testimony), V1's JSON, the whole diff, both new test modules, xlsx.py whole.
- import trap: PYTHONPATH=T/src:T/tests -> .../wt/LX/src/schedule_forensics/__init__.py (printed).
- tools here: openpyxl 3.1.5 (an INDEPENDENT parser of Excel's header codes), LibreOffice, pdftotext, python3.10.
## in progress
- copies pre (git archive 2c32671f) / post (T's tree), an archive built in each
## ITEM 1 — the original defect, my reproducer on THE OPERATOR'S ROUTE through the archive (python3.10 -I)
(`scratch/LX-V2/ls_v2.py` + my reader `hf.py`; logs ls-pre.log / ls-post.log; archives built in copies: pre sha ae3c69fb… == the
committed pyz == 2c32671f's; post 693da9cb…). Inputs V1 did not use: the operator's own native .mpp (scratch evidence, read only)
through the Java bridge with Text4 = swimlane / Flag13 = include, uploaded under a file name holding the five marks and the
sentinel; two Excel lists written by OPENPYXL (Compare at K=1); a Compare of two 400-task schedules (K=7).
- PRE: 24 workbook exports; the 11 of the UNCLASSIFIED session ALL say ADR-0113's CUI words (strip there: 'Unclassified • no CUI
  controls asserted') — DEFECT REPRODUCED on the operator's route.
- POST: the 11 say the UNCLASSIFIED sentence; each sheet's WHOLE headerFooter block equals the block I typed (nothing else in it);
  13 of 13 CUI exports are byte-identical to pre's (every member's sha); in the 11 only xl/worksheets/* moved. PPTX and PDF of the
  same session carry the same marking (pdftotext / slide XML) in all 4 steps cui -> unc -> cui -> unc. exit 0, nothing in cwd / HOME.
- a LODESTAR export dropped on the LIST drop zone is refused by name (pre and post alike), session untouched.
- RESTORE (restore_probe.py -> restore-post.log, the real /onepager/restore/upload and /onepager-compare/restore/upload): 12 of 12 —
  .mpp list, Compare of openpyxl lists, Compare of two schedules (K=7) x workbook cui / unclassified x session cui / unclassified:
  HTTP 200, the record's marking is applied, the strip follows, and the NEXT workbook is byte-identical to the restored file
  (so the header and the record's own `marking` row never disagree after a restore).
## in progress: LibreOffice print -> pdftotext (lens), openpyxl's independent reading of the header codes
