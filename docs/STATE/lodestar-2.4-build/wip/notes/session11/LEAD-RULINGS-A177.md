# LEAD RULINGS — session A177 (lead on Opus, NOT Fable), 2026-12-06 ~09:00Z, on the G2 briefs' attacks. WIN over the G2 briefs.
Every NUMBERS / LAW 1 line still waits for a Fable check (stage E). LEAD-RULINGS-A176 stands except where this says otherwise.

## R-1 (GA-Pa-14, Pa-attack's CARRY-IN HAZARD) — a G2-JOIN step at the carry-in.
P0's `deck_cases()` (tests/reports/deck_population.py) wraps `page_space_population.schedule_cases()` as `DeckCase(…, "d2b", case=c)`
and then reads `.files` / `.rows` / `.risks` — D2b's NEW `ScheduleCase` has none (AttributeError, Pa-attack's breakdown.py).
Neither builder widens its scope for it. At the G2 carry-in, AFTER Pa and D2b are both in the carry-in worktree, ONE join agent wires
the "d2b" family in `deck_population.py` to D2b's real `ScheduleCase` (built and judged the way P0's own `schedule_family()` builds a
schedule deck), RED FIRST (the AttributeError by name in `test_every_schedule_of_the_deck_population_draws_a_correct_deck` on the
joined tree), green after; the population total printed per family. The lead reads every changed line. Pa's builder only re-runs
Pa-attack's probe and puts the printed lines in its RETURN (as its brief says).

## R-2 (D2c LEAD 1) — the SPAN gets its own name: `Done part: <item name>`.
HEAD's CHECK on a complete item is already named `Done: <item name>` (it KEEPS that name: no pin moves for it). The new SPAN is
`Done part: <item name>` (one string per module, pptx and pdf); the thin line stays `Done mark: <item name>`. Wherever a G2 brief
names, counts or matches the NEW SPAN by `Done: `, read `Done part: `. `_COMMON-R2.txt`'s names line is amended to match.

## R-3 (D2c LEAD 2) — DEFAULT kept: nothing for the switch-OFF slide (tests only; the product ships the switch on). The two by-eye
items (the PPTX span over the bar's white line; the 1-pt mark under an inside label) go to D2e / Pe's renders, UNVERIFIED till then.

## R-4 (D2b-attack finding b) — D2c does NOT judge a slack run's TEXT through `tests/reports/page_space_oracle.scene` in its worktree
(the model's label box carries the run only after D2b lands); read the run from the exports and from `Placed.slack`.

## R-5 (GA-Pa-06, L-9) — Pa's default ORDER of the size rule and the cut rule stands; Pa measures and reports the cost count its
brief names; the lead rules on it at the carry-in.

## Pending for G3's attack (NOT ruled yet): Q-Px1 (keep "past what one slide holds" for released crowded decks — Px draft's default
keeps it); D2p draft's CLAIM that POLARIS²'s One-Pager loads only Excel lists, which never carry a percent (so no POLARIS² page ever
shades) — to be EXECUTED at the G3 attack before the POLARIS² painter part is built or dropped.

# G2 STOP RULINGS — A177, 2026-12-06 ~11:45Z (Pa STOPPED; D2b and D2c second verify FIX-NEEDED after one fix round)
These WIN over every G2 brief. Each ruling rests on PREMISES that an attacker tries to REFUTE first (ATK-O for R-6/R-7/R-8,
ATK-P for R-9/R-10). A ruling whose premise is REFUTED is NOT applied: that chain STOPS and reports to the lead with the printed line.

## R-6 (Pa STOP 3: schedule `dates_not_once`) — THE ORACLE IS OUT OF DATE; THE PRODUCT STANDS.
D2a's spec (G1, verified twice, carried in): the selected extras run FOLLOWS THE WHOLE LABEL — `reports/onepager.py::extras_text`
("after its whole label (LODESTAR 2.5)"), `label = slide_label(name, start, finish)` then `label += extras_text(...)` (~:3682), D2a's
`test_the_extras_follow_the_whole_label_in_selection_order_and_skip_empty_values`. `page_space_oracle._date_faults`'s no-runs branch
predates extras and demands the label END with `(start – finish)`. AMEND (D2b's tree): with no date runs, the label is the item's
old label (`… (start – finish)`, or `(date)` for a one-day bar) followed EXACTLY by that item's expected extras run
(`" · <label> <value>"` per selected field holding a value, selection order) and nothing else. The expected run comes from the
case's expectation (add per-item extras to the page `Expect` if it has none; `deck_oracle` d.1 passes each page's — granted below).
With two runs, an extras value is "a date of its own" only if it literally holds the date text: say so in the docstring.
PREMISES (ATK-O): every `dates_not_once` the deck tests print is exactly old label + extras run, on the OLD slide too; no other cause hides among them.
RED FIRST: a case with extras and NO date runs faults at the unamended oracle; green after. TWINS (red by name, amended oracle):
extras BEFORE the dates; the dates twice; ANOTHER item's extras run; an UNSELECTED field's value after the dates. LAW 1 (stage E).

## R-7 (Pa STOP 1: compare-264 `slide_pair`) — THE ORACLE'S IDENTITY IS WRONG.
A matched row is not identified by `(fold(lane), name)`. AMEND `deck_oracle._d19_slide_pair` (D2b's tree): identify a matched row by
its whole identity in the expectation (lane, name AND its dates, or the expectation's own row index if it carries one): each row's
ghost and current shape on ONE page; two rows sharing lane and name may sit on different pages. AUDIT THE CLASS (QC-3): every rule
of deck_oracle.py and page_space_oracle.py keyed by `(lane, name)` or by name alone (at least d.1 `spelled`, d.3/d.4 Counters, d.9,
d.10, d.14 `wanted`, d.15): a two-rows-one-key twin for each; fix each that false-faults or misses (red first); state each sound one
with its printed twin. TWINS (hand-built decks, no product): two rows sharing (lane, name) on pages 1 and 2, each pair together ->
clean; one row's ghost on page 1 and its current on page 2 -> `slide_pair` named.
PREMISES (ATK-O): compare-264's two 'Structures' rows are DISTINCT rows (own dates, own source rows), each pair drawn together; and the
population's count of cases with two items sharing (lane, name), Timeline and Compare.

## R-8 (Pa STOP 2: deck23 four K=1 `page_fault`) — d.12 STANDS; d.1 YIELDS ON THE OLD SLIDE'S OWN FAULTS.
A list that fits one slide IS the old slide, byte for byte (d.12 / F2 — the 2.4 compatibility promise), so its old faults cannot be
fixed by the deck. AMEND `deck_oracle._d01_page_fault` (D2b's tree): on a K=1 deck that d.12 holds to the old slide, the page oracle
also judges the OLD slide; a page fault the old slide carries identically (kind, owner, detail) is an ADVISORY `old_slide_fault`
(returned by `advisories()`, never by `judge`); every other page fault stays `page_fault`. PIN the ledger EXACTLY in NEW
`tests/reports/test_deck_oracle_rules.py`: the cases by name with kinds and counts — any change red. TWINS: a K=1 deck with one fault
the old slide lacks -> `page_fault`; the same fault on a K>=2 deck's page -> `page_fault`.
PREMISES (ATK-O): each of the four (timeline-A26-limits-widest, compare-A17-limits-widest: legend chip off the slide;
timeline-A28-years-44, compare-A19-years-38: year text on text) is a REAL defect by independent geometry (not an oracle false
positive — if it is false, R-8 is void and the oracle is fixed instead), carried identically by HEAD's old slide; and the full census
of K=1-old-slide page faults over all 729+ deck cases is exactly these four.
RECORD for the operator: OLD-SLIDE defects on extreme lists (2.4.0's own drawing UNVERIFIED): OS-1 a legend chip off the slide at
the widest limits; OS-2 year labels on top of each other on a 38-44-year span. Not in 2.5.0's plan: a later stage, own proof.

## R-9 (Pa time) — THE BOUND FELL AT ITS SOURCE.
P-PLAN LP11 (:115, :397, :426): "the deck's time budget 3 s on L2 Handoff with 4 extras — DEFAULT yes; over it, a 1-pt ladder". The
brief moved the 3 s onto its own 300-task / 8-lane / 6-extra list. REBIND `test_the_deck_time_on_a_big_schedule` to LP11 as written:
the committed `tests/fixtures/golden/fuse_ltf/Large_Test_File2.mspdi.xml.gz`, lane Event, include Handoff, 4 extras (Pa's probe:
WBS, Outline Number, Total Slack, % Complete), deck <= 3 s (testimony 0.66 s). The 300-8-6 list stays a STRESS test: time printed,
bound 10 s (~2x the slowest standalone 4.88 s). Each keeps a 0.001-s twin (the clock is read).
PREMISES (ATK-P): no plan (PLAN-R, JUDGE-P, REVISION-P, P-PLAN) binds 3 s to a synthetic list; LP11's input re-measured (min of 5, load printed).

## R-10 (OWNS-CHANGE `tests/lodestar/test_lodestar_schedule_words.py`) — GRANTED to Pa, its `TABLE` entries ONLY.
A closure moved verbatim (`build_layout.draw` -> `_timeline.draw`; `build_compare_layout(.draw)` -> `_compare(.draw)`) carries its
old entry under its new qualname, PROVEN verbatim by an AST compare of the bodies, printed. A NEW function (`slides_note`, any other)
is typed by the census's own classes; if it is handed a schedule document and says a sheet word, it answers through
`reports.onepager.words` (a product fix, red first by its own name). No entry is typed just to pass.
PREMISES (ATK-P): the census's four reds are exactly these qualnames; which bodies are verbatim; what sheet words `slides_note` carries
and whether a schedule document reaches it.

## R-11 — Pa's 22 mutants (2 over the cap) ACCEPTED; m14 EQUIVALENT accepted with m14b red; 1a stays UNVERIFIED (no non-monotone
list in 162 decks) — stated in the RETURN and the ADR.

## OWNS for round 2
- D2b's tree (`$B/wt/D2b`): its brief's OWNS + `tests/reports/deck_oracle.py` + NEW `tests/reports/test_deck_oracle_rules.py`.
- Pa's tree (`$B/wt/Pa`): its brief's OWNS + R-10's TABLE entries. Pa does NOT touch either oracle.
- R-1 STANDS (the G2-JOIN at carry-in). In Pa's own tree the three deck tests red BY NAME (compare-264 slide_pair; deck23 four
  page_fault; schedule dates_not_once) are EXPECTED until the carry-in joins D2b's oracle; any OTHER red is a defect.

# G2 ROUND-2 RULINGS — A177, 2026-12-06 ~15:05Z (WF-B: D2c PASS, Pa FIX-NEEDED on one test literal; WF-A: D2b FIX-NEEDED, two oracle defects)
## R-12 (Pa: words census) — GRANTED, and R-10's "verbatim" premise is recorded as FALLEN.
ATK-P REFUTED "the closures moved verbatim" (AST: `_timeline.draw` / `_compare.draw` first differ at statement [10], `_compare` at [0]).
ACCEPTED: Pa-fix-v1 typed them as NEW functions by the census's own classes (`_timeline.draw` HELPER, `_compare.draw` HELPER, `_compare`
"plain: an internal error's message", `slides_note` "never: …") and routed `slides_note`'s words through `words()` (a pair of schedules
is told "every compared task"; red first) — the product line is read by the lead at carry-in; NUMBERS / LAW 1 for stage E.
GRANT (to the JOIN): `tests/lodestar/test_lodestar_schedule_words.py` — the control's literal (:1270) `reports.onepager.build_layout.draw`
-> `reports.onepager._timeline.draw` (red: `1 failed, 110 passed`; green `111 passed`), and the stale names in prose brought to the code:
the docstring examples (:417, :1160) and LIST_WORDS's value (:2486, `build_compare_layout.scene`) — each only if the code shows the name moved.
## R-13 (D2b-r2v-r2) — both oracle defects go to the JOIN (tests only).
OD-1: `page_space_oracle._expect_faults` matches a row to the FIRST left_off entry CONTAINING its name ("464" in "R1464"): a new false
`item_missing`. Fix by the product's OWN entry format (quote the producer line) as an exact match, or a maximum matching; red first
(the verifier's `scratch/D2b-r2v-r2/probes/sub.py` case, both orders), census of the population's substring collisions (product reach).
OD-2: `_unmatched` greedy (MA) survives the rules file: add `probes/ma.py`'s twin, red under MA by name.
## R-14 (records for the operator, the ADR and the hand-off)
OS-1: the swimlane chip is ON the slide; its NAME (a 500-character lane, legend at the 2.0-pt floor) runs ~105 pt past the slide's right edge.
OS-2: by the layout's OWN text model the year labels are 20 pt wide at an 18.6–18.9 pt pitch (1.1–1.4 pt overlaps, 41 / 35 pairs);
with real Helvetica ink they may clear — the VISIBLE defect is UNVERIFIED without a render. Both are 2.4's old slide; not in 2.5.0's plan.
## R-15 (the JOIN's OWNS) — TESTS ONLY in `$B/wt/G2`: deck_population.py (R-1), test_onepager_deck.py (R-1, only if needed),
page_space_oracle.py (`_expect_faults` only), deck_oracle.py (only if OD-2 needs it), test_deck_oracle_rules.py (twins; the d2b
family's fits count in the census pin), test_lodestar_schedule_words.py (R-12's lines only). A src change needed -> STOP and report.

# JOIN RULING — A177, 2026-12-06 ~17:20Z (JOIN PARTLY: one STOP; JOIN-v FIX-NEEDED: the same item + an OD-1 twin)
## R-16 (JOIN STOP: d2b `c3-ssi-compare-window` slide_pair 20) — THE ORACLE IS WINDOW-BLIND; THE PRODUCT STANDS. R-15 AMENDED.
PREMISES, attacked and SURVIVED: (JOIN probes/c3.py + c3b.py, JOIN-v probes/c3.py, independently) all 20 are moved matched rows with
ONE side wholly outside the case's date window (8 current-out, 12 prior-out; 0 touch the window); the product hides such a side on
purpose — `onepager_compare.py` `shape()`: "``None`` when that side lies wholly outside it" (`overlaps`, inclusive days; a milestone
side at its finish, `when_drawn`), bars AND milestones (the lead read both branches) — and keeps the row (ruling 2026-09-23).
GRANT (R-15 AMENDED for the JOIN's fixers): `tests/reports/deck_oracle.py::_d19_slide_pair` and the case's window threaded into the deck
expectation (`deck_population.py`, already owned). d.19 demands a row's two shapes on ONE page only for the sides the CASE'S WINDOW
admits: a side is expected iff its drawn dates (a milestone at its FINISH) touch the case's window, inclusive days — decided from the
case's own INPUT window and the row's own dates, NEVER from the layout's t0/t1 (JOIN's scratch proposal reads the page's t0/t1: NOT
taken — a month-padded scale would demand a side the window hides) and NEVER from whether a shape was drawn. A side expected and absent
from every page stays a fault (d.3/d.4's, or d.19's — say which). RED FIRST: c3's 20 by name -> clean. TWINS (hand-built, red by name
under a window-blind mutant or the t0/t1 mutant as fits): both sides touching the window, split across pages -> slide_pair; a side
finishing EXACTLY on the window's first day (touching) split from its pair -> slide_pair; a side finishing the day BEFORE the window ->
clean; a milestone side judged at its finish. Plus JOIN-v defect 2 (OD-1's M2 survivor): add `scratch/JOIN-v/probes/m2twin.py`'s twin.

# PRE-CARRY-IN RULINGS — A177, 2026-12-06 ~21:20Z (wf_452db144-1d4: F1 fixed but one stale premise; F2 investigated)
## R-17 (R-5 ruled at the carry-in: the deck's ONE column) — KEPT. NUMBERS (stage E); the operator may overrule.
`deck_gutter`: the narrowest column that sets every swimlane name WHOLE at NAME_FLOOR (6.0 pt), else NAME_MIN — one column, so one
timescale x on every page (the arrows pager shows a page at a time; a date must not jump between pages). Measured cost (F2-inv, its own
probe): with a column per page 2 decks need fewer slides (timeline-176 3 -> 2, timeline-A14 3 -> 2) and 18 are bigger at the same K, but
16 of those 20 break the one-timescale rule (`timescale_differs`); 4 of 164 multi-slide decks (timeline-158, timeline-176, compare-032,
compare-096) are clean with ONE shared narrower column, at swimlane names under 6.0 pt. Question for the operator (hand-off): "allow
swimlane names under 6 pt to save a slide or a size step on rare long decks?" — the default says no.
## R-18 (F2, JOIN-v-r1's "+0.5 pt on 11 decks") — REFUTED; the product's size choice stands.
F2-inv: all 11 (compare-024/095/096/158/174/203/222/258/269/312, timeline-212) are class (a): the independent model turned on HEAD's
window-only inside-label rule and (timeline-212) dropped status column F; on every refused page `fit_rows`'s first check fails (item rows x
the floor pitch > avail; no name adds a row: the "3-line name" cause is refuted); hand-built decks at the bigger size carry 1-20 d.1
page_faults, the control 0.
## R-19 (F1 closed by the lead) — F1-fix-v's proven diff applied to `test_deck_oracle_rules.py` :581 (the premise flipped: after F1
'Pour (phase 2)''s entry does not name 'Pour'), the test renamed `test_each_entry_names_only_its_own_row_never_a_shorter_namesake`
(its old name described the bug), and `_names_row`'s risk-entry sentence made true (F1-v-r1 defect 2: on a Compare slide the product's
text CAN tell a risk entry from a row's; the reader is not told the slide's kind — a blind spot that can only HIDE a missing row; no
swimlane of either population is named "risk: …"). The maximum matching keeps its own twin (F1-fix-v, `ma_twin`; K11 / ME red by name).
Re-run by the lead (PYTHONPATH = wt/G2/src:tests, import printed): rules "44 passed in 149.28s" (was "1 failed, 43 passed"); page_space
"203 passed"; ruff / format clean.

# CARRY-IN RULING — A177, 2026-12-07 ~00:30Z (the WHOLE suite, split in two untraced halves: only the 5 known environment reds;
# but the first whole run WITH coverage — CI's own command — failed the stress time test, mapped by collection order)
## R-20 (R-9's time tests measure the TRACER under coverage) — R-9's premise "the test's clock measures the product" FELL.
Measured by the lead on wt/G2 with CI's own `--cov=schedule_forensics` at load 0.5: LP11 "4 slides in 2.91 s" (bound 3 s; untraced
0.66-0.74 s) and the stress list "8 slides in 12.92 s" (bound 10 s; untraced 4.3-6.7 s) — red. CI's `test` job runs with coverage, so
both would be red or on the edge there. The repo's own convention for time (ADR-0257 / 0261, tests/perf) is never an absolute bound
on a traced, shared machine. AMEND (Pa's `tests/reports/test_onepager_deck_layout.py`, the two time tests ONLY): each times the deck
in a CHILD interpreter that is PROVEN untraced (the child prints `sys.gettrace() is None` and whether `coverage` is imported; the test
asserts both — strip pytest-cov's COV_CORE_* / COVERAGE_* variables from the child's environment and PROVE that this stops tracing,
under `--cov` and without), the same input and seam as now, COLD each run, min of 3 runs printed with the load; bounds unchanged:
LP11 3 s (the plan's budget), stress 10 s. Each keeps its 0.001-s twin, and a twin that proves the child's clock is the product's: a
deliberate sleep injected into the deck in the child (a scratch copy) -> red by name. Both tests green under `--cov` AND without.

# G3 RULINGS — A177, 2026-12-07 ~02:25Z (ATK-Px SOME-REFUTED, ATK-D2p SOME-REFUTED, G3-CRITIC 7 GAPS; all read whole by the lead)
## R-21 (Q-Px1, `_from_shapes`' "outside its window, or past what one slide holds") — DROP THE CLAUSE FOR A SCHEDULE'S DECK ONLY.
ATK-Px (3.10 -I, released pyz 92d64277 / bb33bd23): a released crowded Excel deck restored without its record yields 115 of 130 and
needs the clause; no released program reads a schedule (P5 "format 4", `lodestar_schedule` 0 in every released pyz) and 2.5 never
leaves a row off — so on a SCHEDULE'S deck the clause is always false; today it prints even for a fitting stripped deck (4/4). RULE:
`held` reads "outside its window" when the stripped deck is PROVABLY a schedule's (the builder first prints which surviving mark proves
it — item alt-text keys such as a Unique ID, the settings record — and its twin on an Excel deck); every other deck keeps the clause
(the 2.4 compatibility promise). If no mark survives the stripping reliably: KEEP everywhere and report. The pins this moves, red first
by name: `test_deck_fallback_schedule.py` (the schedule ones), `test_session_payload_uid.py` :704 / :846 / :875 (the sentence spans two
lines there) — OWNS granted for those lines. The operator may overrule (hand-off).
## R-22 (D2p's POLARIS² half) — DROPPED from G3. ATK-D2p EXECUTED P5 through the real routes (TestClient): no POLARIS² route loads a
schedule or a record with a percent (MSPDI / .mpp / .xer "bad zip"; a LODESTAR export "is a LODESTAR export"; no restore route), so
POLARIS²'s span / mark / run / legend code would be unreachable and testable only on hand-built layouts. D2p = LODESTAR's painter
(`lodestar_slide.js`, `lodestar_studio.css`) and its tests; `onepager.js`, `onepager_compare.js`, `app.css`,
`tests/web/test_onepager_page_space_browser.py` leave D2p's OWNS. RECORD (hand-off): when POLARIS² gains a schedule path its painters
need the span / mark / run; latent today: its legend fallback `laneVar(-1)` = `var(--lane-0)` paints black; POLARIS² names a "Restore a
slide" it lacks.
## R-23 (OWNS-CHANGE for D2p) — `tests/reports/page_space_painters.py` `SYMBOL_CLASSES` gains `lss-legend-ds` (the DS legend glyph is
legend furniture, not a label): red first (ATK-D2p's prototype: `label_on_glyph: 6` on the c2 cases), green after. Nothing else there.
## R-24 (D2p geometry) — the browser copies D2c number for number (ATK-D2p item 5, file:line): span `x0..progress_x`; the mark only when
`progress_x < x1`, `max(x0, progress_x - 1)..progress_x`, in the bar's inside ink; tone `LANE_TONE[color % 10]` = the CSS done token;
legend `progress` a 10 x 5 box at `(x, cy - 2.5)` in the first lane hue with its left 6 in that hue's tone and NO mark; legend `slack` a
bold "DS" centred in the cell `(x, cy - 3.5, 10, 7)` at the LEGEND size, muted (NOT the draft's 5-px mono start-anchored text). The
slack run is a `tspan` INSIDE the label's own `<text>` (ATK-D2p: inside `problems 0`, a separate `<text>` `problems 23`). F-2 also on a
DECK page (page 4 of deck14: 4 of 4 bands differ from their chips today).
## R-25 (Px amendments, all of ATK-Px's eleven and the critic's) — (1) 10 test files call the old renderers; (2) "K = 1 is HEAD's bytes"
EXCEPT the five AT_THE_FLOOR cases (drawn at 5.0, old 4.6): F3's population = K = 1 minus those five, plus P-PLAN F3's real-file pair on
the committed `Large_Test_File.mspdi.xml.gz` ('Plng Pkg' 46 tasks 6.02 pt K 1; 'Honeycutt' 75 tasks 5.0 pt K 1); (3) the painter takes
`carrying` apart from `settings`: every slide's items carry their alt text, the settings record only on slide 1 (`carrying = settings is
not None` at pptx :1499 / :1736 would strip slides 2..K) — the ONE painting line that moves; (4) a cross-slide link gives TWO notes ("is
on slide m" at each end): annex, workbook and tests expect both; (5) mutant 1 reds only `described_once` (the reader keeps the FIRST
settings); (6) a test that the PDF carries ONE record attachment (the reader takes the first); (7) mutant 6: both end-notes asserted and a
link drawn on a page >= 2; (8) the legend test counts two shapes per key; (9) the K-slides sentence is `deck_notes(deck)[0]`; (10) Q-Px1
per R-21; (11) RECORD: `schedule-120-tasks-3-lanes-6-extras` pages [40, 39, 1, 40] — page 3 holds ONE item (the whole-swimlane cut, L-9,
legal: same K as the fill) — NUMBERS for stage E / the operator. CRITIC: Px owns `tests/lodestar/test_lodestar_schedule_page.py` :1673
(the pptx subtitle `EXCEL_CROWDED_SUBTITLE`, an EXPORT pin; Pb keeps :1672); R-12's typing rule applies to every moved or new qualname
in `pptx.py` / `onepager_actions.py` (census modules); the builder runs `tests/guards` and `tests/installer` (the wheel goes stale by
construction: "REBUILD NEEDED" is expected, a ledger red is not) — the lead runs the WHOLE suite, with `--cov`, at carry-in. RECORD:
from G3 on, POLARIS²'s EXPORTS write K slides while its PAGE still lists left-off rows until Pq (G4).

# G3 OWNS RULING — A177, 2026-12-07 ~04:10Z (Px builder PARTLY: one OWNS-CHANGE request)
## R-26 (OWNS-CHANGE GRANTED to Px's fixers) — `tests/reports/test_onepager_painters_render.py`, the EIGHT tests the lead re-ran red on
wt/Px ("8 failed, 38 passed"; HEAD 46 passed): `test_the_pdf_as_poppler_reads_it_keeps_the_page[compare-dense|timeline-dense]`,
`test_the_deck_as_libreoffice_renders_it_keeps_the_page[compare-dense|timeline-dense]`,
`test_poppler_reads_the_rows_left_off_on_the_page_after_the_slide[timeline|compare]`,
`test_libreoffice_reads_the_rows_left_off_in_the_decks_notes[timeline|compare]`. They pin the ONE-slide-with-rows-left-off export that Px
replaces by design (ruling 28: text stops at 5.0 pt; nothing is left off for space on any export) — a file PLAN-R's Px row and the draft
missed. RE-PIN BY NAME with that reason, never loosen: the dense lists now render K pages (poppler / LibreOffice read K, printed) and
every item of the list is read ONCE across them; the left-off tests become "no 'Rows left off the slide' page and no left-off notes, and
every row the old slide left off is on a later page" (by name, read through poppler / LibreOffice as the tests read now). Red first: each
new assertion red on HEAD's code (a HEAD copy), green on the build. Nothing else in that file.
