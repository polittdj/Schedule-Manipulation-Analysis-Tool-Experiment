# Ps-v2-r2 notes — independent second check of Ps (G5a, R-42) · wt/Ps @ 584fba9b (read and run only)
22:36Z start. HEAD 584fba9b OK. status: 5 M + 1 ?? (tests/web/test_onepager_source.py) — all R-42's.
Read whole: _COMMON-R3, LEAD-RULINGS-A178 (R-27..R-48), A177, G5-CRITIC-RETURN, ATK-Pj/D2e RETURN, all Ps*/PsX2* RETURN files.
Diff read whole (tracked): four f-strings -> timeline_source/compare_source; data-source on #opHost/#opcHost; TABLE -2 +1.

## 22:41Z MY CAPTURE (probes/cap.py per tree, probes/cmp.py; out/H, out/build, out/cmp.out)
H tree = `git archive 584fba9b src tests` -> scratch/Ps-v2-r2/H (import printed under it); build = wt/Ps (import printed).
Capture = PROFILE HOOK at the renderer's own entry (sys.setprofile + threading.setprofile), no name replaced anywhere.
Clock frozen 2027-02-11 (Polaris²: web.app's dt replaced by a module copy; LODESTAR: the server's clock), data date 2026-03-18.
12 sessions: Polaris² routes PT1/PC1/PTK/PCK (multipart uploads, /today, /window) + marked twins PT1m.. (five marks in every
file name AND a swimlane, sentinel in unselected column G, through the actions the routes call); LODESTAR LX1/LXK (Excel list +
pair), LS1/LSK (schedule + schedule pair: extras Phase+Stage chosen, target, slack shown, marks in names and a swimlane, my
sentinel as the unselected Owner), a date window on every slot; K 1 and K 3.
RESULT (out/cmp.out): "COUNTS {'exports': 48, 'handed': 24, 'pages': 24, 'slides': 32, 'pdfpages': 16, 'words': 8}" "VERDICT: CLEAN"
- 48 exports (16 pptx, 8 pdf, 16 xlsx, 8 docx) byte-identical H vs build.
- 24 handed sources: H == build == the line TYPED BY HAND in cmp.py; the typed line once on each of 32 slides and 16 PDF pages.
- 8 page words == handed == typed (bytes); build page minus the ONE attribute == H's page (after cutting the per-process
  sf-launch token `secrets.token_hex(8)`, web/state.py — my first run printed 8 "DEFECT"s that were this token: instrument, fixed).
- 16 LODESTAR pages/states byte-equal; no data-source, no 'generated 2027' in any (the studio is D2e's).
- census moved: only ('div', (id, class, role, aria-label[, data-source])) x1 per page. Sentinel: in no word, in no page.
- INFO: a multipart upload keeps `Area & %22Team%22 <b>'s route.xlsx` (the client percent-codes the quote): the five marks whole
  reach the name only as the action is handed it.

## 22:42Z–22:50Z RE-RUNS (cwd wt/Ps, PYTHONPATH wt/Ps/src:tests, import printed "…/wt/Ps/src/schedule_forensics/__init__.py"; one process at a time)
- tests/web/test_onepager_source.py: build "25 passed in 11.10s"; H's code (PYTHONPATH H/src + wt/Ps/tests, import printed under H) "24 failed, 1 passed in 9.48s" — the 24 by name, the 1 = the control (as the file's docstring says).
- words census "109 passed in 24.66s"; record_2_2 (tripwire) "22 passed in 2.40s"; deck_exports "30 passed in 40.30s"; progress_layout (Z1–3) "99 passed in 8.92s"; monolith_split_contract "88 passed".
- twelve POLARIS² non-browser files, one process "313 passed in 45.58s"; deck_page + links_resume "48 passed in 36.85s"; lodestar_server "197 passed in 34.77s".
- pyz "2 failed, 34 passed" (byte_identical_to_a_fresh_build; members…verbatim: the four web/onepager*.py) and installers "1 failed, 74 passed" (embedded_wheel…lockstep) = REBUILD NEEDED, expected.
- guards, 17 files one at a time: all green (8, 5, 8, 25, 22, 40, 17, 12, "102 passed, 2 skipped", 11, 18, 7, 179, 17, 3, 11, 8).
- python3.10 -I: the four changed modules compile ("3.10.20").
- GATE: ruff check . "All checks passed!"; ruff format --check . "2025 files already formatted"; mypy src/ "Success: no issues found in 195 source files"; bandit exit 0 (nosec warnings only).
- git status --porcelain after all of it: Ps's six paths, nothing else.
- released-reader run: NOT executed — DERIVED: my K 3 decks' pptx/pdf (LXK, LSK) are byte-identical H vs build, so a released reader is handed H's bytes.
- grep: no script / stylesheet reads data-source (0 hits in web/static); translate.js rewrites a fixed attribute list only.
NEXT: chromium DOM facts for LAW 1; my mutants (cap 3) in a scratch copy; the five POLARIS² browser files.

## 22:51Z LAW 1 IN CHROMIUM (probes/dom.py, out/dom.out; Polaris² served LIVE by uvicorn, chrome_kwargs(); JS off and JS on)
16 loads (timeline/compare x K 1/K 3 x plain/marked x JS off/on), "VERDICT: CLEAN":
- `dataset.source == typed: True` x16; `[data-source] x1`; host attrs ['id','class','role','aria-label','data-source'] x16; page errors [] x16.
- marks in EVERY file name AND a swimlane: parser census (JS off) plain == marked: True x4 (360/360, 1833/1833, 593/593, 3532/3532 elements);
  `<b>` 22/22, 23/23, 47/47, 48/48. JS on: K 3 equal; K 1 one more SVG `<text|class,style,x,y>` (9->10, 23->24: the painter wraps the
  longer swimlane name — H's painter, same key), census KEYS equal, nothing only in marked.
- sentinel (unselected column G): text False, markup False x16.

## 22:52Z THE DEFAULT STATE (no date window) added to my capture: PT1n, PC1n (Polaris² routes), LX1n, LS1n (LODESTAR)
cmp.out now: "COUNTS {'exports': 66, 'handed': 34, 'pages': 34, 'slides': 38, 'pdfpages': 20, 'words': 10}" "VERDICT: CLEAN".
(66 exports = 22 pptx + 12 pdf + 22 xlsx + 10 docx byte-identical H vs build; 34 handed == typed; 10 page words == handed == typed.)
=> PRODUCT: nothing wrong found.

## 22:53Z–23:02Z MY MUTANTS (cap 3; scratch copies mut/M1..M3 = cp -r wt/Ps/src + symlinks to wt/Ps's tests, tools, intake, pyproject; M0 = unmutated control)
WHY: every session of tests/web/test_onepager_source.py carries a date window (its docstring: "A date window is on at EVERY K");
the product's DEFAULT state — no window — is fed by no test of the file.
- M1 web/onepager.py: `timeline_source(view, today if (prepared is None or win is None) else prepared, PAGE_GENERATOR)` (the Timeline PAGE says the DATA date when no window is set).
- M2 web/onepager_actions.py onepager_pdf: `timeline_source(doc, made if st.onepager_window is not None else today, generator)`.
- M3 web/onepager_actions.py compare_pptx: `compare_source(doc, made if st.onepager_compare_window is not None else today, generator)`.
RESULTS (import printed under the copy each time):
- test_onepager_source.py: M1 "25 passed in 9.81s"; M2 "25 passed in 9.50s"; M3 "25 passed in 9.37s"  => ALL THREE SURVIVE Ps's file.
- M1, 15 more files (the twelve + deck_page + links_resume + monolith): "449 passed in 85.02s" => M1 SURVIVES everything run.
- M2, lodestar_server + schedule_shapes + pdf_export + record_2_2 + session_payload_schedule + compare_page + onepager_page + data_date + lodestar_data_date:
  "2 failed, 395 passed, 2 deselected" — the 2 = the .mpp converter tests, environment-only in a src-only copy (M0: the same 2 red; "no mpxj folder beside LODESTAR");
  with the symlinks: M0, M2, M3 each "5 passed, 222 deselected" (old_bytes x3 + the two mpp). deck_exports + progress_exports under M2: only the 3 old_bytes reds that M0 shows too (missing fixture path in a src-only copy; green with symlinks). => M2 SURVIVES everything run.
- M3: KILLED outside Ps's file — "4 failed, 875 passed": tests/web/test_onepager_data_date.py::test_the_powerpoint_carries_the_data_date_and_says_when_it_was_generated
  (the other 3 = old_bytes, environment-only as above). So the PowerPoint sites' date in the default state is held by test_onepager_data_date.py; the PDF sites' and the PAGES' by nothing.
- MY INSTRUMENT IS RED ON THEM (red first for cmp.py): M1 "DEFECT PT1n: page word '… generated 2026-03-18 by POLARIS²' != handed '… generated 2027-02-11 by POLARIS²'" (2 defects);
  M2 "DEFECT LS1n onepager.pdf: export bytes differ H ac6656f01e3e vs build a497a009fdae", handed differs, "PDF page 1 of 1 carries the typed line 0 time(s)", the same on LX1n (8 defects). Build: CLEAN.

## 23:03Z PROTOTYPE OF THE FIX (scratch only: probes/test_proto_default_state.py, out/proto.out; run with -p conftest --rootdir wt/Ps)
No window on any slot; lines typed by hand (3 items / 3 rows POLARIS²; 4 items / 4 rows LODESTAR; 2026-03-09, data date 2026-03-04).
build "6 passed in 1.56s"; M1 "1 failed, 5 passed" […page_says_the_export_routes_line[timeline]]; M2 "1 failed, 5 passed"
[…says_the_computers_date[render_onepager_deck_pdf]]; M3 "2 failed, 4 passed" ([compare] page id — its pptx route is the page test's capture — and [render_onepager_compare_deck_pptx]).
NOT RUN (cap spent): the Compare-page twin of M1, the compare_pdf twin of M2, the onepager_pptx twin of M3 — DERIVED from the same lines.

## 23:07Z–23:12Z MORE RE-RUNS on wt/Ps
- thirteen static census files (axis_titles, dd_line_ledger, r11_panel_contract, terminal_catch_conflations, accessibility, print_noprint,
  ui_control_effect_census, no_inline_event_handlers, scoped_population_contract, scoped_pairing_census, csp_strict_scripts, airgap, static_cache), one process: "210 passed, 3 skipped in 196.05s".
- POLARIS² browser files one at a time: browser "4 passed"; compare_browser "9 passed"; links_browser "45 passed"; caption_browser "2 failed, 1 passed" = the env-only […both_pages[3]] / [40] ONLY; page_space_browser "42 passed in 252.44s".

## 23:13Z THE PARALLEL CHAIN'S BLOCK (scratch/PsX2/fix.patch as it stood 23:09:38Z, sha256 44f197fb…; PsX2-fix-r2 has NO RETURN yet — a snapshot, another agent's work in progress)
Applied to a scratch COPY of wt/Ps's present file (merge/test_onepager_source_merged.py: "Hunk #1 succeeded at 742 (offset 257 lines)", 1619 lines), run with -p conftest:
build "61 passed in 25.26s"; M1 "1 failed, 60 passed" test_each_site_takes_its_line_from_one_direct_call_of_the_shared_function[timeline];
M2 "1 failed" …[render_onepager_deck_pdf]; M3 "1 failed" …[render_onepager_compare_deck_pptx]. => that block's CODE hold closes my defect by name; wt/Ps's own file does not.

## 23:14Z END STATE
wt/Ps untouched: HEAD 584fba9b, status = Ps's six paths, sha256 test file da640ea4…, onepager.py cfa9bea0…, onepager_actions.py a15273f9…, onepager_common.py a02f1ebb…, onepager_compare.py 165debca… (as at 22:36Z). Main tree: status clean. No process of mine alive.

## VERDICT: FIX-NEEDED (tests only). PRODUCT: nothing wrong found.
D1 the DEFAULT STATE (no date window) is fed by no test of tests/web/test_onepager_source.py: M1 (Timeline page says the data date with no window) and M2 (onepager_pdf the same) pass the file and every other file run; M3 (compare_pptx) is seen only by test_onepager_data_date.py.
## UNVERIFIED
released-reader run (derived from byte identity); twins of M1/M2/M3; a real print; whole directories; LODESTAR browser files (the studio's pages and state are byte-equal H vs build in my capture); PLAN-R / CONTRACT not read whole; memory: none used.
