# LEAD RULINGS — session A178 (lead on Opus, NOT Fable), 2026-12-07 ~13:29Z, on the G4 drafts' attacks. WIN over the G4 briefs.
Read with: the drafts `$B/planR/briefs/G4/Pb.md`, `Pq.md`; the attacks `$B/notes/ATK-Pb-RETURN.md`, `ATK-Pq-RETURN.md`,
`$B/notes/G4-CRITIC-RETURN.md` (their amendment WORDS are part of the brief where a ruling below ACCEPTS them). Every NUMBERS /
LAW 1 line waits for a Fable check (stage E). LEAD-RULINGS-A176 and -A177 stand except where this says otherwise. HEAD = d20f393d.

## R-27 (ZF-09) — the headline's "on K slides" and the deck's swimlane count are BUILT now (Timeline headline, the studio's HUD
SWIMLANES, POLARIS²'s Timeline headline): `slide_sentences(…, slides=len(deck.pages), lanes=deck_lanes(deck))`, red first, mutant
"lanes from page 1". NUMBERS — stage E has the final word (the operator's prompt lists ZF-09 after the reset: built here as Pa's
`slide_sentences` was in G2, precedent). Compare's sentences carry no slide count: unchanged. RECORD for stage E: t3-ssi-timeline-window
reads "816 swimlanes, 86 milestones and 783 activities on 29 slides" (H: 39 drawn) — ATK-Pb-14.

## R-28 (Q-Pb1, Q-Pb2, Q-Pq5, ATK-Pb-01/02) — THE PAGES DATA, both programs. NOTHING extra at K = 1.
LODESTAR `/api/state` and `/api/preview`: `"layout"` = page 1 (meaning unchanged). NEW keys, appended LAST: `"pages"`,
`"continued"`, `"more"` — ALL THREE `null` at K = 1 and when `layout` is None; at K >= 2 `pages` = every page's `layout_json` /
`compare_layout_json` (page 1 included, index = page - 1), `continued` / `more` = the deck's K lists. The HTML boot block keeps
`continued` / `more` and POPS `pages` (as it pops `regions`): the 2 MB page bound (`WEIGHT_BYTES`) holds UNCHANGED. A script booting
with `continued` of length >= 2 and no `pages` asks `GET /api/state` ONCE and TAKES `pages` only — `S.pages = r.pages` when
`r.continued` deep-equals `S.continued` — NEVER `apply` / `swap` (ATK-Pb-01: the banner is lost; TEST: a K >= 2 list uploaded by the
no-JS route keeps `#lsBanner`). The pager is created when `pages` is there. `printSlide` awaits that fetch if it is pending; a print
from the browser's own menu in the first instant of the boot is UNVERIFIED (record it). K = 1 STATE: H's bytes plus the three `null`
keys, EXCEPT the five AT_THE_FLOOR cases, compare-030's notes and the words R-31 moves — each by name; the test proves no other byte
moves. WEIGHT (record, no new bound): Pb PRINTS the SSI pair's `/api/state` bytes (ATK measured ~2.58 MB at K 15) and the swap's
seconds of `test_an_answer_for_the_largest_pair_stays_within_its_bound` under `--cov=schedule_forensics` AND without (the R-20 lesson:
CI's test job traces). If the swap under `--cov` exceeds 4.0 s (80 % of `WEIGHT_SWAP_S`), STOP that part and report: no bound moves.
POLARIS² (Q-Pq5 DEFAULT): `#opPages` / `#opcPages` = the whole `deck_json` / `compare_deck_json` at K >= 2 ONLY; absent at K = 1.

## R-29 (Q-Pb4, Q-Pq2) — ONE link-count rule for both programs: "Logic links not drawn — N of M", N = the links drawn on NO page
(`(pred, succ, kind)` not in `deck_links(deck)`), M = every link; each note of `deck_link_notes(deck)` listed once (a cross-slide link
names both ends, R-25 (4)). `drawn` (state and rail) from `deck_links(deck)`. NUMBERS. Mutant: the count from the notes ("2 of 3").

## R-30 (Q-Pb3, Q-Pq3, critic 6, ATK-Pb-09/11, ATK-Pq-07) — DEAD CODE, one rule: a stage deletes a helper G4 leaves without a caller
ONLY when the deletion and every pin it moves lie in ITS OWN tree. Pb DELETES `_left_off_notices` / `_left_off_titled` (+ the imports
left unused, + its own `TABLE` line in `test_lodestar_schedule_words.py`). Pq KEEPS `web.onepager.left_off_block` and `left_off_notice`
(no src caller after G4 — their `TABLE` line is in Pb's file, another tree): RECORDED as dead for stage F. Pq moves NO literal holding a
`_STEM` word into a new qualname (ATK-Pq-07). `[reports.onepager.legend_chips_note]` is RE-TYPED `never:` (handed == 0), red first by a
mutant that hands it a schedule — never dropped from the parametrisation (ATK-Pb-09).

## R-31 (Q-Pb5, ATK-Pb-15, critic 4 / 8) — WORDS true at EVERY K (the operator may reword; record the question).
Pb: TOUR "export" -> "POWERPOINT hands back every slide the page shows, as native, editable shapes. …" (rest as H); the palette's
"Print the slide as PDF" and `_export_section`'s "Every export carries the slide" -> words true at K >= 2 (the builder proposes the
smallest true wording, prints old -> new); `list_to_slide`'s caption KEPT. Pq: the read-me at K >= 2 "What you see is one slide of the
K:" (K = 1 byte-equal); `links_list`'s aria-label "Logic links on these slides" at K >= 2 — TESTED at K 2 and at K 1 (H's label);
`links_form`'s "every link you add is drawn on the slide …" made true at every K (a link joining two slides is drawn on neither) —
FIRST prove `links_form` is not rendered by the LODESTAR studio (grep + probe); if it is, STOP that part (it would move Pb's K = 1 pins).

## R-32 (Q-Pb6, ATK-Pb-12) — LAW 1: EVERY printed studio sheet carries the SOURCE line, K = 1 included.
At H the studio's printed sheet carries the two marking strips but NO source line (`.ls-prov` lies outside the print zone) — a
pre-existing LAW 1 gap ("the marking strips and the source line on EVERY exported slide, page and printed sheet"). Pb adds, per sheet,
a print-only source line beside the strips: the SAME string the export actions hand `render_*_pptx(source=…)` for this session —
quote the producer line; use `model.prov` ONLY if a probe proves it byte-equal to that string on a timeline, a compare and a schedule
session; else STOP that part. The K = 1 print pins (`test_print_is_the_slide_alone_marked_on_white_on_one_sheet` and its mutation twin)
are RE-PINNED BY NAME (reason: LAW 1, R-32) — red first on H's code. LAW 1 — stage E. Pe (G6) judges it on every sheet.

## R-33 (Q-Pq1) — THE INTERIM (after Pq, before Pj): the DEFAULT notice — `id=opDeckNote` / `opcDeckNote`, `class="notice ok"
role=status`, from ONE constant, K >= 2 only, counts only, no `_STEM` word: "This page draws slide 1 of {k}. ⤓ POWERPOINT holds all {k}
slides, and ▦ DATA lists every item." RECORD for Pj's brief: Pj's script REMOVES it when it builds the pager (and the interim link
listing, ATK-Pq-09: a link listed as drawn may sit on a later slide — Pj's pager makes it true).

## R-34 (Q-Pq4, critic 1) — THE DENSE BROWSER PINS, GRANTED (else G4's push is red on CI's `browser` job):
Pq: `tests/web/test_onepager_page_space_browser.py` — ONLY `test_the_page_as_painted_keeps_the_slide[compare-dense|timeline-dense]` and
`test_mutation_a_text_inside_a_bar_in_the_lower_ink_is_named[daylight-dense-var(--panel)-5]`: page 1 as painted judged against page 1
of `#opPages` / `#opcPages`; the union of the blob's pages == the case's rows, each once; the ink mutant planted on a lane page 1 draws.
Pb: `tests/lodestar/test_lodestar_page_space_browser.py` — ONLY `test_the_slide_as_painted_keeps_the_page[compare-dense|timeline-dense]`
(and any dense twin in that file a printed red names): EVERY page painted through the pager, judged against `pages[k]`; the union ==
the case's rows, each once. Each red first by name on H's code; re-pinned with the reason "nothing is left off for space (ruling 23)".

## R-35 (Q-Pq6, critic 2) — THE CHANGE SUMMARY OF A SPLIT SWIMLANE: RECORD, no sentence in G4. VERIFIED (ATK-Pq-06, critic box.py):
each part of a continued swimlane draws a box counting the WHOLE swimlane (75) and naming rows drawn on other slides (PLAN-R b.4 LP6's
design); H's left-off warning said so (`SUMMARY_COUNTS_ALL`); after G3 no deck note and after G4 no page or studio sentence says it.
PLAN-R 5 lists "the change-summary box per part" for stage E: NUMBERS / words, stage E and the operator decide. G4's re-pins assert
today's behaviour (each part's box counts its whole swimlane) with a comment "R-35: stage E decides the disclosure".

## R-36 — THE ATTACKERS' AMENDMENTS, ACCEPTED with their exact words: ATK-Pb 01, 03, 04, 05, 07, 08, 10, 13, 14; ATK-Pq 01, 02, 03,
04, 05, 07; critic 3, 4, 5, 7. KEYS (ATK-Pb-03): ← / → page the deck when focus is not in a field and no Ctrl/Meta/Alt/Shift;
PageUp / PageDown ONLY with focus in `#lsSlideBox`, `#lsPager` or full screen. FIRST prove (grep + a probe) that no handler of the
studio already binds ← / → (the scrubber, the rail, the tour, the palette); if one does, STOP that part. `view.at` = 0 on a program-page
change and on upload / example / clear / swap; else kept while < K, else K - 1 (ATK-Pb-10). MUTANT CAPS: Pb 5, Pq 6.

## R-37 (ATK-Pb-06, ATK-Pq-12, records for G5 / G6) — D2e's G5 brief will own, BY NAME, Pb's K = 1 digests and DOM literals for
whatever its page line moves. Pj reads `#opPages` / `#opcPages`, removes the deck note (R-33), and paints the marking strips and the
source line on EVERY page from page-level data (the deck page keys hold no source / marking). Pe judges both.

## R-38 — THE G4 JOIN (lead, at carry-in): Pb and Pq in one tree; re-run the words census (`test_lodestar_schedule_words.py` whole),
both page-space browser files, the twelve POLARIS² files, PLAN-R 3's set, then the WHOLE suite with `--cov` in two halves.

# BUILD RULINGS — A178, 2026-12-07 ~15:50Z (Pb builder PARTLY: R-32 STOPPED; the operator chose "Trim it" at 91 % of the weekly limit)
## R-39 (R-32 STOPPED, Pb) — DEFERRED TO G5 as ONE ruling for BOTH programs. Pb's probe: the studio's `model.prov` ("SOURCE: long.xlsx ·
DATA DATE …") is NOT the exports' source line ("Source: long.xlsx · 130 items · generated … by LODESTAR"), whose producer is local to
`web/onepager_actions.py` (owned by no G4 stage). Pj's draft meets the same choice for POLARIS² (Q-Pj1). G4 ships H's printed sheet
for the source line (no regression: the gap is H's; recorded), every K >= 2 sheet with BOTH marking strips. G5's rulings expose the
export source string once and print it on every sheet of both programs. The K = 1 print pins stay unmoved in G4. LAW 1 — stage E.
## R-40 (FINDING, Pb: performance, RECORD for the operator / stage F) — the studio's `/api/swap` on the SSI pair (2,126 tasks, K 15):
H 2.36 s -> 5.95 s untraced (14.8 s under --cov; H 6.99 s); the compare deck alone 4.11 s. `test_an_answer_for_the_largest_pair_stays_
within_its_bound` times only the FORM swap (0.09 s), so no bound fires. The deck's cost is Pa's (`reports/`, not G4's): no G4 change.
A second check re-measures it (min of 3, load printed); the operator is told.
## R-41 (TRIM) — after each chain's one fix, ONE independent second check (v2, the NUMBERS oracle) per stage; NO further fix agent.
v2's defects come to the lead, who fixes small ones in the carry-in tree (red first) or STOPS and rules.

# G5 RULINGS — A178, 2026-12-07 ~17:30Z (ATK-Pj SOME-REFUTED; ATK-D2e BLOCKING on R-39 only; G5-CRITIC 11 GAPS + the R-39 owner
# table). The operator RESET the weekly limits (~16:10Z): from G5 every agent runs on FABLE, with the FULL chain (v1 + fixes, v2 +
# fixes). These WIN over the G5 drafts `$B/planR/briefs/G5/Pj.md`, `D2e.md`; the attackers' amendment WORDS are part of the briefs
# where accepted below.
## R-42 (R-39's OWNER) — a pre-stage G5a = `Ps`, ALONE, BEFORE G5 (G5-CRITIC option A′: no file twice in G5, none shared with G5a).
Ps OWNS: `web/onepager_common.py` (NEW functions `timeline_source(...)`, `compare_source(...)` returning EXACTLY the string each export
action hands `render_*(source=…)` today — the four local f-strings in `web/onepager_actions.py` `onepager_pptx` / `onepager_pdf` /
`compare_pptx` / `compare_pdf`), `web/onepager_actions.py` (those four call sites call them; EVERY export byte unchanged: Z1/Z2/Z3,
`test_record_2_2.py` "22 passed", `test_onepager_deck_exports.py`, the released-reader run), `web/onepager.py` /
`web/onepager_compare.py` (the page's source word on EVERY K: PREFER a `data-source` attribute on the existing `#opHost` / `#opcHost`
over a new element — a new element only if a printed probe shows the attribute costs more pins), `tests/lodestar/
test_lodestar_schedule_words.py` (the TABLE lines its new qualnames need — G5-CRITIC gap 2), NEW `tests/web/test_onepager_source.py`
(the page word == the `source=` captured at the export route, timeline / compare / a schedule pair through LODESTAR's export, the clock
frozen; red first). NUMBERS: none. LAW 1: the source string is FILE NAMES and counts: a file NAMED with the five marks (G5-CRITIC gap 6)
reaches the attribute escaped, no element made. Record for stage E: the string carries the CLOCK's date ("generated …"), not the data date.
## R-43 (D2e, after Ps) — the studio's source line: D2e is GRANTED `web/static/lodestar_studio.js` and `.css` (Pb's in G4: in sequence)
and the state key `source` (= Ps's function, every K) in `web/lodestar_studio.py`; the line is BUILT BY SCRIPT at print time on every
sheet (K = 1 included) beside the two strips — no server-rendered element, so the K = 1 DOM census (`594 / 878`) holds; `_as_h` pops
the new key by name and `STATE_KEYS` gains it (G5-CRITIC gap 3; ATK-D2e-04: H's 18 literals stay). Both studio print pins
(`test_print_is_the_slide_alone_marked_on_white_on_one_sheet`, `test_print_gives_every_page_its_own_marked_sheet`) EXTENDED by name,
red first: each sheet's source text == the state's `source`, ONE per sheet (G5-CRITIC gap 4). `test_lodestar_page_hygiene.py` joins MUST
HOLD. LAW 1 — stage E.
## R-44 (Pj) — POLARIS²'s print = ONE MARKED LANDSCAPE SHEET PER SLIDE, K = 1 INCLUDED (Q-Pj2, Q-Pj5): H prints the whole page and the
slide's sheet carries no marking strip (G5-CRITIC gap 5: timeline-000 `marking [1,1]` on 2 sheets with the slide unmarked; compare-000
`[1,0,0,0,1]`) — a LAW 1 gap the CSS cannot cure (ATK-Pj-09). Each sheet: both strips (`print-color-adjust:exact`, ATK-Pj-03) and the
source line from Ps's `data-source` (R-39). COST, recorded for the operator: the page's notes, link list and table no longer print (the
exports and ▦ DATA carry them). Q-Pj1 DEFAULT REVERSED: the source line is the EXPORT's string (Ps), not the `.prov-chip`.
## R-45 (Pj, the rest) — Q-Pj3 ONE-SHOT (ATK-Pj-01's words); Q-Pj4 default (the pager after the chart frame; full screen left by ✕);
← / → do NOT page while `.cf-scroll` overflows sideways (ATK-Pj-06: a zoomed slide pans, as at H); ATK-Pj 02, 03, 04, 05, 07, 08, 10,
11 ACCEPTED (T6 by print-media DOM facts + `/Type /Page`, never poppler — CI's browser job has none and fails on a skip; the dense ink
`var(--panel)`-5 restored on slide 2 beside `-var(--ink)-4`; page k's Expect as `deck_oracle._page_expect` builds it; census on a
second GET; `create_app(pop.session(case))`); G5-CRITIC gap 9: `test_onepager_page_space_browser.py` paints EVERY page of the K >= 2
decks of `_population` (44 timeline + 64 compare) through the pager — if the file's run time passes 2x H's, every 4th deck, the
rest RECORDED for Pe. Pj REMOVES `#opDeckNote` / `#opcDeckNote` when it builds the pager (R-33). Mutant cap 7.
## R-46 (D2e, the rest) — Q-D2e1 GRANTED (`HELP` in `test_lodestar_schedule_card.py`, one test); Q-D2e2 default (five painters: screen,
print, PPTX via LibreOffice, PDF via poppler, the record restore; POLARIS² excluded, R-22) — BUT the CI-run tests read print by DOM +
`/Type /Page` (ATK-D2e-03); LibreOffice / poppler legs run where present and are named local-only, never behind a skip in a CI-collected
browser module (ATK-D2e-12); Q-D2e3 words: ATK-D2e-05's "a task that has a value carries it after its label" (the operator may reword);
Q-D2e4 default (explainers unchanged); the DS glyph: OWNS-CHANGE GRANTED on `tests/reports/page_space_painters.py` — the slack key's
cell claims ONE `DS` (R-23's twin; Pe needs it too), red first; ATK-D2e 02, 03, 04, 06, 07, 08, 09, 10, 11 ACCEPTED. Mutant cap 8.
## R-47 — G5-CRITIC gap 10 (stage-E lines: R-35 per slide, pager K == headline K, the help's "whole days", `source`'s clock) and gap 11
(regression set: `test_onepager_deck_page.py`, Pj's new browser file, the 14 census files, `studio_api`; for Ps the tripwire and the
released-reader run) ACCEPTED.
## R-48 — ORDER: G4 push -> Ps (builder, v1 + <=2 fixes, v2 + <=2 fixes; Fable) -> carry Ps in (lead) -> G5 {Pj, D2e} at the Ps head
(Fable, full chain) -> G6 {Pe} -> stage E (Fable: every NUMBERS / LAW 1 line G1-G6), ruling 16, ZF-09's final word, the slack numbers
on the real pair -> stage F.
## R-49 (Pj, second pass; the lead on Fable, 2026-12-07 23:20Z) — ATK2-Pj's amendments ACCEPTED as `G5/Pj-ADDENDUM.md` section F
(F1 file name without a slash; F2 landscape asserted by `/MediaBox`; F3 pager K == headline K for the Timeline only; F4 sheets built
off-screen and laid out; F6 the sentinel judged on the print-media DOM, poppler in a probe only; F7 the one-shot key as read at document
start, removed at script start; F8 four LAW 1 tests: `data-no-i18n` strips under Spanish, an UNCLASSIFIED session, a K = 1 Compare, the
line's ink on white in four themes; F9-F11; mutant cap 10). AUTHORITY for G5: rulings, then the addendum (its last section first), then
the brief.
## R-50 (D2e, second pass) — ATK2-D2e's amendments ACCEPTED as `G5/D2e-ADDENDUM.md` section E: `source` sits IMMEDIATELY BEFORE
`pages` (LAST reds an ungranted pin) and stays in the boot block; `lodestar/server.py::_preview` GRANTED so a print mid-preview says
the previewed slide's line; both print pins must FIRE the print and see the line under print media; R-43 wins over R-37 (H's 18 digest
literals stay); T8 / T10 get teeth; the `source` fixtures leave items off the window and split the data date from the clock; mutant
cap 12. RECORD for stage E: "121 rows" on a schedule pair's line, "1 items", the clock at the last state answer.
## R-51 — `_COMMON-R4.txt` (R3 + THE A178 G5 BLOCK) is G5's common brief: H5 = the local Ps commit; the lessons of Ps; the lead and
every agent on Fable 5.2 from 22:18Z (the operator switched the session; `get_session`: `model: claude-fable-5-2`).
## R-52 (G5-CRITIC2's nine gaps, 23:26Z; the first critic's eleven: all closed) —
1 (LAW 1, Pj): `data-no-i18n` on the strips AND the source line AND the pager's count; F8(a) answers `/api/translate` with a stub that
answers every text, and asserts no request holds the line or the marking; mutant "strips only". The sheet's SLIDE is shielded exactly as
the page's own `#opHost` is on screen (print what it carries; the sheet shows what the screen shows). 2 (D2e): MUST HOLD adds
`tests/reports/test_onepager_painters.py`, `test_onepager_progress_oracle.py`, `tests/lodestar/test_lodestar_page_space_browser.py`,
`test_lodestar_server.py`; "REBUILD NEEDED" names `server.py`; the 3.10 scratch-pyz probe calls `/api/preview`. 3 (D2e; Pe later):
playwright stays behind the browser FIXTURE in every file the `test` / `floor` jobs run, and the launch call's text never enters
`test_onepager_painters_render.py`, comments included (the browser census is a regex over file text; any tool skip there would fail the
browser job). 4 (Pj): C9 is ONE new test, shipped face, default theme. 5 (lead): `planR/STAGE-E-G5.md` = the critic's list (13 NUMBERS +
17 LAW 1); each G5 RETURN gives `file::test` per id or "RECORD". 6 (Pj): the pager uses the studio's glyphs (‹ ›); the RETURN records
what the sheet line counts (the document's "110 items" on slides of 58 and 52). 7 (stage F list): `lodestar/README.md` :54, :105-106,
`docs/USER-GUIDE.md` :354. 8 (join): the lead runs `test_onepager_painters_render.py` WHOLE here (LibreOffice and poppler present; CI
holds neither leg). 9 (RECORD, outside G5, POLARIS frozen): `web/i18n.py` :1008 the Spanish marking lacks "No" (line 88 has it right).
ALSO: the attack's amendment strings, verbatim, in `notes/ATK2-Pj-AMENDMENTS.md` (18) and `notes/ATK2-D2e-AMENDMENTS.md` (11) are
ACCEPTED wherever they do not contradict R-49 / R-50; `notes/G5-CRITIC2-AMENDMENTS.md` (9) as ruled here.
## R-53 (Ps's tests: WHERE THE BOUNDARY SITS; 2026-12-08 00:10Z) — PsX2's block is MERGED into `tests/web/test_onepager_source.py` (61
tests) and the chain of fixes ENDS here. Held: the IDENTITY of the shared function at each of the six sites, each site's own return,
a deck under a window, no window, ONE item, a thousand items and whole file names, one direct call per site. NOT held, by ruling:
PsX2-v-r2's four survivors (N1, N6b: a second `return` past 1000 items; N2, N3b: a store through an attribute round the typed call) —
each is a departure written to be a no-op on every tested input; the only hold that ends that class pins the WHOLE body of six
functions, at the price of a re-pin at every edit of them (Pj and Pq edit both page bodies). The cost passes the value: RECORDED for
stage E, not built. PRODUCT: clean in all seven independent verifies of Ps.
## R-54 (2026-12-08 ~10:00Z; the lead on Opus 5.5) — THE FABLE WEEKLY LIMIT WAS SPENT at about 07:20Z (Pj-v2 and D2e-v2 failed at
their first call: "You've hit your Fable limit · resets Dec 10, 5am (UTC)"). The operator switched the session to Opus 5.5 and wrote
"Continue using Opus 5.5 Ultracode". So: the lead and every agent run on Opus 5.5 until the reset; the rule "every NUMBERS / LAW 1
line waits for a Fable check" STANDS — stage E runs on Fable after 2026-12-10 05:00Z. G5's state: D2e's first verify ended PASS
(D2e-v1-r2, after two fix rounds); Pj's ended FIX-NEEDED with its two fix rounds spent (Pj-v1-r2: 0 PRODUCT, 4 TEETH, 1 TEXT — saved
verbatim in `notes/Pj-v1-r2-DEFECTS.md`). RULED: one more fixer for Pj (Pj-fix-v1-r3) and one more verify (Pj-v1-r3), then the second
independent verify of BOTH stages with up to two fix rounds each — `planR/briefs/g5-finish-opus.js` (the G5 script's own functions;
model `opus`).
## R-55 (2026-12-08 ~14:35Z; the lead on Opus 5.5) — G5 JOIN. Pj (Pj-v2-r2 PASS, 14:28Z) and D2e (D2e-v2-r2 PASS, 11:33Z) are
JOINED into the main tree: 18 paths copied from wt/Pj and wt/D2e (each path == H5's blob in the main tree first; cmp OK after; the
two stages touch DISJOINT paths). The lead read every changed line: 349 of product (Pj: app.css, onepager.js, onepager_compare.js,
onepager_links.js; D2e: lodestar/server.py, web/lodestar_studio.py, lodestar_studio.css/.js) and the tests (Pj 2,471 new + 219
changed; D2e 1,825 new + 1,033 changed). No defect found. RULED on Pj-fix-v2-r2's open choice: AT K = 1 FULL SCREEN STAYS H5'S
PICTURE — the brief's "At K = 1 nothing changes on screen" wins; the `:has(+ .op-pager)` scope stands. H5's own sideways hang of a
one-slide list on screens wider than about 1436 px (193 px native / 184 px fallback at 1920) is an OLDER defect: BACKLOG, after
2.5, not stage F. STANDING RECORDS from Pj-v2-r2 (not defects of this build), for stage F's notes: a page with no slide prints H5's
whole page; a sheet printed from a dark view prints dark (UNVERIFIED by the lead whether H5's page print did the same); a Compare
sheet names each file twice (the line and the slide's subtitle); a submit another script cancels would leave the one-shot key (one
integer; the next arrival lands on that slide). PROCESS (LESSONS 2026-12-08 (b)): fix-v1-r1 RECORDED the K = 1 full-screen change
and Pj-v2 raised it as a "FINDING for the lead" at 11:52Z — inside the running workflow, where nothing stops for a lead finding —
and only Pj-v2-r1 (13:12Z) called it a PRODUCT defect. A finding addressed to the lead is a STOP for the lead's ruling, not a note.
## R-56 (2026-12-08 ~16:35Z; the lead on Opus 5.5) — THE A/B REPLAY (ADR-0564 decision 1's gate) and a LAW 1 PRINT FINDING.
A/B: Opus 5.5, effort high, ran Pj-v1's own verifier brief BLIND (a sandbox `abr/` holding only what Pj-v1 could read; LEAD-RULINGS
cut before R-54) against wt/PjAB = H5 + the Pj builder's tree as Pj-v1 judged it (equal to H5 + `scratch/Pj-v1/src.diff`, checked
file by file). Verdict FIX-NEEDED: "product clean; 3 TEETH, 2 TEXT" (`notes/PjAB-RETURN.md`). Fable's Pj-v1 found 2 PRODUCT defects:
D1 (an A4 sheet spills at the 120-character name cap in wide glyphs) — Opus did NOT find it; D2 (full screen wider than ~1436 px: the
arrows do not page) — Opus MEASURED the symptom (32 px / 193 px overflow, "the arrow keys pan") but passed it to the lead as a
ruling, not as a defect. 0 of 2 found as defects: THE SUB-RULE FALLS (ADR-0564 decision 1): the FIRST VERIFIER runs on the strongest
available model (Fable when its weekly limit allows; until 2026-12-10 05:00Z that is Opus, R-54). n = 1: one stage, one run.
What Opus found that Fable's v1 did not: a LAW 1 gap (below) and three TEETH (Alt / Meta unguarded, the KEEP set widened, the
overflow threshold at +200) — stage E's backlog checks each against the FINAL tests (UNVERIFIED whether any still survives there).
LAW 1 PRINT FINDING (pre-existing at H5, POLARIS-wide; outside this build's OWNS): a POLARIS page that prints to more than one sheet
carries the CUI marking on the FIRST and LAST sheet only. The lead reproduced it (`session12/audit/lead-law1/*.py.txt`): /onepager
with a window that holds nothing prints 6 sheets — sheet 1 opens with the marking, sheet 6 ends with it, sheets 2-5 carry 12-14 task
names each and no marking; /help prints 21 sheets, marked [1, 0 x 19, 1]. Pages that draw a slide print Pj's sheets, each marked
twice (2 of 2). Not in the A0923 register (grep). RULED: not fixed in #738 (POLARIS frozen; the page bodies are shared); taken to
the operator as a POLARIS fix in its own PR (every printed sheet marked), LAW 1 priority.
## R-57 (2026-12-08 ~17:15Z; the lead on Opus 5.5) — CI's BROWSER JOB on dd0fc94c: 3 of Pj's print tests red (green locally).
PjCI-fix (`notes/PjCI-fix-RETURN.md`) reproduced the third with CI's own font set (a fontconfig of the runner's packages: Calibri
resolves to Liberation Sans there, to Carlito here) and the mechanism of the first two (the render scale).
1. ACCEPTED (test only): `sheet["held"] == held` (lines 1525, 1686) becomes `_held_alike` — text by text, held on both, on
   neither, or apart only where the text is within 0.5 % of its cell on BOTH sides (a text measures 929.94 on screen and 928.53 on
   the 960-px sheet for a 930-unit cell). The property kept is fix-v1-r3 D3's: a sheet is laid out and its painter holds texts as
   the screen's does, up to rounding; mutant M1 ("the sheet holds every text") is still red 10/10 by name. UNVERIFIED on CI itself
   until the next run.
2. RULED IN (product, Pj's OWNS): the One-Pager painters (`onepager.js`, `onepager_compare.js` paint()) fit each text to its cell
   at paint time and on fonts.ready but NEVER after the page translator rewrites a text, so a translated label can run past the
   slide and is cut at the svg's edge — ON SCREEN AND ON PAPER, at every K (pre-existing at H5: measured with CI's fonts, 3 labels
   past the viewBox on the screen's slide). The cure: a MutationObserver on the slide's svg (childList, subtree, characterData —
   NOT attributes, so fitting never re-triggers itself) that re-runs the fit while the svg is connected. This is a deliberate
   change to R-55's "at K = 1 nothing changes on screen", for TRANSLATED text only; an untranslated page must be byte-for-byte
   what it was: the re-verify proves the K = 1 screen DOM (outerHTML) unchanged for untranslated sessions on both pages.
## R-58 (2026-12-08 ~17:35Z; the lead on Opus 5.5) — G6 / Pe's brief: the planner's draft (`planR/briefs/G6/Pe.md`, 157 lines) and
the attacker's 17 amendments (`notes/ATK-Pe-AMENDMENTS.md`). ALL 17 AMENDMENTS ACCEPTED, as ruled here:
1. R-56's pin (Q-Pe1; AMEND 4, 5): OPTION B. Option A has no instrument (the strip's fill is not in Chromium's page-print PDF
   without poppler, and `position:fixed` does not flip it), and a `strict=True` xfail in #738 on code a separate POLARIS PR may
   change goes red on whichever branch first holds both. Pe's sheet census covers the SLIDE sheets; the module docstring and the
   RETURN name the gap and R-56. No xfail.
2. The studio's blank no-slide sheet (Q-Pe2): pinned as "no data word on it" ONLY — never "no strip" (a LAW 1 fix that adds strips
   must not go red). A sheet with no data carries no CUI content.
3. The whole gate (Q-Pe3): ADR-0564 decision 7 — the LEAD runs the whole suite at the G6 join (background chunks) and CI runs it.
   Pe runs its own three files, the must-hold set, the 3.10 file and `build_lodestar.py --check`, one process at a time.
4. The real-file look (Q-Pe4): APPROVED on the committed goldens `tests/fixtures/golden/fuse_ltf/Large_Test_File{,2}.mspdi.xml.gz`
   (non-CUI reference inputs, CLAUDE.md Law 1) — probe only, screenshots under scratch, counts and colours only in notes, never a
   task name. F-2's case is the synthetic `timeline-006-many-lanes`.
5. AMEND 10's new C4 (LODESTAR's painter on every page of the population's K >= 2 decks, risk cases included): ACCEPTED, inside a
   budget of about 10 minutes for that test on this machine; over it, Pe STOPs with the measured time.
6. Pe's head: the commit that carries R-57's fix in (not d5935f66). Pe's browser module passes under BOTH font sets: this machine's
   and CI's (`scratch/PjCI-fix/fc/fonts-ci3.conf`; the file name is whatever PjCI-fix left — Pe reads its RETURN).
7. F-2 (AMEND 1, attack Q6): FIXED since G3 — A3 / C2 are REGRESSION guards; the separate by-eye look of F-2 is DROPPED. The
   real-file look (4) stays.
MODELS (ADR-0564): builder Opus high; first verifier the strongest available (Opus until Fable resets 2026-12-10 05:00Z); second
verifier Fable high (a LAW 1 stage) — Opus in its place while Fable is spent; ONE loop each; `lead_ruling_needed` stops the chain.
## R-59 (2026-12-08 ~19:10Z; the lead on Opus 5.5) — CI's browser job on 10bf48f9: 2 failed / 1298 passed. R-57's product fix HOLDS on
CI (the translator print test, red at dd0fc94c, is green). The 2 reds are the name-cap ids [compare-full-width-k1 / k3]: `_held_alike`
finds text 1 (the title, a 930-unit cell) held on one side and not the other with the sheet's own length 869.1 — 6.5 % inside its cell,
far beyond the 0.5 % hair. On CI (Chrome 159 + the runner's fonts; not reproducible here: Chrome 159 cannot be downloaded) the screen
and the off-screen sheet pick DIFFERENT fallback faces for the full-width glyphs, so one draws the title wider than its cell and the
other narrower. Nothing is cut: `_on_paper` (every text of the sheet's slide ends inside it) passed on CI. RULED (test only): the
sheet's painter is judged against ITS OWN rendering, not the screen's — on every sheet, a text is held exactly when its own length
exceeds its cell (beyond the hair), a held text is held to its cell, and every text has a length > 0 (a sheet not laid out measures
0). That keeps fix-v1-r3 D3's property (the sheet is laid out and its painter measured) and catches both mutants (M1 "the sheet holds
every text": a held text inside its cell; M2 "the sheet holds nothing": an unheld text past its cell or length 0). The screen-vs-sheet
comparison is dropped; UNVERIFIED whether a real printer's machine picks different faces for screen and print.
## R-60 (2026-12-08 ~20:20Z; the lead on Opus 5.5) — CI's browser job on ccd66645: 2 failed / 1298 passed, the same two name-cap ids
[compare-full-width-k1 / k3], now "held inside its cell": the SHEET's title is held to 930 while its own length, read later, is 879.3
(CI log scratch browserjob3.log). On CI's Chrome 159 the full-width glyphs' fallback face changes between the painter's fit (at
`beforeprint`) and the test's read — system fallback faces are not FontFace objects, so `document.fonts.ready` does not wait for
them. Nothing is cut (`_on_paper` green); on paper such a title can be STRETCHED (textLength), cosmetic. RULED: (1) TEST: the two
held sub-checks of `_held_to_its_cell` apply to texts whose glyphs the slide's face covers; a text with full-width / fallback glyphs
keeps "length > 0" and `_on_paper`'s "inside the slide" — say why in the docstring; M1 must stay red on the latin params. (2) The
cosmetic stretch is RECORDED for stage F (UNVERIFIED on the operator's machine: Edge on Windows). Sonnet fixer + Sonnet re-verify.
