# STAGE-E-BACKLOG — LODESTAR 2.5.0's open TEETH / TEXT / NOTE items, de-duplicated (draft, 2026-12-18)

Drafted by STAGE-F-DRAFT (read-only) from LEAD-RULINGS-A183 … A186 (sessions 17-20), the session 19 / 20 lane RETURNs,
`$B/notes/R34-*-RETURN.md`, and the items the task named from A182 (R-110 H2 / P1). Tree checked: `/home/user/b738` @
781091f (P + R1/R2 + DD carried; R3/R4 and the icon NOT carried). "Exists" = the file was found on that tree.

**Scope note (QC-2: what this list does NOT cover).** The earlier stage-E worklist (`session15/worklist/STAGE-E-WORKLIST.md`,
3,012 `- ` lines, ~135 `STAGEF-*` items) and `session12/planR/STAGE-E-G5.md` are NOT re-enumerated here: R-91 records
stage E's re-check of them COMPLETE (21 of 21 areas). Items from A176-A182 that a ruling explicitly sent to "the
backlog" are listed in section OLD below (by grep of those files for "backlog"); any other line of those worklists is
UNCHECKED by this draft.

Legend: kind = TEETH / TEXT / NOTE / PRODUCT-latent; where = tests-only | src | ci | docs | POLARIS | process.
OPEN-IN-LOOP = being fixed by a running chain now (not backlog).

## Lane P (print, LAW 1)

| id | item | source | file (exists) | where | one-line fix |
| --- | --- | --- | --- | --- | --- |
| P-1 | TEETH (minor, screen): W13's third check (the app's first link is what a pointer at its centre reaches) has no `test_mutation_*` twin; scrNoLink -> "24 passed" | P-RV4 TEETH-1; R-189 | tests/lodestar/test_lodestar_print_guard_browser.py (yes; twins at :770 cover media-all / base-display only) | tests-only | add a twin that patches `.ls-root{pointer-events:none}` in and expects the link sentence on deck / launch |
| P-2 | TEXT (nit): `test_the_print_job_runs_both_print_modules_and_only_them` says "both" for four; docstring names mutant `ciNoLodestar`, the fixer's notes `dropBothLodestar` | P-RV4 TEXT-1; R-189 | tests/guards/test_print_marking_ci_wiring.py :135-138 (yes) | tests-only | docstring words only (keep the name, or rename with a lead note) |
| P-3 | NOTE (pre-existing class): the wiring test reads `tests/\S+\.py` out of a node id; a narrowed `…browser.py::test_on_screen_…` passes it ("11 passed"); the job's floor catches it (232 < 411) | P-RV4 NOTE-1; R-189 | same file (yes) | tests-only | reject `::` in the job's pytest arguments |
| P-4 | NOTE: the launch head's "printguard FIRST" has no pin (`_LAUNCH_ASSETS` is a set); swapped order passes 287 tests | P-V2 NOTE-6 (R-186) | tests/lodestar/test_lodestar_launch.py (yes; `_LAUNCH_ASSETS` there) | tests-only | assert `printguard.js` is the first `<script>` of the launch head |
| P-5 | NOTE: redundant / cosmetic guard declarations with no behaviour witness (s1, s2, s5, g4a-d, g5, g6a, g6b, g8b); the palette label unpinned; P-V2's g6a / g8b / g5b not re-run | P-V2 NOTE-3; P-FIX4 NOTE (R-186, R-189) | tests/lodestar/test_lodestar_print_guard_browser.py (yes) | tests-only | either witness each or record each as equivalent with its printed reason |
| P-6 | NOTE (harness): `ps.printed()` ends with `emulate_media(media=None)`, which does NOT leave print media (Playwright Python: None = unchanged); a click after a print times out | P-V2 NOTE-4 = P-RV3 NOTE-3 | tests/lodestar/test_lodestar_print_sheets_browser.py :206 (yes); also tests/lodestar/test_lodestar_deck_browser.py :460 | tests-only | `emulate_media(media="screen")` (or `"null"` per Playwright's docs — measure first) |
| P-7 | NOTE (cosmetic): one line of the guard CSS comment runs 138 characters | P-RV3 NOTE-4 | src/schedule_forensics/web/static/lodestar_studio.css (yes) | src (comment) | wrap at ~100 |
| P-8 | PRODUCT-latent, POLARIS: POLARIS's print guard has NO position force — `body>*{position:absolute!important;top:-300in!important}` blanks /help and /launch's guard sheet | P-RV2 NOTE-1; R-182 | src/schedule_forensics/web/static/base.css (yes) | POLARIS | POLARIS item after 2.5.0 (R-142): the children / position force LODESTAR's loop 3 built |
| P-9 | NOTE: other (0,0,1) `!important` properties blank or split the guard sheet (transform, margin, opacity, height 0, content-visibility, font-size 0, clip-path, filter, break-*) — LODESTAR and POLARIS alike | P-RV3 NOTE-1; P-V2 NOTE-2 | — | docs (ADR limit) | DISCLOSED in ADR-0569 limit 5; build only if the lead rules the family in |
| P-CLOSED | TEETH-CI, TEETH-2, TEXT-1, TEXT-2, TEXT-B (P-V2) and P-RV3 TEXT-B | R-187 | — | — | CLOSED by P-FIX4, confirmed P-RV4 ("411 passed", W13 12 + 12, the POSITIONING comment re-measured TRUE); tree: ci.yml :269, wiring :61 |

## Lane JOIN (POLARIS base.css ink, carried with CONV)

| id | item | source | file (exists) | where | one-line fix |
| --- | --- | --- | --- | --- | --- |
| JOIN-1 | TEETH (pre-existing, also on `main`): no POSITIVE test reads the bars' print ink as black on white — only the mInk twin's anchor holds rule B's ink | R-152 | tests/web/test_cui_marking_every_sheet_browser.py, tests/web/test_onepager_deck_browser.py (yes) | tests-only | a positive witness reading the printed bar's ink (0,0,0 on 255,255,255) with Background graphics off |
| JOIN-2 | NOTE: the deck's bottom strip prints 1 px shorter (the theme's border removed) | R-152 | — | docs | record in the ADR (done in ADR-0569's draft) |

## Lane R, R1 + R2 (reader and record bounds)

| id | item | source | file (exists) | where | one-line fix |
| --- | --- | --- | --- | --- | --- |
| R-1 | TEETH (cost only): nothing holds the REST pattern's chunk size — A14 (`{1,1}`) passes 68 of 68; 8 MiB of `\\` 0.131 -> 0.990 s | R12-RV3 TEETH-1; R-192 | tests/reports/test_session_payload_bounds.py (yes; no `{1,256}` assert found) | tests-only | assert `"{1,256}" in _JSON_STRING_REST.pattern`, or count REST matches on one string |
| R-2 | TEETH (very low, pre-existing line outside the diff): the READER's own budget edge `_MAX_PADDED_CELLS` is not pinned to the cell — XB (`+ 1`) "150 passed" | R12-RV3 TEETH-2; R-192 | src/schedule_forensics/reports/xlsx_read.py :73, :300, :334 (yes) | tests-only | a workbook of exactly 20,000,001 padded cells refused / 20,000,000 read |
| R-3 | TEXT (low): W15m's docstring cites `probes/door_mem.py`, a scratch probe not in the repository | R12-RV3 TEXT-1 = R12-FIX4 NOTE-4; R-192 | tests/reports/test_session_payload_bounds.py :187 (yes) | tests-only | drop the path (the figures are in the RETURN) or commit the probe as `*.py.txt` |
| R-4 | NOTE: the scan's 3.1-3.6x per-byte cost on non-bracket text outside a string | R12-RV3 NOTE-1; R-192 | src/schedule_forensics/reports/session_payload.py (yes) | src (perf) | DISCLOSED (ADR-0570 limit 5); a leading `(?=["[\]{}])` was measured to cost bracket-dense text — joins Q14 |
| R-5 | NOTE: A15 (the scan never ends) is caught only as a hang — the suite has no per-test timeout | R12-RV3 NOTE-5 | pyproject.toml (no timeout setting found) | tests / ci | a per-test timeout on the bounds module (pytest-timeout is not a dependency: measure the cost first) |
| R-6 | NOTE: witnesses that live ONLY in `test_lodestar_py310.py` (depth at the alt text, the studio call, the PDF attachment: D2, D3, D4, D16-D18) | R12-V2 N-4 | tests/lodestar/test_lodestar_py310.py (yes) | tests-only | an in-process twin of each in test_session_payload_bounds.py |
| R-7 | NOTE (pre-existing, R-185's rule): `session_payload` echoes 20 characters of a record KEY ("…slot 'ZZSENTINELZZSENTINEL' is not one") | R12-V2 N-1; R-189 | src/schedule_forensics/reports/session_payload.py :541 (yes; R12-V2 cited :502 on its tree) | src (words) | fixed words, no echo; DISCLOSED in ADR-0570 limit 3 meanwhile |
| R-8 | NOTE (pre-existing, A0923-IMP-005 strict xfail): a workbook row `r="²"` / 4,301+ digits -> HTTP 500 at three doors; `r="٣"` / `r="３"` read as row 3 | R12-V2 N-2; R-189 | src/schedule_forensics/reports/xlsx_read.py `_row_number`; tests/audit/test_audit_20260923_imp.py (yes) | src | `isascii() and isdecimal()` + a digit-count cap before `int()`; DISCLOSED in ADR-0570 limit 2 |
| R-9 | NOTE (pre-existing): carrier-dependent file ORDER in a Compare record's sentence; a deck restores rows a workbook refuses "out of order" | R12-V2 N-5; R-189 | src/schedule_forensics/reports/session_payload.py (yes) | src | one order (the record's slots), one rule for row order at every carrier |
| R-10 | NOTE: a 3,000-deep alt text restores 3 of 4 items with no word (pre-existing toast gap) | R-184 N5 | src/schedule_forensics/reports/pptx_read.py (yes) | src | say the items left out |
| R-11 | BACKLOG (Q7): a REAL workbook with a stray cell at row 1,048,576: its export builds the dense restore sheet (width 5: 10.8 s, 13.7 MB) | R-177 Q7 | src/schedule_forensics/reports/xlsx_read.py (yes) | src | sparse restore sheet, or refuse a list whose last row is past the data by > N |
| R-12 | BACKLOG (Q14 + R-184 N2): the PDF / PowerPoint doors' constant factor (32 MiB attachment 1.48 -> 4.63 s; 60 MiB alt text 0.66 -> 13.74 s) | R-177 Q14; R-184 N2 | src/schedule_forensics/reports/pdf_read.py :40 `MAX_PAYLOAD_BYTES` (yes) | src | lower pdf_read's cap to the record's 8 MiB (a behaviour change of its own: the refusal words move) |
| R-13 | TEXT (design doc only): DESIGN-R-v2 §6 "16,379 x 1,220 = 19,983,380 cells" is 19,982,380 | R12-V2 X-1; R-189 | session18/R-design/DESIGN-R-v2.md (yes) | docs | keep it out of the ADR (done) |
| R-14 | NOTE: `if rest is None: return False  # pragma: no cover` is unreachable (kept as a guard) | R12-FIX4 NOTE-2 | src/schedule_forensics/reports/session_payload.py (yes) | — | none (recorded) |
| R-CLOSED | T-A … T-E (R12-V2, both runs), X-2, X-3, FIX4 NOTE-3 | R-189, R-190 | — | — | CLOSED by R12-FIX4; R12-RV3 (d): H13c 8 failed, D14 / D14b, S6c, H12e, X7 each red by name; X-2 / X-3 measured true at four depths |

## Lane R, R3 + R4 (headings and drawn dates) — NOT carried; its loop runs now (wf_4939646c-c30, R-193)

| id | item | source | file (exists) | where | one-line fix |
| --- | --- | --- | --- | --- | --- |
| R34-1 | TEETH T1: seven survivors that answer HTTP 500 at the real door (N8b, N15b, N15c, N15d, N14c, N13b, N12b) | R34-V1; R-193 | tests/lodestar/test_lodestar_drawn_dates.py (NOT on the tree: in the R34 patch) | tests-only | OPEN-IN-LOOP (R34-FIX1): one case per operand / slot / page |
| R34-2 | TEETH T2 (N3b), T3 (S7b warn-vs-pass toast), T4 (F6 notice on the Timeline), T5 (F10 450-minute day), T6 (F18 / F19 tone / id) | R34-V1; R-193 | tests/lodestar/test_lodestar_drawn_dates.py, tests/lodestar/test_lodestar_compare_headings.py (in the patch) | tests-only | OPEN-IN-LOOP |
| R34-3 | TEXT X1: the comment above `FIRST_DRAWN` ("a date of the calendar's first or last year has no plotted span") is not what the code does | R34-V1 X1; R-193 | src/schedule_forensics/reports/onepager.py (in the patch, :~100 of its hunk) | src (comment) | OPEN-IN-LOOP: say `plot_window`'s `lo - 183 days` / year-band reach |
| R34-4 | NOTE: `web/lodestar_actions.today_or` (an unbounded `date.fromisoformat`) has no caller in src or tests | R34-V1 N3 | src/schedule_forensics/web/lodestar_actions.py :915 (yes) | src | delete the dead function (or bound it) |
| R34-5 | NOTE (pre-existing, cause UNVERIFIED): `tests/web/test_onepager_caption_browser.py::…clears_the_last_band_on_both_pages[3]` / `[40]` "assert 495.978… > 496.5" red on 0b4dac7 AND on f197e16 (same numbers) | R34-B N4; DD-B N1 | tests/web/test_onepager_caption_browser.py (yes) | tests / POLARIS | find the cause (fonts of this image vs a POLARIS² regression); CI's browser job is the judge |
| R34-6 | NOTE: the ruled over-refusals (a 9999 start alone; year-1 dates after 0001-07-03; a record window 0001-12-31 … silently not taken — R-96's "say so") | R34-B N3; R34-V1 N2 | — | docs / src | DISCLOSED (ADR-0570 limit 9); the window sentence = OLD-2 |
| R34-7 | NOTE (operator question 3): the cost of the ruled Q3 — K moves 2 -> 3 on 3 of 58 files with a duration extra | R34-V1 N1; R-193 | — | operator | asked; default keep as ruled |

## Lane DD (data date)

| id | item | source | file (exists) | where | one-line fix |
| --- | --- | --- | --- | --- | --- |
| DD-1 | NOTE: a deck's slide count is a function of the data date (Swap / typed date can change K) | DD-V2 N-1 | — | docs | DISCLOSED (ADR-0571 limit 4) |
| DD-2 | NOTE: restoring a nothing-typed export clears a typed date on both pages | DD-V2 N-2 = R-180 F7 | — | docs | DISCLOSED |
| DD-3 | NOTE: a status date outside the plotted window is not drawn; the legend still names it (m/d/yy) | DD-V2 N-3 | — | docs / src | DISCLOSED; consider dropping the legend entry when the line is not drawn (NUMBERS: a design question) |
| DD-4 | NOTE (instrument): a mutant copy needs `tools/` and `.githooks` or server / pyz tests go red for the copy's sake | DD-V2 N-5; P-FIX4 NOTE; DD-FIX2 | — | process | add to the brief template |
| DD-5 | NOTE (R-178 answer 4): the F-1 words are provisional — re-ask the operator in plainer words with a screenshot | R-178 | — | operator | stage F hand-off question |
| DD-CLOSED | DD-V1's 8 TEETH (V4 first), E8 TEXT, DDV1-X1 (two onepager.py docstrings), DD-V2 T-1 … T-4 + TEXT-1 | R-189, R-192 | — | — | CLOSED: DD-FIX1; DD-FIX2 (tree session_payload.py :1440); lead at carry-in (tree onepager.py :3464-3465); DD-FIX3 + DD-RV2 "73 passed", 7 of 7 red by name; TEXT-1 re-pinned (tree test_lodestar_status_date.py :813-827) |

## Lane RS (restored shading)

| id | item | source | file (exists) | where | one-line fix |
| --- | --- | --- | --- | --- | --- |
| RS-1 | NOTE: the settings test's docstring claims "the state the scripted route answers"; it reads only the served page | R-162 N1 (RS-RV1 N1) | tests/lodestar/test_lodestar_restored_shading.py :500 (yes) | tests-only | docstring words, or add the JSON route's read |
| RS-2 | NOTE: the title case has no witness that the title was taken | R-162 N2 (RS-RV1 N2) | tests/lodestar/test_lodestar_restored_shading.py (yes) | tests-only | assert the restored title on the page |
| RS-3 | NOTE: the notice sits below the first screen at 1440 x 1100 | RS-V1 (R-162) | src/schedule_forensics/web/lodestar_studio.py (yes) | src (UI) | operator's call; DISCLOSED |
| RS-4 | NOTE: the notice stays while a date window hides every shaded bar | RS-V1 (R-162) | same | src | operator's call; DISCLOSED |

## Lane CONV (converter pin)

| id | item | source | file (exists) | where | one-line fix |
| --- | --- | --- | --- | --- | --- |
| CONV-1 | POLARIS: `tools/mpxj/setup.sh` / `setup.ps1` compile without `--release 17` (a Java-21-only class, refused by the pin) | CONV Q12; R-139 | tools/mpxj/ (yes) | POLARIS | add `--release 17`; with the POLARIS converter item |
| CONV-2 | POLARIS: the installed POLARIS runs the July converter (no work records); POLARIS's Java lookup returns JAVA_HOME without asking its version | R-139 Q8, R-142, R-156, R-157 | src/schedule_forensics/importers/mpp_mpxj.py (yes) | POLARIS | ONE POLARIS item from main after 2.5.0 |
| CONV-3 | NOTE: the README's SF_MPXJ_HOME advice (root README :486) points at POLARIS's folder, which LODESTAR now refuses | R-146 | README.md :486 (yes) | docs | the lead's close-out edit (README-CHANGES §6) |
| CONV-4 | NOTE: measure an old-format (.mpp 2007 or older) file's TimephasedData before anyone relies on one | R-142 (2) | — | backlog | no build |

## Icon

| id | item | source | file (exists) | where | one-line fix |
| --- | --- | --- | --- | --- | --- |
| ICON-1 | TEXT: README states the icon-cache premise as fact | ICON-V TEXT; R-189 | lodestar/README.md (in the icon patch) | docs | the lead at carry-in (README-CHANGES §4) |
| ICON-2 | TEXT (nit): the pin test's docstring "fails here by size" — it fails by PIXELS | ICON-V TEXT; R-189 | tests/desktop/test_desktop_icon.py (in the patch) | tests-only | the lead at carry-in |
| ICON-3 | NOTE: in-page marks still "✦ LODESTAR" / "Take a star fix" | ICON-B / ICON-V NOTE; R-189 | src/schedule_forensics/web/lodestar_launch.py, lodestar_shell.py (yes) | operator | operator's question 2 (default: leave) |

## Cross-lane / process

| id | item | source | file (exists) | where | one-line fix |
| --- | --- | --- | --- | --- | --- |
| X-1 | NOTE: the .mpp "LODESTAR is stopping" flake (2 in lane P's gate, 27 in R1 + R2's, combined runs under load; each passes alone; CI's full suite did NOT show it). `mpp_bridge._STOPPED` is process-global (tree :565); `tests/lodestar/conftest.py` swaps a fresh Event per test. The lead's HYPOTHESIS (UNVERIFIED): a Quit's `stop()` after its test's teardown sets the NEXT test's Event; six bisect pairs did not reproduce it | R-192 | src/schedule_forensics/lodestar/mpp_bridge.py, tests/lodestar/conftest.py (yes) | tests | find the leaking test or disprove the hypothesis |
| X-2 | NOTE: a process with a moved clock sweeps other processes' in-flight conversion folders in a shared /tmp (agents now use a private TMPDIR) | R-192 (DD-FIX2) | src/schedule_forensics/lodestar/mpp_bridge.py (yes) | docs / src | README limit with STAGEF-002's sweep sentence; measure whether the 300 s rule should use the folder's own age, not the clock |

## OLD — items an A176-A182 ruling sent to "the backlog" (by grep; status not re-measured unless said)

| id | item | source | file (exists) | where | one-line fix |
| --- | --- | --- | --- | --- | --- |
| OLD-1 | R-110 H2: the render is quadratic in a register cell's length (32,767 characters 71 s) | R-110 (A182) | src/schedule_forensics/reports/onepager_risks.py (yes) | src | find the quadratic loop; named in ADR-0570 limit 11 |
| OLD-2 | R-110 P1: a POST with neither fetch metadata nor Origin switches the marking (IE 11 / Firefox < 70 from another site — UNVERIFIED by the lead) | R-110 (A182) | src/schedule_forensics/lodestar/server.py (yes) | src | refuse such a POST, or name it in the ADR (done: ADR-0570 limit 11) |
| OLD-3 | R-96: a record whose window cannot be read restores with no window and the page does not say so (~20 min, tests + one sentence) | R-96 (A181) | src/schedule_forensics/reports/session_payload.py `_window` (yes) | src (words) + tests | name the dropped window in the restore sentence |
| OLD-4 | R-93 N4: a record's data date that is a JSON number silently means the computer's date — STILL OPEN by reading (tree session_payload.py :1356-1363: `isinstance(today, str)` else None, no refusal) | R-93 (A181) | src/schedule_forensics/reports/session_payload.py (yes) | src | refuse a non-string, non-null `today` by name (R-94's rule) |
| OLD-5 | R-93 N3: the risks upload answers 500 on a 400-digit figure — status UNVERIFIED here | R-93 (A181) | src/schedule_forensics/reports/onepager_risks.py (yes) | src | measure first; bound the impact figure's digits |
| OLD-6 | R-93: macOS on Python 3.10 runs `osascript` by bare name (the same class as lane S's PATH rule) — UNVERIFIED | R-93 (A181) | src/schedule_forensics/lodestar/__main__.py (yes) | src | README limit; fix on a macOS host |
| OLD-7 | R-80 (iv): "1 swimlanes" in the studio headline | R-80 (A181) | src/schedule_forensics/web/onepager.py ~:776 per R-80 (yes; `reports/onepager.py` :1949 / :4793 keep 2.4.0's "1 swimlanes" bytes by ruling) | src (words) | plural rule — but an Excel list's bytes are pinned to 2.4.0's: a ruling first |
| OLD-8 | A179 V3: POLARIS²'s every-text contrast sweep (~1 h) | R-67 / R-68 (A179) | tests/web (yes) | tests / POLARIS | POLARIS item |
| OLD-9 | A178: one-slide list on screens wider than ~1436 px (193 px native / 184 px fallback at 1920) — an older defect | R-55 (A178 :194) | src/schedule_forensics/web/static/lodestar_studio.css (yes) | src (UI) | measure on the final tree |
| OLD-10 | R-148 (process): marking a PR ready starts the Codex review (~5-6 min); the lead merged before it finished on #759 | R-148 | — | process | wait for the Codex summary before squash-merging #738 |
