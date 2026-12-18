# P-truth notes (A175) — attack of P-PLAN for NUMBERS / LAW 1 / BYTES
- copy made: $B/scratch/P-truth/t at 1807d003; import proven
- Read whole: P-PLAN.md, _COMMON-P.txt, P0/Pa/Px/Pb/Pe, notes/P-plan.md, P-mapnow.md; code read at H (onepager.py fit_rows..settle_capacity, build_layout, size_notes, _logic; onepager_compare draw/_summary_box; web/onepager.py view/_onepager_layout/slide_sentences/left_off_notice; onepager_actions exports/_left_off_notes/workbook/_record; pptx alt text; route_links; session_payload _list_record).
- Probes: $B/scratch/P-truth/probe/t1..t9.py (+ .out). Every run: `cd $B/scratch/P-truth/t && PYTHONPATH=$PWD/src:$PWD/tests python -u ../probe/tN.py [$B/scratch/P-plan/x]`. Import proven (IMPORT line in each .out).

# FINDINGS (PT-nn)

## PT-01 BLOCKING (BYTES + words; the plan contradicts itself on 7 fitting population cases)
F2/d.12 say a fitting list's deck page 1 == the old layout byte for byte; b.11/d.2 say `legend_chips_note` is never written on the
deck path and no page's notes carry "left off"; Px says a slide's speaker notes are "none otherwise". Seven FITTING cases (the chips
yielded to keep one slide) carry the note "with them N more rows would be left off it" in `notes`/`legend_note`, a .pptx notes page and a
2-page PDF. d.2 and d.12 cannot both be green on them; d.13 ("chips = the page's swimlanes", unconditional) is red on them too. On the
deck path the sentence is also FALSE (with the chips the deck would take a 2nd page; nothing is left off).
  cmd: t1.py → `CENSUS ('timeline','fits','chipnote') 4`, `CENSUS ('compare','fits','chipnote') 3`
  cmd: t4.py → `FITTING cases whose page notes/subtitle say 'left off': 7 ['timeline-014-…', 'timeline-150-many-lanes', 'timeline-284-…',
       'timeline-312-many-lanes+caps', 'compare-096-…', 'compare-104-…', 'compare-158-…']`; `timeline-014… pptx notes parts:
       ['ppt/notesSlides/notesSlide1.xml', …]`; `pdf /Count: [b'2']`
  REMEDY (lead rules): (a) the deck path rewords the note ("with them this list takes a second slide") — those 7 MOVE off F2 BY NAME
  (F2 = 604, not 611) and Px's K=1 rule becomes "old bytes except a chip note"; or (b) LP4 = chips never yield on the deck path (2.3
  ruling 3): the 7 become K=2 and F2's population is the 604; or (c) keep the old bytes and the false sentence (not recommended).
  d.2/d.13 must state the K=1 exception either way.

## PT-02 BLOCKING (NUMBERS/BYTES — restore): LP2/E15 put "(continued)" into `Lane.name`; today's per-slide .pptx code writes
`lane=lay.lanes[p.lane].name` into every item's `LODESTAR item:` alt text (pptx.py:1452; Compare :1703). A deck whose session part is
removed restores the continued part as a NEW swimlane "<name> (continued)" (one swimlane more, its own colour, a different record).
Px is barred from `_Slide`'s item code, so Px cannot fix it as briefed.
  cmd: t7.py → `marked lanes read back : ['Flight Manifests (continued)'] distinct 3` (bare twin: `['Crew Life', 'Dallas', 'Flight
  Manifests'] … 3`), notes `the deck's session part is absent — the slide is read from its alt text`
  REMEDY: the alt text carries the BARE name (strip `CONTINUED` in `_item_descr`'s lane — Px's brief must own that one line, or D2c
  does it), plus Px's `…_from_alt_text` test on a deck WITH a continued swimlane (red on the unfixed code: one swimlane more).

## PT-03 GAP (NUMBERS): the SUBTITLE's swimlane count. `_onepager_layout` gives `subtitle_for(doc, len(lay.lanes))` the DRAWN lanes of a
first build. L2 Event/Handoff: 6 swimlanes in the view, the slide draws 5 and says "5 swimlanes" in the headline AND the subtitle.
b.5 fixes the headline's L only; a deck that copies `_onepager_layout`'s two-call pattern prints "5 swimlanes" on every page of a deck
that draws 6. d.16 does not judge the subtitle.
  cmd: t2.py → `L2.xml Handoff: items=186 drawn=169 left_off=17 lanes=5`, `SUB: … 186 items · 5 swimlanes · 22 milestones · 164
  activities · 17 tasks left off …`; t3.py → `L2 Handoff lanes in view: 6 drawn lanes: 5`, `left_off lanes: ['7I7X1D', …]`
  REMEDY: subtitle_for gets the deck's distinct swimlanes (by `_lane_key`, CONTINUED stripped); add d.17 `subtitle_count` (NUMBERS —
  the lead's model checks this); L2 Handoff probe must print 6.

## PT-04 GAP (NUMBERS — oracle): d.16 "counts over the union of pages" counts a RISK as a milestone (a risk is a Placed milestone,
kind "risk"); the headline counts view items only. As written d.16 is red on every case with risks.
  cmd: t6.py → `fitting timeline risk cases 27; naive union-of-pages counts != headline counts in 27; example
  ('timeline-012-…', '10 swimlanes, 42 milestones and 48 activities …', 44, 48, 2)`
  REMEDY: d.16 counts `kind == "item"` only; swimlanes = distinct `_lane_key` of the bare names (risk-only swimlane included, as
  `len(lay.lanes)` does today); a twin with a risk.

## PT-05 GAP (NUMBERS + words): per-page NOTES. `draw` writes `size_notes` with PAGE counts and "to fit one slide" / "consider splitting
the list into two one-pagers"; the far-risk note is judged against the PAGE's items' span; merge/register notes repeat per page. The
studio shows `lay.notes` in "Read with an assumption"; the plan does not say which page's notes (union? deduped?) reach the studio, the
pptx notes or the PDF annex.
  cmd: t2.py → `NOTES: ['Extremely dense one-pager: 185 items in 92 rows — labels at 3.4 pt …; consider flagging fewer tasks, or spli…']`;
  t1.py → fitting notes saying "one slide"/"one-pager": TL 28, CMP 49.
  REMEDY: deck-level notes computed once over the whole list (counts = the deck's; words "on K slides"), per-page `notes` empty of
  density/far-risk sentences on K ≥ 2; a d-rule for it.

## PT-06 GAP (BYTES/words — Excel): the "Logic links" table ("On the slide" yes/no + the notes) is built from ONE layout's
`links`/`link_notes` (`_with_links(ts, links, lay.links, lay.link_notes)`, links_table). b.7 says "UNCHANGED tables … nothing new":
from page 1 only, a link drawn on page 2 reads "no — see the note below"; from all pages, a cross-page link's note appears twice (d.15
names it on BOTH ends' pages). Same for the studio's link notices (`_link_notices(…, lay.link_notes)`).
  READ (onepager_actions.py:1208-1233, onepager_links.py:465-480); not executable before Pa.
  REMEDY: deck_workbook / the studio use the deck's union of drawn links and its deduplicated link notes; Px test with a link on page 2.

## PT-07 GAP (BYTES — the tripwire is blind): `test_record_2_2` (F1, "red = STOP") calls `act.onepager_pptx/pdf/workbook` and
`compare_*` DIRECTLY; after Px the server's routes call the deck actions, which F1 never runs. Its own docstring ("made as the server's
routes make them") becomes false.
  cmd: `grep -c "deck_pptx\|deck_pdf\|deck_workbook\|/export/" tests/reports/test_record_2_2.py` → `0`; server.py calls the old actions
  `6` times today.
  REMEDY: Px's F3 test imports test_record_2_2's `_export_session` and asserts the deck actions' AND the routes' bytes ==
  `EXPORTS_2_4_0` (red twin: a deck action that adds a notes part).

## PT-08 GAP (P0 fixtures): the brief's schedule family cannot be built from the named read-only builders: they offer 3 extra fields
(not 6), the UNSELECTED value is one constant, and `_ext` writes values unescaped — the five marks make the file unreadable.
  cmd: t8.py → `fields offered as extras: ['Swimlane (Text1)', 'Phase (Text2)', 'Phase (Text2)', 'Owner (Text4)']`; `UNSELECTED
  constant: 'SENTINEL-UNSELECTED-FIELD-VALUE'`; `five marks via tag: REFUSED ScheduleError The file is not well-formed XML`
  REMEDY: P0 writes its own escaping MSPDI writer (six text fields + an unselected one) in deck_population.py; fix the FIXTURES line.

## PT-09 NOTE (LAW 1 baseline, SURVIVED on H): an unselected field's sentinel reaches no .pptx part, no PDF stream, no record; red twin
(the field selected) is found in all three.
  cmd: t9.py → `unselected Owner: sentinel in pptx=False pdf=False record=False`; `RED TWIN selected Owner: … True True True`.
  P reads no field; Px/Pe must re-run this per page of a K=2 deck. Marking: painted per slide (`_Slide`/`_frame`/`_annex`) — per page
  by construction; UNVERIFIED until Px/Pe.

## PT-10 NOTE (counts re-measured — SURVIVED): population 37 left off (TL 18, CMP 19), 611 fit (TL 306, CMP 305) — t1.py CENSUS lines;
L2 Handoff 169 drawn / 17 off, headline "5 swimlanes, 22 milestones and 164 activities on one slide" (t2.py); L1 Handoff 185/0 at
3.40 pt; Compare L1→L2 142 / 44 off (t4.py `COMPARE L1->L2 Handoff: drawn rows 142 left_off 44 lanes 5`); test_record_2_2 `22 passed in
2.18s`. L2 Handoff K ≥ 2 (17 off) — K = 2 plausible, not simulated. ZF-09's "400/285/115": no flag mapping of L1/L2 reaches 300
items (t2.py printed no ZF09 line) — UNVERIFIED, as the plan says (U8).

## PT-11 NOTE (BYTES — determinism, SURVIVED): the old .pptx and .pdf are byte-identical across two runs 1.1 s apart, so F3 can pin.
  cmd: t2.py → `pptx deterministic: b90d4b498842 b90d4b498842 equal=True`, `pdf … equal=True` (both files).
  Caveat: F3's real-file case L1 Handoff fits only AT EMERGENCY (3.40 pt): any D2a change to an item's extent may flip it to K=2 —
  re-measure after G1 before calling it a pin.

## PT-12 NOTE (U1 attacked — SURVIVED): Compare first-fit is prefix-stable on the real pair.
  cmd: t5.py → `U1 compare prefix-stability: checked 81, differing 0`; red twin `lanes differing 5 of 6`.

## PT-13 NOTE (words): K ≥ 2 makes three more sentences false: slide_sentences' line "⤓ POWERPOINT exports the same slide"
(web/onepager.py:657), the studio's "POWERPOINT hands back the same slide" (lodestar_studio.py:2654), "ONE SLIDE · ONE POWERPOINT"
(:817). Pa changes only the head; Pb item 5 should name these. POLARIS² keeps ZF-09 (O-P2 A) — record it as open.

## PT-14 NOTE (LAW 1 wording): the common brief says "nothing of a left-out task" reaches a page; today a link made to a task since
left out prints its STORED label in the link notes and the Excel links table (route_links: `ln.pred_label`). Pre-existing, not P's;
a P test written to the brief's absolute wording would be red on H. READ only (onepager_links.py:424-436).
