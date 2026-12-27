# ATK-O RETURN — premises of R-6 / R-7 / R-8. STATUS: ALL-SURVIVED (two wording/scope corrections below)
Copies: `$B/scratch/ATK-O/head` (archive e3c2e81), `pa` (+7 Pa files, each `cmp-equal`). Imports printed under each copy. Probes `$B/scratch/ATK-O/probes/`. No d2b family in either copy: census = 728 cases (648+49+31).

## R-6 — SURVIVED
`r6.py deck`: `TOTAL dates_not_once 46, explained 46, unexplained 0` (label == name+" (s – f)"/"(d)" + " · <alias (TextN)> <value>" per selected field, computed from the case's SchedTasks). `r6.py old` (HEAD): `TOTAL 31, explained 31, unexplained 0`. Teeth: run dropped -> every fault UNEXPLAINED. Schedule family carries NO other page-fault kind. Spec: onepager.py:3295-3299 (`extras_text` docstring "after its whole label (LODESTAR 2.5)"), :3680 `label = slide_label(...)`, :3683 `label += more`; compare :1928; `test_onepager_progress_layout.py:913 test_the_extras_follow_the_whole_label_in_selection_order_and_skip_empty_values`.
HAZARD: R-6's per-item extras must NOT be keyed by (lane, name) (see d.14 below) — key by item identity.

## R-8 — SURVIVED
(a)=(b): all four `faults identical True`, HEAD old page == Pa page byte-equal True.
(c) own geometry: A26/A17 — the CHIP box is ON the slide (x 108.0..118.0); its NAME (500 W, legend at the 2.0-pt floor of `legend_zone`) runs x 121.0..1065.0 by the layout's `label_width`, slide 960 -> 105 pt past. RECORD OS-1 must read "the chip's swimlane NAME runs off the slide", not "chip". A28/A19 — `year_label_half` = 10.0; centre pitch 18.90 / 18.60 (band > YEAR_MIN_BAND 18 draws a 20-pt label): 41 / 35 intersecting pairs, worst 1.10 / 1.40 pt (ink-only 19.2 still > pitch; glyph side bearings UNVERIFIED without a render).
(d) census: K=1 & old-equal & page fault = the four + `schedule-compare-30-tasks dates_not_once 4` (R-6's). ORDER: pin AFTER R-6, else R-8 swallows those 4 as advisories.
LEDGER: timeline-A26-limits-widest off_slide 1 (legend:4); compare-A17-limits-widest off_slide 1 (legend:8); timeline-A28-years-44 text_on_text 41 (frame); compare-A19-years-38 text_on_text 35 (frame). D2b's family after R-1: UNVERIFIED, re-run.

## R-7 — SURVIVED
(a) compare-264: uid 293 (sheet row 44 / prior row 39) 2026-11-14 both sides; uid 324 (row 49 / prior row 44) 2027-05-06 both sides; both UNCHANGED (no ghost drawn); page 1 item 40 / page 2 item 5 — each row whole on one page. Judge: `slide_pair [deck] 'Structures' on pages [1, 2]` only. Twins should use MOVED rows.
(b) cases with >=2 items sharing (casefold lane, name): population TL 14, CMP 25 (matched-dup 20); deck23 TL 1, CMP 2; schedule 0. e.g. timeline-035 ('logistics','Test'), -059, -102, -113, -138. (lane, name, start, finish) still collides once: compare-246 matched '464' vs removed 'R1464' — add ROLE (0 collisions then).
(c) CLASS LIST (hand cases, `r7c.py`, each control red):
- deck_oracle :315/:326 d.3/d.4 Counter — MISS (A twice, B absent: [] / []).
- :417 d.9 dates — MISS by design (named twice not judged).
- :459 d.10 risk_lanes by NAME — MISS ([]; control red).
- :569 d.14 `wanted` (+ deck_population :775 `_extras`) — FALSE FAULT (`field_not_shown ... lacks ' · Stage S-B'`).
- :593-622 d.15 notes by name — no false fault; weak.
- :704 d.19 — FALSE FAULT (`slide_pair ... pages [1, 2]`).
- :272 d.1 `spelled` — sound.
- page_space_oracle :1337-1344 `_expect_faults` set + `name not in left` — MISS (both []).
