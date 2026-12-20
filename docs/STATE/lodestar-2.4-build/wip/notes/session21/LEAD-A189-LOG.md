# Lead A189 (session_01DbUKyxzqqA4ZzhvMRc3PEb) — running log, build 2

- 2026-12-20 ~06:25Z: the operator reports **PASS on TEST BUILD 1** (`LODESTAR-2.7.0-test1.zip`, pyz = `ffdc0a2`'s tree
  with only its VERSION line changed). Their word, in this session's chat.
- 2026-12-20 ~06:27Z: the operator reports **Fable 5.2 at 100 %** of its weekly limit. The one verifier runs on **Opus 5.5
  high**: a recorded deviation from ADR-0564's first-verifier rule (as ADR-0577 §2 did).
- CI run 50589749676 on `c9533a3`: shard 2/6 red on 3.11 and 3.13 with exactly one failure each,
  `test_embedded_wheel_is_in_lockstep_with_the_source_tree` (red BY DESIGN until close-out rebuilds the wheel); 2212 passed.
- Slip: the item-9 builder's commits carry the previous session's Claude-Session link (lead's prompt error), not this one.
- CI run 50589749676 (`c9533a3`) ended `cancelled`: the only red test in every finished shard was the by-design wheel
  lockstep; floor 1/3 and the browser job were cancelled at 06:48:50Z by the concurrency group when ANOTHER session
  pushed to the build branch.
- **Two leads at once (06:48Z).** Lead A188's session was still alive. Its own B3 builder finished
  (`claude/lodestar-2-7-b3-item9-a188-final`, head `2183ec6`), and it pushed `86d3d69` + `1064430` (B3-RETURN.json and
  an addendum) to the build branch. Meanwhile A189's builder finished on `claude/lodestar-2-7-b3-item9-wip` (`c3b6d23`).
  Compared: after the shared `061263c`, A188's two commits move the same three pins (schedule-page verb anchor,
  sheet-word census, the format sentence). A189's line holds the same moves plus the `session_payload` docstring and the
  negative check widened to 8 schedules. **Ruling: A189's `c3b6d23` is integrated (merge `7c5dab4`); A188's branch is
  not merged.** The operator is asked to close A188's session so only one lead pushes.
- B3 (A189) return, re-read by the lead: DONE, no lead ruling asked. 12 mutants red by name. Negative check: 40 digests
  over TP1–TP5, Hard_File, EVM1, Project5 match `ffdc0a2`. The raw studio state of a MAPPED one-file Timeline differs
  from 2.6 by exactly the "Add another schedule" control that design point 1 requires. **Lead ruling:** accepted as
  the brief's own requirement; every export (pptx/pdf/xlsx/record) is byte-identical. Recorded for ADR-0578.
- Known issues carried to the verifier: a typed-date format-5 restore then cleared says "no status date is recorded for
  <every file>" (true of the record, reads as if of the files); a several-schedule Timeline that draws nothing may call
  "a.xml + b.xml" "a schedule" (unprobed); Large_Test_File not in the byte probe; the 2.6.0 refusal pin in CI uses
  FORMATS monkeypatched to (1,2,4), the released pyz was checked by hand only.
- **Verifier (Opus 5.5 high; Fable spent — deviation) on frozen `2c8b219`:** 4 PRODUCT (all item 2), 1 TEETH, 4 TEXT.
  Survived: item 2's pinned populations reproduced exactly by an independent parser (10 pairs, 0 per-task diffs); LAW 1
  (no predecessor name leaves; nothing on slide/PDF); item 9 one-file bytes on Large_Test_File/2, Project2, TP3, TP4 v2-v5;
  format 5 on the real 2.6.0 pyz; item 10 Excel-only; debt B parse table.
- **Lead rulings (A189), to be confirmed by the operator at test2:**
  - F1: relationship slack adds the successor's leveling delay in its own format (how MS Project places a leveled start:
    verifier measured delay-adjusted slack = 0 exactly for Hard_File_updated 178/179). 'leveling' is named only when no
    moved driving link exists or the delay itself grew. The Hard_File census and the test1 table move (178, 179 → 147).
  - F2: the engine's one-block calendar ruler (00:00 to the project start's time of day) is NOT fixed in build 2 (engine
    + SSI parity). Item 2 refuses such a link BY NAME ("cannot be measured") instead of calling it 'undriven'. Engine
    defect goes to the backlog.
  - F3: 'constraint' only when the start moved later (or the constraint is new/moved) and the constraint date equals the
    new start; otherwise 'own'.
  - F4: FNET / MFO dated on the finish count as constraints with their own sentence; an inactive slipped task gets a
    named refusal, never 'none'.
  - F5: SF and in-network hand cases, red on the verifier's surviving mutants by name.
  - F6: a stored Stop not after Start gets its own sentence; TEST-BUILD/ADR text corrected (MS Project files can show it).
  - F7: mdy prints two digits only for 2000-2068 (the pivot's window), four digits otherwise; Python and JS together.
  - F8, F9: several-schedule wording (plural on an empty Timeline; a restored typed-date record says the record, not the
    files, lacks the status date).
  - Noted, not changed: the 1-working-day threshold uses the PROJECT calendar's day (engine/SSI convention).
