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
- **Fix round 1** (`2757622`..`4308620`): F1-F9 done red-first; item 2 re-pinned once (Hard_File→_updated pushed 9→11,
  leveling 4→2; LTF→LTF2 619→618 pushed, leveling 0→1; new pins Project2→5 and LTF→LTF_Leveled); no PPTX/PDF pin moved;
  F7 moved 4 studio-state digests (labels 2069-2099 gain two digits, proven the only cause). An independent oracle
  extension agrees 0 per-task diffs on 12 pairs.
- **Re-verify (Opus high) on `4308620`:** F1, F2, F4-F8 FIXED; F3, F9 PARTIAL. New: N1 PRODUCT (the 'SNET on the status
  date' variant names a constraint that does not hold the start: _updated2→_updated3 UIDs 267, 403), N2-N4 TEETH
  (5 reachable mutants survive the item-2 guards: window boundary / predecessor end / FF-SF successor finish; FNET
  date-only; same constraint with the start moved), N5 minor, N6 TEXT (restored + live mixed unstated wording).
  Per ADR-0564 the survivors reopen the stage: one more fix and re-verify.
- **Lead rulings, round 2:** N1 — the status-date variant counts only when the working time from the constraint date to
  the start is 0 on the task's calendar; pin _updated2→_updated3. A GROWN leveling delay outranks a moved driver
  (confirmed; the ruling's text). N2-N4 — hand cases, red on each named mutant. N5 — the half-up rounding gets a
  hand case; guard9999 is unreachable (recorded). N6 — in scope: name restored and live unstated parts apart.
  `schedule_read._show_date` follows mdy's window (two digits only for 2000-2068), so an Excel/DATA date cell reads
  back as itself.
- CI run 50594650471 on `2c8b219`: every finished shard's only red is the by-design wheel lockstep; browser job green;
  `test shard (3.13, 1/6)` HUNG in its test step for 2 h+ (3.11's 1/6 passed in normal time). No log until it ends;
  watched on the next run.
- **Fix round 2** (`0210fe1`..`66ad7ce`): N1-N6 and `_show_date` done red-first; new pin Hard_File_updated2→_updated3
  (constraint 10→8, leveling 0→2: UIDs 267, 403). 37 of 38 mutants red; guard9999 unreachable (recorded).
- **Re-verify round 2 on `66ad7ce`:** N1-N6 and `_show_date` FIXED; oracle4 0 per-task diffs on 12 pairs. New, all on
  CONSTRUCTED inputs only (census: 0 rows in every tracked pair): N7 TEETH (gap measured on the project calendar
  survives), N8 TEETH + wording (a zero-gap SNET not on the status date reads 'undriven' with a false 'no constraint'
  sentence), N9 PRODUCT (a constraint date inside the one-block window reads gap 0).
- **Lead note (ADR-0564 anti-weakening):** `test_a_constraint_on_the_status_date_is_a_constraint`'s old input (v3→v4
  UID 15, MSO 04-30 08:00 after a 02-09 start) changed from 'constraint' to 'own'. Accepted: the round-2 ruling refutes
  that pin (the constraint is 57 working days after the start; it cannot hold it).
- **Lead rulings, round 3:** N9 — a constraint date or start inside the one-block window is refused by name ('window'),
  as F2's link ends are. N8 — the zero-gap rule holds for ANY SNET/MSO date (a constraint with no working time before
  the start holds it), with a third sentence form; the on-start and on-status-date sentences stay. N7 — hand case.
  **Stopping rule set now:** round 3's re-verify covers its diff and the item-2 mutant battery; any further finding that
  appears only on constructed inputs (0 tracked rows) goes to ADR-0578's disclosed known issues / costed backlog and does
  not reopen the stage. A finding on a tracked file still reopens it.
- **Fix round 3** (`25b356e`): N7-N9 red-first; no population pin moved (5,170 tasks, 12 pairs, 0 diffs vs `66ad7ce`).
- **Re-verify round 3 on `25b356e`:** N7, N8, N9 FIXED; oracle5 0 reason / 0 phrase diffs on 12 pairs; 68 mutants, 62 red
  by name, 6 survive: guard9999 (unreachable), n1_le / n8_le / r3_signed_ge (equivalent: by argument + a 152,000-pair
  monotonicity fuzz, by construction), and N11's two. **Under the stopping rule, nothing reopens the stage.**
  Lead's own slip: the round-3 workflow first stopped before its re-verify because the script read the fixer's
  "None needed" as a ruling request; fixed and resumed (the fix came from cache).
- **Disclosed for ADR-0578 (constructed inputs only, 0 tracked rows), costed backlog:**
  - N10: on a one-block calendar whose block does not start at the project start's time, the engine's contiguous
    ruler mis-places the block, so the zero-gap test can give a false 'constraint' (new with N8's any-date rule) or a
    false 'undriven'. Root cause is the engine ruler defect (F2); fix it engine-wide with the SSI pins re-derived.
  - N11: two surviving mutants of the N9 refusal (moved-only gate; order against 'inactive') with no hand case.
  - N9 over-refusal: an in-window constraint days before the start reads 'window' where a true 'undriven' was
    measurable.
  - The 1-working-day threshold uses the PROJECT calendar's day (engine/SSI convention); the operator's words do not
    say whose day.
  - Item 2's RULE still has no external oracle (the operator's MS Project Task Path check not received).
- Integrated: merge `a7c585f` into the build branch.
