# FOLD — pass 2 of the stage E work-list: R-74 and the two plan attacks, finding by finding (synthesizer, 2026-12-10)

R-74 (LEAD-RULINGS-A181.md:4-17) read whole first; it wins. Every finding below was checked against the passage it quotes
(scripts: build/scratch/synth2/pp.py prints a passage, ent.py an entry) before it was applied. N = wt-738/docs/STATE/lodestar-2.4-build.
Applied by build/scratch/synth2/fold1.py (status moves), spec.py + build2.py (re-cut, merges, new lines), write3.py (json, pointers),
write4.py (md). Pass-1 outputs are kept as build/scratch/synth2/worklist.pass1.{json,md}.

## R-74 (the lead's ruling 16)
| item | applied / rejected | why / where |
|---|---|---|
| X-01 closed by R-74 | applied | conflicts X-01 status "CLOSED by R-74"; no area holds a ruling-16 line (NUM-051, -079, -099, -102, -114 moved to R16) |
| R16 list "awaits the operator" | applied | every R16 entry status `awaits-operator` (112: 39 of pass 1 + 67 restored by F-01 + 5 moved by F-10/P-14 + R16-S01) |
| ONE question with O3 and O5 | applied | record_questions Q-R74 replaces Q13 (O3 / O5 text from STAGE-C-PLAN.md:438-445; default "not in 2.5.0") |
| stage F says so in words | applied | STAGEF-R74 added; STAGEF-043/-044/-045 carry a changed_by "only if the answer is build it" |

## ATTACK-complete.md
| finding | verified against | applied / rejected | why / where |
|---|---|---|---|
| F-01 67 R16 lines wrongly superseded by S7-lead:133 | S7-lead.md:133-134 (a deferral: "We can come back to that later"); R-74 :13-14; NEXT-SESSION.md:249-250; listed the 67 (all ruling-16 / Finish Variance lines, SLACK-012/-013 included) | applied | status awaits-operator, moved to R16; RECORD-035..-038 among them; O3/O5 folded into Q-R74 |
| F-02 no stage F line for R-74's default | LEAD-RULINGS-A181.md:14 | applied | STAGEF-R74 |
| F-03 seven "no source line" lines | Pb-RETURN.md:15 (an observation); A178:88-91 (R-39), :114-120 (R-43), :121-125 (R-44); lodestar_studio.py:2708 `def source_line` | applied (6 of 7) | LAW1-161/-144/-154/-170/-195/-264 superseded; LAW1-S01 states the requirement. LAW1-142 kept open (its point is the ink check counting alpha, a TEETH line) with a changed_by note. Same class found by me: LAW1-162, LAW1-210 (Q-Pb6) superseded by R-43 |
| F-04 four STAGE-E-G5 lines superseded by a re-mapping | STAGE-E-G5.md:3, :45 ("N2 -> F3; L8 -> F8a for the STRIPS only; L16 -> E2's test ... STILL OPEN ... the source line + pager under translation") | applied | NUM-476 -> E-12, ZF09-031 open, LAW1-252 -> E-03 (merged into LAW1-270, note: strips held, source line + pager open), LAW1-260 -> E-04 |
| F-05 ZF09-028 closed by an in-group verifier | Pb-v2-RETURN.md:1-4; A178:6-8 (R-27 "stage E has the final word"), :143 | applied | ZF09-028 open "verified in-group"; NUM-447 -> E-12 (merged into NUM-405) |
| F-06 citations of headings | PLAN-R.md:72 is a heading, :74-76 the words; A177:136 a heading, :137 R-17 | applied | ZF09-010 re-cited :74-76 + A178:6-7; NUM-373 re-cited :137; X-02 resolved |
| F-07 no-slide middle sheets fixed by #756 | session13/NEXT-LEAD-PROMPT.md:14, :21-22; A179:14 (R-62); A178:211-216 | applied | RECORD-153 closed; STAGEF-101, ATTACK-318, ATTACK-322 superseded; LAW1-209/-211/-213/-272 merged into new LAW1-S02 (E-01) with LAW1-136/-137/-178/-230/-275 |
| F-08 PjAB TEETH closed and open at once | Pj-v1-r1-RETURN.md:6 (closes v1's D1-D9); PjAB-RETURN.md:1 (later, 16:26Z); A178:209-210 (R-56) | applied | BACKLOG-241, -245 re-opened, joined to BACKLOG-330 / -249 / UNVER-283 (uncosted: the notes give no cost) |
| F-09 Q15 asks to keep a change R-55 reversed | Pj-fix-v2-r2-RETURN.md:41; Pj-v2-r2-RETURN.md:54; A178:192-195 | applied | Q15 dropped; RECORD-120, -122 superseded; BACKLOG-329 stays |
| F-10 ruling-16 lines in check areas | R-74 :12; tree grep (no schedule_variance.py / variance_days) | applied | NUM-051, -099, -102, -114 -> R16; NUM-100 superseded by S14-lead.md:31 (read: "LODESTAR.pyz current (1,848,003 bytes)") |
| F-11 D2p-v2's stage-E block only an UNVER line | session11/notes/D2p-v2-RETURN.md:12-20, :33 (the attacker's path said session12; the file is session11) | applied | NUM-S03 (merged into NUM-298, E-15), LAW1-S04 (merged into LAW1-116, E-05); UNVER-151 narrowed to "paper print" |
| F-12 misfiles | each entry read | applied (LAW1-166 differently) | NUM-447 -> E-12; LAW1-291 -> E-02; NUM-314 -> E-15 INK; LAW1-272 -> E-01. LAW1-166 merged into LAW1-234 (E-04 source line): its seam is the line's wrapping at the name cap; the marking consequence is checked by the same probe |
| F-13 merges that dropped a word | RD:202 / RC:165 / D6:123 claims read | applied | STAGEF-111 (+hygiene), UNVER-125 (+browsers), R16-038 (+A176 condition) |
| F-14 "until the operator answers" premises | A176:56, :58 | applied | changed_by notes on NUM-171 (merged into NUM-148), NUM-175 / NUM-252 (merged into NUM-227) |
| F-15 answered questions open in RECORD | S10-lead.md:19-21; A176:56-59; A177:171 | applied | RECORD-065/-066/-067/-070 closed; RECORD-075 closed (an answer); RECORD-076 closed by R-21 |
| task (1) C3 / C4 definitions in no entry | STAGE-C-PLAN.md:58-59 | applied | R16-S01 (awaits the operator) |
| task (1) D2p-v2 block | = F-11 | applied | as F-11 |

## ATTACK-plan.md
| finding | verified against | applied / rejected | why / where |
|---|---|---|---|
| P-01 E-01's oracle counted working days | lodestar_schedule.py:800-804, :821-824; A176:61-68, :94-100, :114 | applied | E-09 DONE oracle: calendar days, exact microseconds, k formula, 389 -> 1.0 |
| P-02 E-07's oracle was the function under test | chrome.py:1317; lodestar_shell.py:69-71; htmlkit.py:22-23; i18n.py:1007-1008; A178:159 (R-52 (1)) | applied | E-01 / E-02 / E-03 oracles: sentences typed by hand, chosen by the probe's classification; Spanish prints the English sentence |
| P-03 E-12's seam missed schedule_slack.py | lodestar_schedule.py:87, :893; schedule_slack.py:9-37; test_schedule_slack.py:1137-1158; probe: ssi_uid152 76 values, 0 non-zero; LastSaved 2026-07-15 vs 2026-06-22 | applied | E-11 SLACK files / tests / three-layer oracle |
| P-04 E-06 counted the wrong population | onepager_common.py:93-120; STAGE-E-G5.md:14, :17 | applied | E-04 SRC oracle: windowed document's count |
| P-05 K and lanes counted with the rule under test | reports/onepager.py:3886-3889 | applied | E-12 PAGER oracle: K from PPTX / DOM / sheets; lanes from "Lane name" shapes |
| P-06 "exports_2_4_0" names no artifact; K = 1 exceptions | test_record_2_2.py:26, :490; session14 NLP:57 (shallow); A177:196-199; A178:20-22 | applied | E-13 KEXP oracle: bb33bd23 under 3.10 -I, exceptions by name |
| P-07 2.4.0 cannot restore a schedule record | A177:171-174 | applied | E-14 RECORD oracle split |
| P-08 E-02 read one token file | lodestar_tokens.css :194 / :203 / :288 / :363 (grep) | applied | E-15 INK oracle reads both token files |
| P-09 byte search cannot see compressed PDF | STAGE-E-G5.md:23; /usr/bin/pdftotext present | applied | E-05 / E-06 oracles: pdftotext + attachment, zip members decompressed, logs |
| P-10 superseded witnesses still open | A176:78-80, :114 | applied (2 differently) | NUM-138, -140, -176 superseded; NUM-139 merged into NUM-212 (its census counts) with a note; also NUM-111/-129/-135/-197 (same passage) superseded |
| P-11 NUM-144 states the old summary rule | A176:6-29; onepager.py:3298-3312 | applied | superseded |
| P-12 LAW1-172 / NUM-159 | A178:124-125, :132 | applied (NUM-159 partly) | LAW1-172 superseded; NUM-159 kept open (subtitle counts and the Excel Notes sentence remain) with a changed_by note that the page's deck note was removed |
| P-13 pre-R-20 timings | A177:159-168 | applied | NUM-285 superseded; X-04 dropped |
| P-14 = F-10 (+NUM-079, NUM-100) | NEXT-SESSION.md:236-239 (NUM-079 is a Finish Variance line) | applied | NUM-079 -> R16; NUM-100 as F-10 |
| P-15 polluted FILES, cap 12 | pointers.py:70-81 (the last-component fallback); write.py most_common(12) | applied | write3.py: definition-first re-aim (527), substring hits dropped (52), plain words -> labels (222), FILES/TESTS uncapped and built only from definition / by-name hits; residual: a test-helper name may land on an unrelated src def (stated in the md) |
| P-16 plan vs build tier | S8-lead.md:379; NEXT-SESSION.md:55-57 | applied | tier written into every json entry: build / stage-C built (sessions 7-8) / plan |
| P-17 misfiles (NUM-535, LAW1-323, LAW1-292) | entries read | applied | NUM-535, LAW1-323 -> E-01 GUARD; LAW1-292 -> E-02 (merged into LAW1-278) |
| P-18 areas too big; splits | counts recomputed | applied | 21 areas (E-01 .. E-21), largest 32 canonical lines, after 458 hand-checked merges (rule in spec.py and the md) |
| P-19 the archive on 3.10 checked nowhere | schedule_slack.py:11-12 | applied | NUM-S06 (E-20) + the precondition in ORDER and in E-07 / E-11 / E-13 / E-14 oracles |
| P-20 the guard's lines in no area | session14 NLP:3, :14-17; A180:20-28 | applied | E-01 GUARD area; LAW1-S05 added |
| P-21 installers are stage F's; A0923 unenumerated | session14 NLP:44, :67-69; grep of N for A0923 | applied | NUM-370/-518/-519/-522/-524/-527 -> STAGEF; BACKLOG-S02 names what the notes give (A0923-TST-001, the 16 conflicts' xfails, A0923-IMP-004) for the lead to confirm |
| P-22 Q13 was not R-74's question | R-74; STAGE-C-PLAN.md:438-445; NUM-065 | applied | Q-R74; r16_summary says what a check would compute only if built |
| P-23 ZF-09 computable; X-02/X-03/X-08 settled | web/onepager.py:754-777; A178:6-10, :146 | applied | zf09_summary; X-02, X-03, X-08 resolved; BACKLOG-S01 ("1 swimlanes", onepager.py:777 read) |
| P-24 the real pair's slack | S8-lead.md:369-375; PROVENANCE.json; probe: UID 5603 in both goldens | applied | slack_summary and E-11 brief, caveats included |
| P-25 stage C's built lines in or out | R-48 (A178:143); NEXT-SESSION.md:55-57; S8-lead.md:379 | NOT applied — the lead's | lead_ruling_needed; synthesizer default: IN |

## Rejected
None outright. Changed in the applying (stated above): F-03 (LAW1-142 kept open), F-12 (LAW1-166 to the source-line area), P-10
(NUM-139 merged, not superseded), P-12 (NUM-159 kept open, noted).

## Not settled by either attack (kept open)
X-05 (F3 population 96 / 594), X-06 (LENS A 679 / 728), X-07 (sheet counts, two font sets): recount on the head. ATTACK-complete's own
UNVERIFIED (four RETURN files not read line by line; O3/O5 never asked rests on R-74's reading) stands.
