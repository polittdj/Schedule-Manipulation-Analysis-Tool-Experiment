# SYNTH running notes (stage E inventory synthesizer)
## Done
- read _BRIEF-SYNTH.md, _BRIEF-INVENTORY.md, *.files.txt, coverage.out (2516 items, 0 unparsable per coverage.py; 21 uncovered marker lines)
## Next
- step1 load.py counts
- step1 DONE (load.py): raw 2516, 0 unparsable; cat NUM551 BACKLOG393 ATTACK383 UNVER341 LAW1 337 STAGEF192 RECORD173 R16 55 SLACK46 ZF09 45
  NOTE: RH ids restart per file (37 dup ids) -> use uid=reader:line. groups G10..G51 are CONTRACT goal ids (D3), not build groups.
- session rank: wip/notes/sessionN -> N; NEXT-SESSION.md by line (<176:8, <287:7, <579:6, <716:5, <775:4, <930:3, <982:2, else 1);
  CONTRACT/STAGE-RULES/NEW-SESSION-PROMPT -> 5. sub-rank: LEAD-RULINGS 3 > S*-lead/NEXT-LEAD-PROMPT/STAGE-E-G5 2 > others 1.
- read R-48 (A178:142-144) and session14 NEXT-LEAD-PROMPT whole.
## Next: dedupe.py (union-find within cat; equal number sets; jaccard claim/quote)
- dedupe at 0.5 (build1.py -> canon.json): 2361 canonical; open NUM 495 LAW1 321 (816 > 14x40: areas will exceed ~40; add primary/history tier)
- status: NUM/LAW1 closes -> "verified in-group" (STAGE-E-G5.md is a LIST, no stage E check has run); 46 claimed closes w/o closing words -> open
## Next: areas.py keyword scoring into 14 areas (E-01..E-14), then pointers.py, lists.py, write outputs
- areas.py: 14 regex-scored areas; E-03 (deck cut) = 170 -> split by group (G1/G2/plans vs G3-G6) at output time => 15 areas
## Next: pointers.py (in-memory -F search over src tests tools lodestar *.py *.js *.css)
- pointers.py DONE: 3072 distinct; found 1334, missing 147, labels 1449, scratch 91, expr 49 (canon.json updated with pointers_found/missing/label)
## Next: read R16/ZF09/SLACK lists by script; costs for BACKLOG; then write.py outputs
- R16 read: words CONTRACT.md:998/110 (operator 12-04); NOT built (grep src/lodestar/tools: no finish_variance/delta basis);
  operator 12-05 01:14Z S7-lead.md:133 "I don't want to do the finish variance now. We can come back to that later." —
  NEXT-SESSION.md:182 reads it as the MS Project CHECK (O2) deferred; sessions 8-14 still list ruling 16 owed to stage E -> CONFLICT, lead ruling needed.
- SLACK: real pair = 00_REFERENCE_INTAKE/mpp/"Large Test File.mpp" + "Large Test File2.mpp" (notes: "the real Large Test File pair", S8-lead.md:363-375,
  probe wip/notes/session8/lead-probe-g5-slack.py.txt; 9th flag, 26th lane field; UID 5603, 15 rows, e.g. prior 56.00 current 686.36 change +630.36). SEEN NOT CHECKED.
  oracle: product engine driving_slack on same files (LAW 2) ; SSI UID_152 Directional Path exports exist for Large_Test_File (other target).
- costs.py: distinct costed open backlog = C2 contrast sweep V3 ~1h (or 5 min narrow words), L10 strips legibility ~30m,
  playwright route-handler noise ~30m, empty-window One-Pager ~10m, 3 TEXT docstrings 2+1+2 m => 135 min (~2h15); rest uncosted.
- RECORD plain questions: hand-written from session14 NLP:33,46 + session13 NLP:38-40 + session12 NLP:26-28 (+R-55: dark sheet prints dark; Compare sheet names each file twice)
## Next: conflicts.py candidates; write.py outputs
- write.py DONE -> build/_areas_part.md, areas_out.json, canon_final.json (15 areas incl. E-15 residue; tier build/plan)
## Next: write2.py (lists R16..UNVER, RECORD questions, conflicts, closed appendix, NOT FOUND, JSON) -> STAGE-E-WORKLIST.md, worklist.json
- DONE: build/STAGE-E-WORKLIST.md (9.6k lines, max 158 chars) and build/worklist.json written (write.py then write2.py; rerun both in that order).
  conflicts X-01..X-08 (X-01 ruling 16 deferred vs owed = lead ruling needed). 18 operator questions. Backlog costed 135 min.
  NOT FOUND 147 distinct; spot-checked opcPageOf (dynamic), /api/swap (route is /onepager-compare/swap), renamed test.
## Next: return StructuredOutput
## PASS 2 (fold R-74 + ATTACK-complete F-01..F-15 + ATTACK-plan P-01..P-25), started 2026-12-10
- read R-74, _BRIEF-SYNTH, SYNTH, ATTACK-complete, ATTACK-plan, _BRIEF-E-VERIFY whole. Base = worklist.json (all 2361 canonical).
- Next: verify each finding's passages (scratch/synth2/pp.py helper) -> FOLD.md table; then fold.py -> write3.py.
- pass2: fold1.py DONE (state1.json: F-01..F-15, P-10..P-14 applied). Read all 15 old areas' entries (show.py). Next: spec.py = area re-cut + hand merges, then write3.py.
- pass2: build2.py (re-cut 21 areas + merges -> state2.json), write3.py (worklist.json, P-15 pointer re-aim), write4.py (md) DONE; rerun order:
  fold1.py, build2.py, write3.py, write4.py. Next: FOLD.md table, validate json, return.
- pass2 DONE 2026-12-10: notes/FOLD.md written; worklist.json (21 areas, 335 canonical open NUM+LAW1, 458 merges) and STAGE-E-WORKLIST.md regenerated.
  lead_ruling_needed = P-25 (stage C built lines in or out; default IN). Returning StructuredOutput.
