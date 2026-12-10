# LX-B notes (builder, lane LX, lead A181) — 2026-12-10
T = /tmp/claude-0/s/563901153162/scratchpad/build/wt/LX (detached at 2c32671f, `git status --short` EMPTY at start: no predecessor edits)
## done
- read _COMMON-S15-BUILD.md, LEAD-RULINGS-A181.md (R-74..R-91), lanes/LX.md, STAGE-RULES.md, E-02-v1-RETURN.md / .json (testimony)
## in progress
- item 1: reproduce on the untouched checkout
- import trap proven: probe prints package: .../wt/LX/src/schedule_forensics/__init__.py
## Item 1 — REPRODUCED on the untouched checkout (scratch/LX-B/probe_repro.py; logs repro-ls.log, repro-pol.log)
- LODESTAR (schedule_page.built states t-excel, t-mapped [an MS Project XML schedule], c-excel-pair, c-mapped; marking flipped by
  the real POST /marking, the session's flag read back): /export/xlsx/onepager (6 / 7 sheets), /onepager-compare (11 / 13),
  /onepager-template, /risks-template — EVERY sheet, CUI and UNCLASSIFIED alike:
  ('&CCONTROLLED UNCLASSIFIED INFORMATION (CUI)', '&CCONTROLLED UNCLASSIFIED INFORMATION (CUI)').
- POLARIS² (create_app + TestClient; list uploaded by POST /onepager/upload and /onepager-compare/upload; UNCLASSIFIED set on
  ai_config as tests/web/test_onepager_deck_render.py::_polaris_state does — NOT through POST /settings): template 1 sheet,
  /export/xlsx/onepager 6, /onepager-compare 11: the same CUI header / footer in BOTH markings.
- ITEM 4 (.docx, POLARIS² /export/docx/onepager): word/header1.xml and word/footer1.xml = 'CONTROLLED UNCLASSIFIED INFORMATION (CUI)'
  in BOTH markings; source reports/docx.py `_CUI_BANNER` (:67) and its header/footer builder (:84). Recorded, not mine.
## QC-3 — what fell
- P-A "the marking reaches LODESTAR's workbook by a call site I may touch" — FELL. render_xlsx's LODESTAR callers:
  lodestar/server.py `_get` (`_EXPORT_MEDIA` loop: onepager / onepager-compare / onepager-template; and /export/xlsx/risks-template)
  — the only place the session's sentence exists (`_cls, text = marking(st.unclassified)`, the road the pptx/pdf take);
  web/lodestar_actions.py `_workbook` (the example list, internal input, not an export). BOTH files are LANE S's (lanes/LS.md YOU OWN),
  lane S in flight (notes/LS-B.md). TableSets are built in web/onepager_actions.py (also lane-held). reports/* imports nothing
  from web/* (grep: 0), so xlsx.py cannot read htmlkit's sentence itself without a new upward dependency (and a 2nd source).
- P-B "items 2 and 3 agree" — FELL. Item 2: header = the session's sentence "exactly as the slide's strips do"
  (CUI strips: 'Controlled Unclassified Information • CUI'). Item 3: a CUI workbook byte for byte (today
  'CONTROLLED UNCLASSIFIED INFORMATION (CUI)', ADR-0113's words). MEASURED in a copy (m1: `_CUI_BANNER` := the strip sentence):
  test_record_2_2.py 17 failed / 5 passed (its INPUT workbooks are made by render_xlsx: INPUTS sha256 moves, cascading to every
  carrier pin), test_onepager_deck_exports.py 3 failed (test_a_fitting_deck_exports_the_old_bytes[pptx|pdf|xlsx]),
  test_exports.py::test_xlsx_marks_every_sheet_cui 1 failed. Untouched T: 22 / 30 / 17 passed. So the default (no marking
  handed) MUST stay byte-identical, and a CUI session's words must stay ADR-0113's unless the lead rules otherwise.
- POLARIS² call site: ONE — web/app.py `_export_response` (~43 routes; also the .docx). app.py is in no lane's list.
## STOPPED — nothing edited in T (git status --short empty). Exact next step after the ruling: see LX-B-RETURN.md.

# LX-B (second run, after R-92) — 2026-12-10
- T `git status --short` EMPTY at start (predecessor edited nothing). Read _COMMON, STAGE-RULES, R-77, R-92, lanes/LX.md (+ AMENDED BY R-92).
- Re-ran the predecessor's probe ONCE on the untouched T: `scratch/LX-B/rerun-pre.log` (exit 0): every LS and POL workbook,
  CUI and UNCLASSIFIED, every sheet: ('&CCONTROLLED UNCLASSIFIED INFORMATION (CUI)', same) — REPRODUCED again. .docx same in both.
## QC-3 of the R-92 plan (attacked on the untouched tree)
- A1 one source of the words: htmlkit.UNCLASSIFIED_MARKING, reached by lodestar_shell.marking() (server `_get`'s `text`) and
  chrome._cui_marking(st) (POLARIS's pptx route) — grep: the pptx/pdf routes take exactly these. HOLDS.
- A2 `_EXPORT_MEDIA` (both files) is typed Callable[[TableSet], bytes] and lives OUTSIDE my lines: a marking kwarg cannot go
  through `render`/`renderer`; the call site calls render_xlsx(…, marking=…) directly for the xlsx entry (identity check).
- A3 `_export_response` has no session argument; `session()` (closure, app.state.session) is reachable inside it. To check by test.
- A4 Excel header codes: '&' starts a code; a literal is '&&' (ECMA-376 §18.3.1.39). XML escape after. 255-char limit per
  header: sentence is 39 chars. UNVERIFIED in a real Excel (no Excel here).
## Built (after R-92)
- xlsx.py: `_header_footer(marking)` + `render_xlsx(tableset, *, marking=None)`; None -> `_CUI_HEADER_FOOTER` (today's block).
  marking: `_esc("&C" + marking.replace("&", "&&"))` into oddHeader + oddFooter of EVERY sheet.
- server.py `_get` ONLY: risks-template call `marking=text if st.unclassified else None`; the `_EXPORT_MEDIA` loop calls
  `render_xlsx(got, marking=sheet_marking) if render is render_xlsx else render(got)` (`_EXPORT_MEDIA`'s Callable type not mine).
- app.py `_export_response` ONLY: `if renderer is render_xlsx: cls, text = _cui_marking(session()); marking=text if cls=="unclassified" else None`.
- NEW tests/reports/test_workbook_marking.py (10 tests). _TODAY_SHA taken from the UNTOUCHED tree (9503e16b…).
## RED / GREEN
- red (untouched src): `pytest tests/reports/test_workbook_marking.py` -> 7 failed, 3 passed (TypeError marking kwarg; LS + POL [True]
  assert CUI words where UNC expected, in the word='unclassified' pass).
- after xlsx.py only: 2 failed (the two route tests), 8 passed. After both call sites: 10 passed.
- pins: test_record_2_2.py 22 passed, test_onepager_deck_exports.py 30 passed, test_exports.py 17 passed — before AND after, no pin touched.
- probe_hash.py before/after (hash-before.json / hash-after.json): 184 exports, 144 HTTP 200; CUI 92 exports moved: NONE (every member);
  docx moved: none; UNC xlsx 43/43 moved, only worksheets, every sheet header+footer '&CUnclassified • no CUI controls asserted'.
## MUTANTS (copies scratch/LX-B/m*) — each red by name
m1 writer ignores marking (CUI hard-wired): 5 red · m2ls LS passes UNC always: test_lodestar_… · m2pol POL UNC always: polaris[False] +
polaris_cui_workbook… · m3ls wrong field (onepager_is_error): test_lodestar_… · m3pol wrong field (ai_config.backend=="cloud"): polaris[True]
· m4 marking only on sheet 1: 5 red · m5 no '&&' doubling: escaped test · m6 no XML escape: ParseError in escaped test · m7 risks-template
left unmarked: test_lodestar_…
- ruff check . clean; ruff format applied to my two files only (xlsx.py, the new test) then --check clean; mypy src/ Success (195);
  bandit exit 0.
- 3.10: xlsx.py executed under 3.10.20 (bytes None == default; UNC header escaped); server.py's export lines executed under 3.10 from a
  SCRATCH build of the archive (scratch/LX-B/LODESTAR-scratch.pyz, probe310.py): CUI -> ADR-0113 words, UNC -> the sentence, on
  onepager-template + risks-template. The committed lodestar/LODESTAR.pyz NOT rebuilt: REBUILD NEEDED.
- item 4 (.docx, not mine): reports/docx.py `_CUI_BANNER` = 'CONTROLLED UNCLASSIFIED INFORMATION (CUI)', written by `_cui_part`
  into word/header1.xml + word/footer1.xml, in BOTH markings (probe: POL /export/docx/* unchanged before/after).
- IN PROGRESS: gate over 116 named test files, one per run, background (scratch/LX-B/gate.sh -> gate-results.txt).
- GATE DONE (scratch/LX-B/gate-results.txt): 114 named test files + test_lodestar_pyz.py, one per run; all rc=0 except the named
  environment-only reds (test_pdf_export.py pdfdetach x2; test_r10_performance_contract.py …[jarvis]) and the EXPECTED lockstep reds
  test_lodestar_pyz.py::test_committed_pyz_is_byte_identical_to_a_fresh_build / ::test_members_are_exactly_the_allowlist_… (REBUILD NEEDED).
- LibreOffice 24.2 printed (scratch/LX-B/lo): UNC workbook -> 'Unclassified • no CUI controls asserted' header+footer on BOTH sheets;
  marking 'R&D &P <x>' prints literally (the && is right, &P not a page number); CUI default prints ADR-0113's words. Real Excel UNVERIFIED.
## STATUS: DONE — return written (LX-B-RETURN.md, second run).
