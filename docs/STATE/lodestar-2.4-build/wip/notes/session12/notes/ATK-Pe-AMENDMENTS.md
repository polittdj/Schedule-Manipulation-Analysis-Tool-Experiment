# ATK-Pe-AMENDMENTS — the attack on `planR/briefs/G6/Pe.md` (draft by Pe-plan), A178, 2026-12-08, Opus 5.5, at d5935f66
Tree `scratch/Pe-atk/t` = `git archive d5935f66 src tests tools pyproject.toml lodestar` (import printed under it). Probes
`scratch/Pe-atk/probes/{a1..a5,b1..b3}.py`, outputs `scratch/Pe-atk/out/`. Notes `notes/Pe-atk.md`. The brief was NOT edited.
Verdict: the brief's structure stands; four premises FALL (E7, E9, MA3, MC4), F-2 is NOT a defect at d5935f66, and one real gap
(LODESTAR's painter over the population's decks) is missing.

AMEND 1: F-2 is FIXED at d5935f66, not open. Say so in the TASK line, E3 and C2: A3 / C2's F-2 asserts are REGRESSION guards; the LOOK
(D) records the eye on a fixed thing. POLARIS² never had F-2 (band AND chip both `laneVar(ln.color)`, onepager.js :118/:155,
onepager_compare.js :155/:213) | b1.out (chromium, both pagers, every page): `LODESTAR timeline-006 page 1 … index>=10 10 band!=chip 0`,
`page 2 … index>=10 18 band!=chip 0`; `compare-014 page 1-3 … index>=10 6/15/14 band!=chip 0`; `POLARIS2 … band!=chip 0` on all 5
pages; pageerrors []. lodestar_slide.js `laneHue` reads `ln.color` (D2p).

AMEND 2: MA3 is an EQUIVALENT mutant — replace it. "pptx Lane edge from lane.index" cannot redden A3: LANE_PALETTE has 10 hues and
`color == index % 10` on every lane. New MA3: the edge's hue from the lane's PLACE on its slide (`enumerate(lay.lanes)`), pptx AND pdf
(`pdf.py _lanes` :864/:877) — red on timeline-006 page 2. Same for POLARIS²'s half of C2: `laneVar(ln.index)` is equivalent; only a
PLACE mutant can redden it | a3.out: `LANE_PALETTE 10 LANE_COLORS 10` / `decks K>=2 117 lanes on pages 2709 color != index%10: 0
place-hue != colour-hue: 1361`.

AMEND 3: E9 FALLS — `twin_xlsx(case.rows)` uploads to NO deck. B1 (and any upload in C) loads with `pop.workbook(case.rows)` (prior /
current with `slot=`), and only for cases WITHOUT a register — or uploads the register too (`/onepager[-compare]/risks/upload`,
`pop._risk_workbook`). Assert `pages == pop.session(case)`'s pages first (print) | a2.out: `twin_xlsx(rows) codes [303] K got None
want 2` (all four cases); `pop.workbook(rows) … pages equal True` for timeline-006 / compare-068 / timeline-005; compare-014 (3 risks)
`pages equal False items/page [25, 27, 28] vs [29, 28, 26]`.

AMEND 4: E7 FALLS and MC4 is not a mutant that flips — C3's option A has no instrument. The strip's fill is NOT in the page-print PDF
even on the sheets that ARE marked (the page banner's background does not print; Pj's sheet strips print it via print-color-adjust),
so the fill reader reads 0 on sheets 1 and n too, before and after any text-only fix; and `.cui-banner{position:fixed}` makes it
WORSE in this Chromium. Per the brief's own clause: STOP C3 option A; default becomes option B (C1's sheet census scoped to slide
sheets, the gap named in the module docstring and the RETURN) — the lead rules (Q-Pe1) | b2.out: slide `poppler [2, 2] | strip-fill
[2, 2]`; window-holds-nothing Letter `poppler [1, 0, 0, 0, 0, 1] | strip-fill [0, 0, 0, 0, 0, 0]`, A4 `[1, 0, 0, 0, 1] | [0, 0, 0, 0,
0]`; b3.out (MC4 applied): Letter `poppler [0, 0, 0, 0, 0, 2]`, A4 `[0, 0, 0, 0, 1]`, strip-fill all 0.

AMEND 5: R-56 is RULED a separate POLARIS PR (lead task "LAW 1: printed sheets 2..n-1"). A `strict=True` xfail in #738 on code that
PR changes goes RED on whichever branch first holds both — a cross-PR wedge. Whatever Q-Pe1 rules, C3 must not be a strict xfail in
#738 unless the lead names the order of the two merges | LEAD-RULINGS-A178 R-56 "RULED: not fixed in #738 (POLARIS frozen …); taken
to the operator as a POLARIS fix in its own PR".

AMEND 6: A2's expected marking for LODESTAR is `web.lodestar_shell.marking(ls.unclassified)[1]`, NOT `web.chrome._cui_marking(st)` —
`LodestarState` has no `ai_config` (AttributeError) | server.py :101 `from …lodestar_shell import NAME, lodestar_page, marking`, :921
`_cls, text = marking(st.unclassified)`; probe: `LodestarState().hasattr('ai_config') False`.

AMEND 7: A1's cross-program equality sees ONLY the route wrapper: both programs' routes call the SAME `onepager_actions` functions,
so MA1 "POLARIS²'s pptx route writes deck.pages[:1]" has no seam in the route (the deck is built inside the shared action, and such an
action mutant is already red in `test_a_k_slide_deck_is_k_slide_parts_in_order`). New MA1: POLARIS²'s route hands the CLOCK as the
data date (`*_onepager_dates(st)[1:]`) or another marking — red in A1 by the name map | app.py :4378-4380 `op_actions.onepager_pptx(st,
*_onepager_dates(st)[:1], marking, "POLARIS²", _onepager_dates(st)[1])`; server.py :935 `actions.onepager_pptx(st, today, text, NAME,
made)`.

AMEND 8: "ONE frozen clock" — say HOW: `monkeypatch.setattr(web.app, "_onepager_dates", …)` (every POLARIS² One-Pager route reads it
as a module global: app.py :4315, :4379, :4390, :4402, :4467, :4478 — the only `date.today()` is in it) and `LodestarServer(0, ls,
CLOCK)` (its 3rd argument IS the clock, server.py :636). Then E1 is byte-equal, not "equal but subtitle" | a1.out (both on the real
clock): `timeline-006 K 2 2 pages equal byte for byte: True`, `compare-068 K 3 3 … True`; xlsx `names equal True`, one sheet differs,
`equal after map: True`.

AMEND 9: C2's decks cannot show a later-page colour fault: timeline-006 / compare-068 page 1 already draws all 10 colours, so a page-2
sweep sees no hue page 1 lacks (MC3, a VIEW-wide token, is already red in `test_lodestar_studio_browser.py::
test_every_text_reaches_wcag_aa_in_every_view[*]`). Add `timeline-005-dense+long-tasks` (page 2 brings POLARIS² colours 5-9, LODESTAR
hue `PAL[5]`) and make MC3 a token of a hue ONLY page 2 draws (e.g. `--lane-7-ink` / `--viz-6-contrast` set to its bar) — red on page 2
by name, green on page 1 | a4.out: `timeline-006 … new on later pages POLARIS2 [[]] LODESTAR [[]]`, `compare-068 [[], []]`,
`timeline-005 … POLARIS2 [[5, 6, 7, 8, 9]] LODESTAR [[5]]`; 55 decks carry such a page.

AMEND 10: A GAP the DEDUPE list misses: LODESTAR's painter is judged on the population's OLD one-slide layouts only
(`test_lodestar_page_space_browser.py::_population` = `pop.build(case)`), never on every page of the population's K >= 2 DECKS; Pj
holds that for POLARIS² only (44 + 64, risk cases excluded). Add to the browser module C4
`test_every_page_of_every_deck_of_the_population_is_painted_by_lodestar` — `deck_json` pages of every K >= 2 case (risk cases
INCLUDED: LODESTAR draws a register) painted by the studio's `_PAINT`, judged against `deck_oracle._page_expect`; red first by one of
that file's existing painter mutants (e.g. "ignores the label's lines") | a3.out `decks K>=2 117` (with risks); test_lodestar_page_
space_browser.py :291-299 `_population` builds `pop.build(case)`; :320 the sweep asserts `len(slides) == 324` (one slide per case).

AMEND 11: A2 "every PDF page of LODESTAR's (annex included)": the named cases carry NO link (timeline-006 links 0, compare-068 0), so
no annex exists. Add one cross-slide link (`act.edit_links`, a row on page 1 to one on page K) and assert pdf pages == K + annex pages
(> K), typed; elsewhere B1's "pdf pages >= K" becomes == K (no link) — `>=` cannot see MB2 if an annex is ever added | a2.out
`timeline-006-many-lanes links 0`, `compare-068 … links 0`; test_onepager_deck_exports.py :599-612 (the annex needs a link).

AMEND 12: The five-marks FILE name must be put in the state (as D2e's / Pj's tests do), not uploaded: a client writes `"` as `%22`
| test_onepager_deck_browser.py `_uploaded` docstring "a client writes a `"` in a file's name as `%22` (printed on this build)";
test_lodestar_progress_page.py :1814 builds `LodestarState(onepager=_list(rows, file))`.

AMEND 13: B1's "K typed from D2e" for D2e's PRIOR ALONE is not a D2e number (D2e typed the PAIR: K 3, 41/8/5 …). Print PRIOR alone's
K and items per page first, type them with that provenance | STAGE-E-G5 N7 "the pair: K 3"; no line names PRIOR alone.

AMEND 14: B1 partly duplicates `test_lodestar_deck_studio.py::test_a_k_slide_list_shows_every_page_and_leaves_nothing_off[timeline|
compare|schedule|ssi-window]` (`/api/state`'s `pages`, K, continued, union) and `::test_law_1_the_pages_carry_data_only` (state, HTML,
preview, a call). Add both to DEDUPLICATED; B1 keeps ONLY what is new: the round trip over real HTTP — export routes at K >= 2, restore
of each, `/marking`, `/undo` | test names read at d5935f66 (deck_studio :370, :568; `_studio_state` is the function, not HTTP).

AMEND 15: R-57 (17:15Z, after the draft) changes Pj's `onepager.js` / `onepager_compare.js` (a MutationObserver re-fit) and proved CI's
fonts differ (Liberation Sans for Calibri on the runner; Carlito here). Pe's head is the lead's head AFTER R-57's fix, not d5935f66;
and the browser module runs once more under CI's font set (`FONTCONFIG_FILE=$B/scratch/PjCI-fix/fc/fonts-ci3.conf`) before RETURN; no
C assertion compares measured widths across the two programs without R-57's 0.5 % tolerance | LEAD-RULINGS-A178 R-57 1-2;
notes/PjCI-fix-RETURN.md line 5.

AMEND 16: "assert the port is not 8797-8813 nor 47931" on a port-0 bind is a random red (47931 lies in Linux's ephemeral range,
32768-60999): re-bind until the port is outside the set, never assert | `_COMMON-R4` "No port 8797-8813, not 47931".

AMEND 17: Names: POLARIS²'s Compare pager / sheets are `#opcPager`, `#opcPageNext`, `#opcPageOf`, `#opcPrintPages` built by
`onepager_links.js` (`prefix + "PageNext"` :283, `prefix + "PrintPages"` :237) and the sheet class is `.op-print-page` on BOTH pages
(no `.opc-print-page`) | grep at d5935f66.

SURVIVED (checked, no amendment): E1 page counts (a1); E4 42/34 and 46/44, timeline-006 max 37, compare-014 max 44 (a5); E5's
6/5 sheets [1,0,…,1] (b2); POLARIS² has no PDF route (a1: 404); every DEDUPE test name exists at d5935f66 (the marking pair as
`…_source_pptx` / `_pdf`); the three OWNS files do not exist and no other stage owns them; a `test_onepager_deck_render.py` in BOTH
tests/reports and tests/web collects (scratch: "2 passed"); `deck_oracle.judge`, `_page_expect`, `dom_scene`, `SVG_TEXTS`, `pair`,
`PAIR_PAGES`, `_pdf_pages` (pure Python) exist; MC2 (PAL[index % 6]) has teeth (index >= 10 on both decks).
A2's Compare half is NEW (kept): mutant m1 (scratch copy; `pptx.py` Compare slide's top strip drawn only `if not (carrying and
settings is None)`) -> deck_exports + painters "3 failed, 127 passed", the three reds ONLY `test_a_fitting_deck_exports_the_old_bytes
[pptx|pdf|xlsx]` (a K = 1 digest the mutant also touched; pristine copy "3 passed"): no marking test names a Compare deck's later slide.
