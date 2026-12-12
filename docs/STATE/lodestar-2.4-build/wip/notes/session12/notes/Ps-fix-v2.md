# Ps-fix-v2 (the FIXER of Ps after Ps-v2's FIX-NEEDED) — notes. Started 2026-12-07T21:05:34Z (`date -u`). wt/Ps HEAD 584fba9b1f44cc76d88bf1e708eb8bfc4c2098ef.
Read whole: _COMMON-R3, LEAD-RULINGS-A178 (R-27..R-48), -A177, G5-CRITIC-RETURN, ATK-Pj-RETURN, ATK-D2e-RETURN; Ps.md, every Ps* RETURN, Ps-v2.md and Ps-v1-r2.md whole; the test file's 487 lines and the whole src diff. No Ps-fix-v2 notes before me.
status --porcelain: the six R-42 paths. sha256 of the six == scratch/Ps-v2/out/start.sha (the tree Ps-v2 judged; nothing landed since). Mine: scratch/Ps-fix-v2/out/start.sha (+ the committed pyz).
Import proof: `python -c "import schedule_forensics as s; print(s.__file__)"` -> /tmp/claude-0/s/140378229121/scratchpad/build/wt/Ps/src/schedule_forensics/__init__.py
Copies (scratch/Ps-fix-v2): H = `git archive 584fba9b src tests tools pyproject.toml lodestar`; mut = the same + the six build files (`diff -rq mut/src wt/Ps/src` empty).

## QC-3 (21:06Z–21:11Z) — premises attacked on the UNCHANGED worktree; probes scratch/Ps-fix-v2/probes, lines scratch/Ps-fix-v2/out
P1 the product IS right at one item / one row (probes/one.py, MY one-item list "Build 3/9–3/20" + one-row pair, WINDOW on, clock frozen 2026-03-09; out/one_build.out): Polaris² page word == pptx handed == "Source: one.xlsx · 1 items · generated 2026-03-09 by POLARIS²" / "Prior: one-before.xlsx · Current: one-after.xlsx · 1 rows · moves in calendar days · generated 2026-03-09 by POLARIS²"; K 1 (deck False); export 200. SURVIVED.
P2 LODESTAR's four routes take a one-item EXCEL list / a one-row pair of lists under a window (all 200) and hand "… · 1 items · … by LODESTAR" / "… · 1 rows · … by LODESTAR". SURVIVED.
P3 those ARE H's frozen words: the same probe on my H copy (out/one_H.out) hands the SAME six lines; the four LODESTAR exports' sha256 equal H vs build (0c9b967c…, d9d6bd5a…, 7e23d379…, fdf775dd…); H's pages carry no word ([None]). SURVIVED.
P4 THE GAP IS REAL (D1 not refuted): six mutants (probes/apply.py — anchor found INSIDE the named function by ast span, count == 1; scratch copy mut; "restored == worktree: True" after each) against the OLD 15-test file, out/gap_old_file.out:
   control "15 passed in 7.34s"; X2 (onepager_pptx, a private f-string, "1 item") "15 passed"; X2t (onepager_pdf) "15 passed"; MU2 (compare_pdf, " 1 rows " -> " 1 row ") "15 passed"; MU2t (compare_pptx) "15 passed"; MU3 (Timeline page) "15 passed"; MU3t (Compare page) "15 passed". ALL SIX SURVIVE.
P5 D2 IS REAL (not refuted) — probes/d2_text.py (facts EXECUTED, text read from the tree), out/d2_before.out, exit 1, "VERDICT: RED (4 of 4 statements false or unsaid)":
   (a) real print, chromium, 4 Polaris² pages (timeline / compare x K 1 / K 3; beforeprint, print media, page.pdf Letter landscape, pdftotext): "the line visible on screen / in print-media text / in the printed PDF: [False, False, False]" x4; "static js / css lines reading data-source | dataset.source: []".
   (b) 18 exports: "{'docx': '0 of 4', 'pdf': '2 of 2', 'pptx': '6 of 6', 'xlsx': '0 of 6'}" (LODESTAR serves no docx: 404).
   (c) "K 3 deck: the document holds 150 | each slide HOLDS [59, 59, 32] | each slide's line SAYS [150, 150, 150]".
P6 baseline for "no export digest, no page byte": probes/digest.py -> out/digest_before.txt, 62 digests (42 exports: Polaris² pptx/xlsx/docx x 4 sessions x 2 kinds, LODESTAR pptx/pdf/xlsx x 2 kinds x schedule / one-item list / K 3 list; 20 page bodies, the per-process launch token masked) — run twice, `cmp` identical.
FELL: nothing. LEARNED: LODESTAR has no docx route; no PDF source line is reachable but through LODESTAR.
PLAN D1: NEW tests only — `test_one_item_and_one_row…` on both Polaris² pages (2 ids) + the four LODESTAR sites (4 ids), a ONE-item list / ONE-row comparison (whole list == 1, asserted), lines typed by hand. The `lodestar` fixture's server loop moves into a helper both fixtures use (same behaviour).
PLAN D2: text only in onepager.py / onepager_compare.py (comments) and onepager_common.py (two docstrings).

## D1 — tests only (tests/web/test_onepager_source.py: 15 -> 21 tests). `PYTHONPATH=<tree>/src:<tree>/tests python -u -m pytest tests/web/test_onepager_source.py -q -p no:cacheprovider`
NEW: `ONE_ROWS` / `ONE_PRIOR_ROWS` (Build alone; whole list 1, comparison 1 row — asserted as controls), four lines TYPED BY HAND in H's words (`POLARIS_ONE_TIMELINE` "· 1 items ·", `POLARIS_ONE_COMPARE` "· 1 rows ·", `LODESTAR_ONE_*`);
 `test_one_item_and_one_row_are_said_on_the_page_in_the_exports_frozen_words[timeline|compare]` (page word == typed; pptx route handed == [(site, typed)]; K 1);
 `test_each_export_route_of_lodestar_says_one_item_and_one_row_in_the_frozen_words[4 sites]` (fixture `lodestar_one`: one-item EXCEL list + one-row pair of lists; handed == [(site, typed)]; shared function == typed).
 The `lodestar` fixture's serve loop moved into `_serving(st)` (a context manager both fixtures use; same server, same clock). Module docstring: the ONE bullet, "twenty of the twenty-one", the mutants' ids.
BEFORE (the gap): six mutants vs the OLD file, all "15 passed" (out/gap_old_file.out, above).
GREEN on the build: "21 passed in 7.55s".
RED on H's code + the new file (out/red_H.out): "20 failed, 1 passed in 7.17s" — the six new ids by name; page ids `_source_word` "AssertionError: ([], 0)"; site ids PAST `handed == [(site, typed)]` (H's own f-strings hand the typed "1 items" / "1 rows" lines — the control inside), then "AttributeError: … no attribute 'timeline_source'" / 'compare_source' (out/red_H_one.out: "6 failed, 15 deselected").
MUTANTS vs the NEW file (scratch copy mut, import printed under it, "restored == worktree: True" after each; out/mutants_new_file.out; control in the copy "21 passed in 7.94s"):
 X2   (onepager_pptx, private f-string "1 item")  "2 failed, 19 passed" — …on_the_page…[timeline], …lodestar_says_one…[render_onepager_deck_pptx]
 X2t  (onepager_pdf, the same)                    "1 failed, 20 passed" — …lodestar_says_one…[render_onepager_deck_pdf]
 MU2  (compare_pdf, " 1 rows " -> " 1 row ")      "1 failed, 20 passed" — …lodestar_says_one…[render_onepager_compare_deck_pdf]
 MU2t (compare_pptx, the same)                    "2 failed, 19 passed" — …on_the_page…[compare], …lodestar_says_one…[render_onepager_compare_deck_pptx]
 MU3  (Timeline page `_onepager_body`, "1 item")  "1 failed, 20 passed" — …on_the_page…[timeline] ("- … 1 items …" / "+ … 1 item …")
 MU3t (Compare page `_onepager_compare_body`)     "1 failed, 20 passed" — …on_the_page…[compare]
 => each of the six new ids is red BY NAME under at least one; the 15 old ids green under all six. Mutants: 6, all the brief's (X2, MU2, MU3 + the three twins); none of my own.

## D2 — comment / docstring text only (21:13Z–21:18Z)
CHECK: probes/d2_text.py — three FACTS executed on the tree (a real chromium print of 4 pages; 18 exports' bytes of both programs; a K 3 deck's per-slide line vs the items each slide holds), each statement read from the tree's own text; GREEN = the text claims what the fact shows AND carries the true words.
RED before (out/d2_before.out, exit 1): "(a) onepager.py comment: the text claims it: True | the fact: False … -> RED", the same for onepager_compare.py, "(b) onepager_common module docstring: … -> RED", "(c) timeline_source docstring: … -> RED"; "VERDICT: RED (4 of 4 statements false or unsaid)".
EDITS (src, 3 files; text only):
 (a) web/onepager.py and web/onepager_compare.py, the comment over `source = …_source(`: now "Stage Ps writes the word and prints nothing: the attribute is what the print of stage G5 (Pj, ruling R-44) is to read and set beside the marking, and until that stage no printed sheet of this page says it. Its date is the day the slide is made, …" (worded to stay true after G5 lands: Pj does not own these files).
 (b) web/onepager_common.py module docstring: "… write the sentence every exported slide and PDF page carries (the Excel and Word exports carry no such line), so a page or a printed sheet that must carry it too (LAW 1) says the slides' own words, not a copy."
 (c) `timeline_source` docstring: "``doc`` is the document the slides are drawn from — … so the count is that DOCUMENT's: the items the window keeps, not the whole list's, and not one slide's — every slide of a deck says the same count."
GREEN after (out/d2_after.out, exit 0): four "-> GREEN", "VERDICT: GREEN (0 of 4 statements false or unsaid)"; facts unchanged (print [False, False, False] x4; "{'docx': '0 of 4', 'pdf': '2 of 2', 'pptx': '6 of 6', 'xlsx': '0 of 6'}"; "each slide HOLDS [59, 59, 32] | each slide's line SAYS [150, 150, 150]").
AST (before = scratch/Ps-fix-v2/before): "onepager.py: ast.dump equal as is: True", "onepager_compare.py: ast.dump equal as is: True", "onepager_common.py: ast.dump equal as is: False | equal with docstrings blanked: True"; onepager_actions.py untouched (diff empty).
NO BYTE MOVED: probes/digest.py before vs after: `cmp` -> "DIGESTS IDENTICAL: 62 of 62 (42 exports, 20 pages)". The judge has teeth: MU2 in the scratch copy moves exactly one line, by name ("LODESTAR excel-one EXPORT /export/pdf/onepager-compare", fdf775dd… -> 6b20aa0e…, 3801 -> 3800 B).
SAME CLASS, IN THE TEST FILE's OWN DOCSTRINGS (the file D1 edits; text only; REPORTED, not hidden): "The exports always had it" -> "The exported slides and PDF pages had it … (the Excel and Word exports carry no such line)"; "what the print of G5 (Pj) and LODESTAR's studio (D2e) read" -> "the word the print of stage G5 (Pj, R-44) is to read; LODESTAR's studio (D2e, R-43) is to call the same two functions. At this head nothing reads the attribute and no printed sheet says the line."; "the count is the slide's, not the list's" -> "the count is the window's (the document the slides are drawn from; every slide of a deck says the same count), not the list's"; and my own first draft's "every export has always said" -> "the exported slides and PDF pages of 584fba9b say" (what P3 executed; "always" was not mine to claim).

## AFTER BOTH FIXES — the FINAL test file (docstrings changed after the first mutant run, so everything re-run on it)
build: test_onepager_source "21 passed in 7.81s"; words census "109 passed in 27.97s".
H's code + the final file (out/red_H_final.out): "20 failed, 1 passed in 7.12s" (the six `one_item` ids among them).
Six mutants vs the final file (out/mutants_final.out; control in the copy "21 passed in 7.83s"; "test file == worktree's: True" and "restored == worktree: True" each): X2 "2 failed, 19 passed" ([timeline] page id + [render_onepager_deck_pptx]); X2t "1 failed, 20 passed" ([render_onepager_deck_pdf]); MU2 "1 failed, 20 passed" ([render_onepager_compare_deck_pdf]); MU2t "2 failed, 19 passed" ([compare] page id + [render_onepager_compare_deck_pptx]); MU3 "1 failed, 20 passed" ([timeline] page id); MU3t "1 failed, 20 passed" ([compare] page id).

## RE-RUNS in the worktree (21:19Z–21:28Z; one process at a time; `PYTHONPATH=$W/src:$W/tests python -u -m pytest <file> -q -p no:cacheprovider`; lines in scratch/Ps-fix-v2/out/rerun1-4.out, guards.out, lockstep.out, browser.out)
tripwire test_record_2_2 "22 passed in 2.45s"; test_onepager_deck_exports "30 passed in 44.51s"; test_onepager_progress_layout (Z1/Z2/Z3) "99 passed in 9.17s"; test_monolith_split_contract "88 passed in 1.27s"; test_lodestar_server "197 passed in 34.20s"; words census "109 passed in 27.97s".
twelve POLARIS² non-browser files (PLAN-R 3's list, one process) "313 passed in 45.15s"; deck_page + links_resume + operator_content_escaping + i18n "69 passed in 40.10s"; pdf_export "2 failed, 40 passed" = the two env-only pdfdetach ONLY; progress_exports "167 passed in 11.00s".
Files that read the changed modules' SOURCE TEXT (grep `onepager*.py` / `rglob("*.py")` in tests; the text-only fix's real reach), one each: txlog_law1 "63 passed"; audit_20260923_doc "1 passed, 16 xfailed"; audit_20260923_tst "12 xfailed"; audit_findings "21 passed"; windowless_subprocess "15 passed"; bar_drill "6 passed"; no_inline_event_handlers "7 passed"; presentation_fixes "5 passed"; scoped_population_contract "7 passed"; reports/test_onepager_compare "39 passed"; layout_detect "80 passed"; day_boundary_corpus "6 passed"; exhibits_gate "1 passed".
tests/guards, 17 files one at a time: ALL green (8, 5, 8, 25, 22, 40, 17, 12, "102 passed, 2 skipped", 11, 18, 7, 179, 17, 3, 11, 8).
LOCKSTEP (expected, as before the fix): installer "1 failed, 74 passed" = test_embedded_wheel_is_in_lockstep_with_the_source_tree; test_lodestar_pyz "2 failed, 34 passed" = test_committed_pyz_is_byte_identical_to_a_fresh_build, test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim — REBUILD NEEDED. Committed pyz untouched (sha256 3d18eb81… before and after).
Browser, one file at a time: onepager_browser "4 passed"; compare_browser "9 passed"; links_browser "45 passed".
Python 3.10.20 (`-I`, out/p310.out): the three changed modules parse; "ast equal as is: True" (onepager.py, onepager_compare.py), onepager_common.py "with docstrings blanked: True".
CI's spelling (`PYTHONPATH=$W/src pytest tests/web/test_onepager_source.py`): "21 passed in 8.21s".
LAST EDIT (21:27Z, one docstring sentence of the test file: "At this head nothing reads…" -> "When stage Ps ends nothing reads the attribute yet…", so it stays true when G5 lands) — after it: build "21 passed in 8.38s"; H + file "20 failed, 1 passed in 7.47s"; MU3 "1 failed, 20 passed" ([timeline] page id), restored.
## GATE (cwd wt/Ps, after the last edit)
`python -m ruff check .` "All checks passed!"; `python -m ruff format --check .` "2025 files already formatted"; `python -m mypy src/` "Success: no issues found in 195 source files"; `bandit -q -r src` exit 0.
## END STATE (21:28Z): HEAD 584fba9b; status = the same six R-42 paths; changed by me: tests/web/test_onepager_source.py, web/onepager.py, web/onepager_compare.py, web/onepager_common.py (onepager_actions.py and the TABLE file sha256 == start); mutant copy == worktree (`diff -rq`, `cmp`); main tree `git status` 0 lines; no process of mine alive; end hashes out/end.sha.
## STATUS: FIXED (D1, D2).
## UNVERIFIED
- page_space_browser (≈290 s), caption_browser, LODESTAR's browser files, whole directories, coverage gates, the released-reader run: not re-run — 42 export digests and 20 page bodies are byte-identical before / after my edits, and no static asset changed.
- The wheel / pyz rebuild (the lead's at carry-in).
- "the Excel and Word exports carry no such line" rests on 6 xlsx + 4 docx of my probe (both kinds, K 1 and K 3, both programs' xlsx; LODESTAR has no docx route), not on every session shape.
## FOR THE LEAD
1 Beyond the three named statements I made the SAME three classes true in the test file's own docstrings (the file D1 edits; text only; listed under D2 above). No other file.
2 The six new ids run LODESTAR on EXCEL lists (one item / one row); the schedule ids of the file stay windowed. H's "1 items" / "1 rows" stays the frozen wording — a question for stage E / the operator (with Ps's finding 1, "rows" of a schedule pair), not changed here.
3 Memory: none used.
