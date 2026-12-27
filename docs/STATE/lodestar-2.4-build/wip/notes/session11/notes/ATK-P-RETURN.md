# ATK-P RETURN (A177): SOME-REFUTED
Probes `$B/scratch/ATK-P/probes/`; outputs `lp11.out`, `big.out`, `bigold-head.out`, `words.out`.

## R-9: SURVIVED
(a) P-PLAN :115, :397 and :426 bind 3 s to "L2 Handoff with 4 extras". PLAN-R :211 and JUDGE-P :92 name LP11 on the real L2. REVISION-P has no bound. No plan binds 3 s to a synthetic list. NUANCE: `planP/briefs/Pa.md:74` made that move ("300-task, 8-lane, 6-extra case: ≤ 3 s (U2, LP11)"), and G2/Pa.md :200 copied it.
(b) LTF2 gz: lane `ext:188744015`, include `ext:188743760`, extras std:WBS, Outline Number, Total Slack, % Complete. 186 items (matches P-PLAN's L2 Handoff count). K=4.
- LP11 cold: 0.692/0.688/0.691/0.691/0.694, min 0.688, median 0.691, max 0.694. Warm: min 0.664, median 0.668, max 0.743. Load 0.69→0.89.
- 300/8/6 deck, cold: 4.604/4.324/4.261/4.646/4.332, min 4.261. Warm: min 1.648, median 1.728, max 1.799. Whether 3 s passes depends on the `_em` cache.
- HEAD old seam, 300/8/6: cold min 11.222, median 11.536, max 12.125. Warm min 10.240. This is above R-9's 10-s stress bound. Load 1.83→2.74.

## R-10: REFUTED
(a) `4 failed, 106 passed`. The reds:
- control `…excel_session` :1257 ("Extra items… 'reports.onepager.build_layout.draw'")
- `…cites_a_sheet[build_layout.draw]` and `[build_compare_layout.draw]` ("census never reached")
- `…is_typed`: carried−TABLE = `_timeline.draw, slides_note, _compare, _compare.draw`.

The content matches the premise. BUT a TABLE-only edit (scratch copy) still gives `1 failed, 110 passed`. The control's literal set at :1262 is outside TABLE, so the grant cannot turn it green.
(b) The draws are NOT verbatim. Both DIFFER at `body[10]` (HEAD `late = …`, Pa `pick = sc.pick`). Pa adds the pick lead notes, `elsewhere`, `pick.links`, `pick.subtitle`, `sc.index` colours and `deck_names`. `_compare` (729 lines) ≠ `build_compare_layout`. Only the carried literals are identical (`', row '`, `'a row lies wholly outside the window'`).
(c) slides_note:
- No PATTERNS hit. `_STEM` hits "every row of the list" and "every compared row".
- It takes `(k, what)`, never a document; the census passes a "never:" entry.
- But a schedule PAIR reaches it: `what` is hard-coded `"comparison"` (`_Engine(…, "comparison")`), not taken from `words()`. Printed: `schedule-compare-300-tasks derived schedule schedule … 'This comparison needs 7 slides … every compared row is drawn once.'`
- Timeline answers through `words()`: "every flagged task".
(d) Old entries: `build_layout.draw` HELPER; `build_compare_layout` "plain: an internal error's message"; `build_compare_layout.draw` HELPER.

## Lead
- Grant the :1262 literal.
- Replace "verbatim" with a re-argued class.
- Rule on "compared row" for schedule pairs.
