# Ps (G5a, R-42) — builder notes. Worktree $B/wt/Ps @ 584fba9b. Started 2026-12-07 18:02Z.
Import proof: `python -c "import schedule_forensics as s; print(s.__file__)"` -> /tmp/claude-0/s/140378229121/scratchpad/build/wt/Ps/src/schedule_forensics/__init__.py
Read whole: _COMMON-R3, LEAD-RULINGS-A178 (R-27..R-48), -A177, G5-CRITIC-RETURN, ATK-Pj-RETURN, ATK-D2e-RETURN, COMMON-S8, STAGE-RULES. PLAN-R: grep only (source line: line 193) — NOT read whole (UNVERIFIED that nothing else in it binds Ps).

## QC-3 premises (attacked on the UNCHANGED worktree; probes $B/scratch/Ps/probes, lines $B/scratch/Ps/out)
P1 the four strings' inputs (q1_ast.py -> out/q1.out): timeline `f'Source: {doc.source} · {len(doc.items)} items · generated {made.isoformat()} by {generator}'`,
   compare `f'Prior: {doc.prior_source} · Current: {doc.current_source} · {len(doc.rows)} rows · moves in calendar days · generated {made.isoformat()} by {generator}'`;
   doc = onepager_view(st)[0] / onepager_compare_view(st)[0] (the WINDOWED view); made = today if prepared is None else prepared. SURVIVED.
P2 pptx string == pdf string, both kinds ("timeline pptx == pdf: True", "compare pptx == pdf: True"). SURVIVED.
P3 callers (grep): POLARIS² app.py :4378 / :4466 (generator literal "POLARIS²", dates `_onepager_dates(st)` = (data date or clock, clock)); LODESTAR server.py four routes (NAME, `self._dates()`).
   POLARIS² has NO pdf route ("pdf routes in POLARIS2: 404 404") -> the two pdf call sites are reached only through LODESTAR. SURVIVED (and shapes test 1: all four sites need LODESTAR).
P4 the CLOCK (q2_capture.py -> out/q2.out; clock frozen 2026-03-09, data date 2026-03-04): every route hands "… generated 2026-03-09 by …" — the clock, not the data date. SURVIVED.
P5 the page reads the SAME doc the action reads: `_onepager_body` `view, omitted = onepager_view(st)`; `_onepager_compare_body` `cdoc, omitted = onepager_compare_view(st)` (read). SURVIVED (test 1 proves it at run time, a window set).
P6 H's page carries no source word: "'data-source' in page: False | 'generated ' in page: False"; host attrs `[id, class, role, aria-label]`. The prov chip is another string ("SOURCE: list.xlsx · DATA DATE 2026-03-04"). SURVIVED.
P7 pins on the hosts / page bytes (grep tests/ for opHost, opcHost, data-source, prov-chip, _onepager_body, _onepager_compare_body): only
   test_onepager_compare_page.py:193 ("id=opcHost" substring), page_space_browser (getElementById), links_browser (#opcHost selectors), links_resume / words census (call the body). `data-source`: 0 hits in src and tests. No digest of the POLARIS² page html found (grep sha256 tests/web/test_onepager*).
P8 `_e` = `html.escape(str(text))` (quote=True): the five marks arrive escaped (aria-label already carries a file-derived title the same way; q2: attrs parse back whole, b count 21 / 46 unchanged with the marks).
P9 LODESTAR serves no `#opHost` ("opHost in page: False"); its state has no source key (`state keys with 'source': []`) — D2e's (R-43), not mine.
P10 the generator: the pages take no generator; "POLARIS²" is a literal in app.py (frozen, not mine) -> the page modules need the word: ONE constant in onepager_common, held to app.py's literal by test 1 (page word == the route's source).
P11 (census, G5-CRITIC gap 2) `compare_pptx` / `compare_pdf` are typed SLIDE_ROWS for the "{n} rows" literal; moving the literal un-types them and needs `web.onepager_common.compare_source` — to prove after the build (red without).
P12 `Watch` judges every str a watched function RETURNS: the source string was never returned as a str before (Download bytes); now it is — "N rows ·" matches no PATTERNS entry (read `a row number`: `[Rr]ows? \d`), to prove by the census run.
FELL: nothing so far. FINDING (H's, not mine): a pair of SCHEDULES' source line reads "Prior: March.xml · Current: April.xml · 4 rows · moves in calendar days …" ("rows" of a schedule; B11 ruled a schedule holds no rows) — export bytes are frozen for Ps: recorded for the lead.

## TESTS — red first (H's code, worktree unchanged but for the NEW test file)
NEW tests/web/test_onepager_source.py. `PYTHONPATH=$W/src:$W/tests python -u -m pytest tests/web/test_onepager_source.py -q -p no:cacheprovider`
RED on H: "13 failed in 4.14s" (out/red_H.out) — by assertion:
  page x4 + no-prepared x2: `_source_word` "AssertionError: ([], 0)" (no data-source on the host);
  LODESTAR x4: PAST `handed == [(site, typed)]` (the typed lines ARE H's strings at all four call sites — the control inside) then "AttributeError: module … onepager_common has no attribute 'timeline_source'" / 'compare_source';
  LAW 1 x2: PAST the element/attribute census, then host attrs "Right contains one more item: 'data-source'";
  `test_a_page_with_no_slide_carries_no_source_word`: red by MY test bug (an empty session has no data date: (CLOCK, CLOCK) != (DATA, CLOCK)) — fixed below; it is a CONTROL (green on H by design; its teeth = mutant 4 / a source word written outside the host).

## BUILD — src: onepager_common.py (+PAGE_GENERATOR, timeline_source(doc, made, generator), compare_source(doc, made, generator); CompareDoc under TYPE_CHECKING),
onepager_actions.py (import + the four `source = …` lines -> calls), onepager.py / onepager_compare.py (import; `source = …_source(view|cdoc, today if prepared is None else prepared, PAGE_GENERATOR)`; `data-source="{_e(source)}"` on #opHost / #opcHost).
GREEN: same command -> "13 passed in 5.06s".
EXPORT BYTES (independent of the suite): probes/q3_digest.py hashes 112 exports (+96 refusal sentences) of 12 population sessions x both generators x prepared/no-prepared, + a marks-named pair, + a window: out/q3_H.out (H, run twice: identical) vs out/q3_build.out: `cmp` identical.

## WORDS CENSUS (G5-CRITIC gap 2) — `python -u -m pytest tests/lodestar/test_lodestar_schedule_words.py -q -p no:cacheprovider`
H baseline (m1_words testimony + my own red run with the build and NO table change): "1 failed, 109 passed in 25.82s" — `test_every_function_that_carries_a_sheet_word_is_typed`: "Left contains one more item: 'web.onepager_common.compare_source'" (out/words_red.out).
With ONLY the new line: "AssertionError: typed, and carries no sheet word any more … Left contains 2 more items, first extra item: 'web.onepager_actions.compare_pdf'" -> the census itself demands the two stale lines go.
GREEN with the TABLE lines: "109 passed in 28.23s" (H: 110 — two parametrised ids gone, one new).
PINS MOVED (TABLE, by name): -`web.onepager_actions.compare_pptx`: SLIDE_ROWS, -`web.onepager_actions.compare_pdf`: SLIDE_ROWS, +`web.onepager_common.compare_source`: SLIDE_ROWS (the "{n} rows" literal moved word for word; same class).
NOT vacuous: `_schedule_census()` -> "calls 22 handed a schedule 22 charged None" for compare_source; timeline_source charged None.

## EXPORTS after the build (2): `pytest tests/reports/test_record_2_2.py` "22 passed in 2.73s" (the tripwire; it drives the released reader); `tests/reports/test_onepager_deck_exports.py` "30 passed in 48.87s";
`tests/reports/test_onepager_progress_layout.py` (Z1/Z2/Z3 digests) "99 passed in 11.66s". H baseline of the three in one process: "151 passed in 64.33s" (= 22 + 30 + 99).

## MUTANTS (4, cap 4) — scratch copy $B/scratch/Ps/mut (git archive 584fba9b src tests pyproject.toml + my files; import printed under it), probes/mutants.py, out/mutants.out; each restored, restored == worktree by cmp
M0 control "13 passed" before and after.
M1 page line from the DATA date (both pages: `today` for `today if prepared is None else prepared`): "6 failed, 7 passed" — test_the_page_carries_the_source_the_export_route_hands_the_renderer[compare-1|compare-2|timeline-1|timeline-2], test_law_1_…[timeline|compare].
M2 ONE call site (compare_pdf) on its old f-string, "generated" -> "made": "1 failed, 12 passed" — test_each_export_route_of_lodestar_hands_its_renderer_the_shared_source[render_onepager_compare_deck_pdf].
M3 the attribute unescaped (`data-source="{source}"`): "2 failed, 11 passed" — test_law_1_a_file_named_with_the_five_marks_reaches_the_attribute_as_text[timeline|compare].
M4 the page word from the prov chip: "8 failed, 5 passed" — the four page ids, the two no-prepared ids, the two LAW 1 ids.

## GATE
`python -m ruff check .` "All checks passed!"; `python -m ruff format --check .` "2025 files already formatted"; `python -m mypy src/` "Success: no issues found in 195 source files"; `bandit -q -r src` exit 0.
(ruff moved onepager.py's `OnePagerSession as SessionState` import below the block — its own I001 fix; my test file formatted, an EN DASH in a comment replaced.)
`tests/web/test_onepager_source.py` after formatting "13 passed in 4.41s".
Twelve POLARIS² non-browser files (PLAN-R 3's list, one process): "313 passed in 48.28s" (H: 313). `tests/web/test_onepager_deck_page.py` + `tests/reports/test_onepager_links_resume.py`: "48 passed in 39.35s".
Five POLARIS² browser files, one at a time: browser "4 passed in 3.70s"; caption_browser "2 failed, 1 passed" = the env-only `…both_pages[3]` / `[40]` ONLY; compare_browser "9 passed in 8.31s"; links_browser "45 passed in 28.28s"; page_space_browser "42 passed in 292.51s".
Files naming a changed name (26 by grep, out/names_files.out), one process each: deck_fallback_schedule "28 passed"; test_onepager "45 passed"; fill_and_fit "36 passed"; label_drop "25 passed"; onepager_links "66 passed"; painters "100 passed in 153.41s"; monolith_split_contract "88 passed"; pptx_roundtrip "73 passed"; session_payload_schedule "94 passed"; session_payload_uid "41 passed"; progress_exports "167 passed"; schedule_shapes "8 passed"; pdf_export "2 failed, 40 passed" = the two env-only pdfdetach tests ONLY; pptx_libreoffice_interop "21 passed"; `tests/lodestar/test_lodestar_server.py` "197 passed in 34.76s".
painters_render "46 passed in 20.20s". `tests/lodestar/test_lodestar_pyz.py` "2 failed, 34 passed": test_committed_pyz_is_byte_identical_to_a_fresh_build, test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim ("members that are not their source's bytes: [web/onepager.py, web/onepager_actions.py, web/onepager_common.py, web/onepager_compare.py]") = REBUILD NEEDED (expected; `build_lodestar.py --check`: "lodestar/LODESTAR.pyz is stale").
tests/guards, 17 files one at a time: ALL green (8, 5, 8, 25, 22, 40, 17, 12, "102 passed, 2 skipped" [urlparse host round-trip skips, not mine], 11, 18, 7, 179, 17, 3, 11, 8 passed). tests/installer/test_installers.py "1 failed, 74 passed": test_embedded_wheel_is_in_lockstep_with_the_source_tree = REBUILD NEEDED (expected).
PY 3.10 (scratch pyz $B/scratch/Ps/py310/LODESTAR-scratch.pyz from `build_lodestar.build()`, the committed pyz untouched; `python3.10 -I probes/p310.py`; out/p310.out): "python 3.10.20", the five modules from the pyz, third-party loaded [], four exports built, "timeline_source == handed: True", "compare_source  == handed: True", both page bodies carry data-source (marks escaped: "raw has <b>'s: False").
Thirteen static census files (G5-CRITIC's fourteen less monolith, run above), ONE process: "210 passed, 3 skipped in 189.59s". Also: audit_20260923_imp "9 xfailed", audit_20260923_web "5 xfailed", target_and_theme "22 passed", operator_content_escaping "4 passed", export_wiring "3 passed", route_input_robustness "4 passed", test_i18n "17 passed"; LODESTAR: data_date "1 passed", restore_api "15 passed", studio_api "27 passed", schedule_actions "44 passed", deck_studio "13 passed", page_hygiene "13 passed", surface_uid "26 passed".
No script reads a `data-source` today (grep static: 0); translate.js translates placeholder/title/aria-label/alt only.

## STATUS: BUILT (18:41Z by `date -u`; started 18:02Z). Files changed (5): src/schedule_forensics/web/{onepager_common,onepager_actions,onepager,onepager_compare}.py, tests/lodestar/test_lodestar_schedule_words.py (TABLE: -2, +1); NEW tests/web/test_onepager_source.py. REBUILD NEEDED (pyz + wheel).
## UNVERIFIED
- PLAN-R and CONTRACT not read whole (grep only): Ps touches no ruling 22-28 item.
- The regression SET as directories (tests/reports, tests/lodestar whole) not run — named files only; LODESTAR's browser files not run (the studio is untouched); tests/lodestar/test_lodestar_py310.py not run (it reads the committed, now stale, pyz).
- The marks-named file goes to the ACTION directly; a browser's multipart encoding of a `"` in a file name is not exercised.
- A printed sheet (Pj's / D2e's), and coverage gates.
## FINDINGS for the lead
1 (H's, frozen bytes) a pair of SCHEDULES' source line reads "… · 4 rows · moves in calendar days …" on every export — "rows" of a schedule (B11's ruling); now also what D2e's sheet will print. Stage E / the operator.
2 the count is the DOCUMENT's (windowed), not a slide's: every slide of a 130-item deck says "130 items" (H's).
3 `PAGE_GENERATOR = "POLARIS²"` (onepager_common) twins app.py's two literals (frozen for Ps); the new test holds page == route. Stage F may point app.py at it.
4 For D2e: `timeline_source(onepager_view(st)[0], made, NAME)` / `compare_source(onepager_compare_view(st)[0], made, NAME)`, made = `_dates()[1]` (proved == each route's string on a schedule and a pair). For Pj: `#opHost` / `#opcHost` `.dataset.source`; no host = no slide = no word.
5 words census file: 110 -> 109 tests (two parametrised ids replaced by one).
(Times: every stamp in this file is from `date -u` — started 18:02:17Z, final check 18:41:34Z; three estimated stamps written mid-run were removed.)
