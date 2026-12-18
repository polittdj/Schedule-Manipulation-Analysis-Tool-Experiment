# G5-CRITIC RETURN — completeness of G5 = {Pj, D2e} at the G4 head (2026-12-07 17:20Z)
Copy `scratch/G5-CRITIC/t` (import printed under it); probes and lines `scratch/G5-CRITIC/{probes,out}/`; notes `notes/G5-CRITIC.md`. `m1` / `m2` = prototype copies.

## GAPS (what · printed evidence · owner · amendment)
1. **R-39 has no owner; both drafts lean on it.** p2: studio K 1 `sheets 1, marking [2], export_source [0], prov [0]`; cap130 `sheets 3, marking [2,2,2], export_source [0,0,0]`; POLARIS² `'generated ' anywhere in DOM False`. p1, 8 sessions (Excel and schedule, timeline and compare): `any state value == export source: False`. Producer = four local f-strings in `onepager_actions.py` (`onepager_pptx`/`_pdf`, `compare_pptx`/`_pdf`). D2e's T5 / M5 cannot go green; Pj's Q-Pj1 default (`.prov-chip`) contradicts R-39. → proposal below.
2. **Exposing the producer moves a census pin.** m1: `test_every_function_that_carries_a_sheet_word_is_typed` RED, "Left contains one more item: 'web.onepager_common.compare_source'" ("N rows": a `_STEM` literal). Exports unmoved: record_2_2 + deck_exports "52 passed". → G5a is granted `test_lodestar_schedule_words.py`'s TABLE lines.
3. **A state key moves ALL K = 1 digests, not 18.** m2: "Left contains 101 more items, first extra item: ('timeline-000-template', …". → D2e owns `_as_h` (pops the key by name; undoes its own line there, as Pb did `NEW_FINE`) and `STATE_KEYS`.
4. **Both studio print pins are blind to a source line.** m2 with the line: `test_print_is_the_slide_alone_marked_on_white_on_one_sheet` ×2 and `test_print_gives_every_page_its_own_marked_sheet` ×2 PASS; a server-rendered K = 1 line reds `test_one_slide_has_no_pager_and_the_old_dom` (`595 == 594`, `879 == 878`). → D2e extends both by name, red first (text == state `source`, one per sheet); `H_CENSUS` re-pinned by name, or the line built by script; `test_lodestar_page_hygiene.py` (CSS-variable census) joins MUST HOLD.
5. **POLARIS² print, LAW 1 before G5 — Q-Pj2 must be RULED.** K 1 timeline-000 `sheets 2, marking [1,1]` (one strip on the slide's sheet); compare-000 `sheets 5, marking [1,0,0,0,1]`, slide on sheet 2: none; compare-068 K 3: 17 sheets, slide 1 only. Pj BUILD 5 closes it only with "K = 1 included".
6. **No mark test feeds the new sink.** The source line's only data is FILE NAMES; T9 marks a task and a swimlane, D2e nothing. → T9 and T5 load a file NAMED with the five marks.
7. **CI cannot run T5 (D2e) / T6 (Pj) as drafted.** `grep poppler ci.yml` → none; the `browser` job fails on any skip. → Pb's pattern (dispatch `beforeprint`, `emulate_media`, DOM facts, `/Type /Page`).
8. **Mutants missing.** D2e's T8 (PDF leg) and T3 have none, cap 6 used → cap 8. Pj's T5 / T9 twinless (ATK-Pj-11).
9. **R-34 stops at one subject.** p4: `_population` paints old-seam layouts — `timeline K>=2: 44, compare K>=2: 64` of 594 are no longer served; no POLARIS² test paints those decks' pages. → Pj adds them, or RECORD for Pe.
10. **Stage-E lines missing.** Pj: R-35 per slide (p4b: slide 2's "(continued)" box counts 3 with 1 drawn and names a slide-1 row); pager K == headline K. D2e: the help's "to whole days" (L-15); `source` uses the CLOCK (cap130: "generated 2026-09-30", DATA DATE 2027-05-01 — mutant "built from the data date").
11. **Regression set.** Add `tests/web/test_onepager_deck_page.py`, Pj's new browser file, the 14 census files, `studio_api`; for G5a the tripwire and the released-reader run.

## R-39 OWNERSHIP — proposal A′ (`out/owns.out`, by `comm -12`)
| option | inside G5 | G5a ∩ G5 | verdict |
|---|---|---|---|
| A: G5a = producer + all server words | [] | `lodestar_studio.py`, `test_lodestar_deck_studio.py` | legal (in sequence) |
| **A′: G5a = producer + POLARIS² word** | [] | [] | **smallest; no file twice** |
| B: no pre-stage | [] | — | `ImportError cannot import name 'timeline_source'`: a parallel stage needs the other's symbol |
| C: G5a = producer only | [] | [] | Pj gains two server files |
| D: the prov line instead | [] | — | needs R-39 amended |

**G5a (before G5):** `web/onepager_common.py` (`timeline_source`, `compare_source`), `web/onepager_actions.py` (four call sites), `web/onepager.py` / `onepager_compare.py` (hidden `#opSource` / `#opcSource`, every K), the TABLE lines, a NEW test: page word == the `source=` captured at the export route. m2 with that element: the thirteen POLARIS² files + links_resume + i18n "378 passed".
**D2e adds:** state `source`, `lodestar_studio.js` / `.css` (the line on every sheet), gaps 3–4's tests. **Pj:** OWNS unchanged; prints `#opSource`.

## CHECKED, COMPLETE
- By reading: every PLAN-R G5 item has a BUILD, a red-first test and a mutant (but gap 8).
- m2 through 14 census files: "1 failed, 297 passed, 3 skipped" (the one: no `docs/` in my copy) — inline handlers, scoped population, terminal catch, accessibility, dd_line_ledger, r11_panel_contract hold.
- Words census, `schedule_card`, `studio_api` on D2e's words: "2 failed, 172 passed" (`HELP`: Q-D2e1; my prototype's CSS token).
- WEIGHT: page `1,067,777` B, +194 B on m2.
- G4's pager and print names found; no test names Pj's new ids.

UNVERIFIED: `tests/audit`, `tests/guards`, `tests/installer` (a bare copy reds by environment); poppler on CI's image; m2 is a prototype, not the builders' code.
