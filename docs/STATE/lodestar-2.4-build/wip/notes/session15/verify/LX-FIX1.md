# LX-FIX1 notes (fixer after verifier 1, lane LX, lead A181) — 2026-12-10
T = build/wt/LX (detached 2c32671f; M server.py, xlsx.py, web/app.py; ?? tests/reports/test_workbook_marking.py — LX-B's build).
Read: _COMMON, STAGE-RULES, LEAD-RULINGS-A181 whole (R-92, R-97), lanes/LX.md + AMENDED R-92 / R-97, LX-B.md/RETURN, LX-V1.md/json/RETURN.
OWN (R-97): T1 -> NEW tests/web/test_workbook_marking_per_request.py; X1 -> the tour sentence (lodestar_studio.py), the switch title
(lodestar_shell.py) + SWITCH_TITLE pin (tests/lodestar/test_lodestar_frame_browser.py), lodestar/README.md, README.md, DESIGN-SYSTEM.md
(named in V1's RETURN); xlsx.py (lane-owned) comment above _CUI_BANNER.
NOT MINE (recorded): the toast "Marked {word} — the page bars and every PowerPoint now carry it." is in web/lodestar_actions.py (lane S).
ADR-0540 is docs/adr (never edited by a stage).
## in progress: QC-3, then T1 red on V7 / V11
## QC-3 (attacked on the tree before editing)
- A1 builder's test green on T: `pytest tests/reports/test_workbook_marking.py` -> 10 passed. HOLDS. Import trap: prints .../wt/LX/src/...
- A2 POST /settings replaces st.ai_config (a NEW AIConfig) and save_ai_config writes $SF_SETTINGS_DIR (conftest autouse -> tmp_path/sf-state);
  create_app() with no state reads it (app.py: SessionState(ai_config=load_ai_config())). HOLDS (my test's glob + launch step green).
- A3 every POLARIS xlsx goes through _export_response: render_xlsx called only there in web/app.py; the xlsx media type appears only in
  _EXPORT_MEDIA; panel EXCEL buttons are links to /export/xlsx/* (static js grep). HOLDS -> README.md's new sentence may say "the Excel exports".
- A4 LODESTAR's 4 Excel downloads (list, compare, template, risks-template) follow: the builder's LS test covers all 4 in both markings (green). HOLDS.
## T1 — DONE: NEW tests/web/test_workbook_marking_per_request.py (2 tests)
- green on T: 2 passed. pristine 2c32671f copy (scratch/LX-FIX1/pre): 2 failed (('/export/xlsx/onepager', True)).
- mutant V7 (read once at create_app) copy mV7: BOTH tests red by name; mutant V11 (config copied at create_app) mV11: BOTH red by name;
  the saved-UNCLASSIFIED test fails at the CLASSIFIED step (('/export/xlsx/onepager', False): workbook UNC under a CUI session). log scratch/LX-FIX1/red.log
## in progress: X1 sentences
## X1 — DONE (each sentence; old -> new)
- MEASURED first (scratch/LX-FIX1/switch_probe.py -> switch_probe.log, LODESTAR server on T): cui: page CUI, pptx CUI, pdf CUI (pdftotext),
  xlsx onepager/template/risks-template ADR0113; unclassified: ALL of them UNC. So the switch reaches page, PowerPoint, PDF and Excel.
- web/lodestar_studio.py tour "Mark it right": "…the Excel exports always keep it." -> "The pages, every PowerPoint and PDF, and the Excel
  files' printed header and footer carry the CUI marking until you switch it. Nothing you load leaves…" (that sentence ONLY).
- web/lodestar_shell.py switch title: "Switch the page and PowerPoint marking" -> "Switch the marking of the page, PowerPoint, PDF and Excel".
  PIN MOVED BY NAME: tests/lodestar/test_lodestar_frame_browser.py SWITCH_TITLE (old value + reason in the comment beside it); the
  "export not in title" half of _title_problem UNTOUCHED. RED seen with the title moved, pin not: test_the_marking_switch_says_page_and_powerpoint
  [cui]/[unclassified] 2 failed. That file's module docstring bullet UILD-2 corrected (no assert).
- lodestar/README.md :196 -> "The pages, every PowerPoint and PDF, and the Excel downloads' printed header and footer carry the CUI marking
  by default — switch it … and all of them follow."
- README.md :401 -> Word: CUI header+footer in every session; Excel's printed header/footer follow the session's marking (ADR-0113 words when
  CLASSIFIED, the page's Unclassified line when UNCLASSIFIED in AI Settings); the PowerPoint sentence kept.
- docs/DESIGN-SYSTEM.md :223-224 and :358-360 rewritten (the operator's answer of 2026-12-10 reversed ADR-0540 ruling (a); None -> CUI header).
- reports/xlsx.py: the comment above _CUI_BANNER (default only). No byte of _CUI_HEADER_FOOTER moved.
NOT DONE (not mine / not shipped): the toast in web/lodestar_actions.py (lane S; incomplete, not false); ADR-0540 (docs/adr);
the _OVERCLAIM comment and test_no_lodestar_copy… docstring in test_lodestar_frame_browser.py and test_exports.py's docstring (test
comments, now stale: they say the Excel keeps a fixed CUI header).
- statics: ruff check . clean; format --check clean (2289); mypy Success 195; bandit rc 0.
## in progress: gate (scratch/LX-FIX1/gate.sh -> gate-results.txt, 173 files, background)
## GATE DONE (scratch/LX-FIX1/gate-results.txt): 173 named files, one per run (-k excludes the known hang test): 165 rc=0; 5 rc=5 are
helper modules with no tests (conftest, lodestar_probe, schedule_page, page_space_oracle, xml_part_attacks); reds = EXPECTED lockstep
test_lodestar_pyz x2 (REBUILD NEEDED) + env-only pdfdetach x2 + [jarvis] x1. frame_browser 49, studio_browser 80, py310 11, record_2_2 22,
deck_exports 30, test_exports 17, workbook_marking 10, per_request 2 — all green, no CUI pin touched.
- 3.10: scratch archive (scratch/LX-FIX1/arch, build_lodestar.py in a COPY) under 3.10.20 -I: the tour's new sentence served, the old gone;
  the switch's new title rendered. The committed lodestar/LODESTAR.pyz NOT rebuilt.
## STATUS: DONE — return written.
