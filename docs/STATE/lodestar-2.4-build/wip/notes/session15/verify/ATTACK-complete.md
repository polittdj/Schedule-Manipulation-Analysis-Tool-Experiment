# ATTACK-complete — plan attack on STAGE-E-WORKLIST.md / worklist.json (lens: completeness and fidelity)
Attacker: sub-agent (Opus 5.5), 2026-12-10. R-74 (LEAD-RULINGS-A181.md) read whole first; it wins.
N = wt-738/docs/STATE/lodestar-2.4-build. Tree untouched; no test run; no git. Helper: scratchpad/atkc/idx.py (read-only index
raw "reader:line" -> canonical id, built from worklist.json + notes/inv/*.jsonl: 2361 canonical, 2516 raw, every raw mapped).
Each finding: WHAT IS WRONG / EVIDENCE (path:line, quoted) / FIX TO THE WORK-LIST.

## Findings

### F-01 [R-74 / RECORD] 67 ruling-16 entries are SUPERSEDED by a passage that does not close them; O3 and O5 are among them
- WRONG: the appendix marks 67 entries "superseded by wip/notes/session7/S7-lead.md:133" (NUM 35, R16 11, UNVER 8, RECORD 5,
  BACKLOG 3, ATTACK 2, SLACK 2, STAGEF 1), among them RECORD-036 (O3, Compare columns), RECORD-038 (O5, dash vs 0 with no
  baseline), RECORD-037 (O4), RECORD-035 (O2's seven-cell MS Project check), R16-011/-012/-018 (the rule, the count, stage F's
  ruling-16 sentence), UNVER-046 (MS Project's own Finish Variance UNVERIFIED).
- EVIDENCE: the closing passage, S7-lead.md:133-134: "I don't want to do the finish variance now. / We can come back to that
  later." — a deferral, not a drop. R-74 (LEAD-RULINGS-A181.md:13-14): "The R16 list stays in the work-list, marked 'awaits the
  operator'. The operator is asked ONE question (build it in 2.5.0, or 2.5.0 ships without it) together with O3 and O5";
  R-74 :9-10: "NEXT-SESSION.md :249: questions O3 and O5 are to be asked 'before ruling 16 is built' and were never asked."
  NEXT-SESSION.md:249-250 (read): "The plan's questions for the operator (its section 5, O1-O6) are NOT asked yet: O3 and O5
  before ruling 16 is built".
- FIX: move all 67 back out of the appendix into the R16 list with status "awaits the operator (R-74)" (not open for stage E,
  not closed); in RECORD, re-open RECORD-036 (O3) and RECORD-038 (O5) and fold them, with Q13, into ONE operator question per
  R-74 (default: 2.5.0 ships without ruling 16). Q13's current text ("Do you still want to come back to the Finish Variance
  later") carries neither O3 nor O5. Keep RECORD-035/-037 (O2, O4) under the same "awaits the operator" mark, since they only
  bite if the answer is "build it in 2.5.0". (Checked and NOT a finding: SLACK-012/-013's figures are finish-variance figures
  — attack-law2.md:211 "UID 1490: −1563.11 as counted" is a compared variance row; the driving-slack half of SKC2-10, :219-222
  "this day is in the driving slack's ruler and the product's CPM as well", survives OPEN as SLACK-014 and SLACK-017.)

### F-02 [R-74 / STAGEF] no stage F entry carries R-74's default "the ADR and README say 2.5.0 ships without ruling 16"
- WRONG: STAGEF holds only STAGEF-045 ("ruling 16's sentence", STAGE-C-PLAN.md:463 — the sentence describing a BUILT figure),
  STAGEF-044 and -043 (ruling 16's run "only if O4 is answered (b)"). None says the default R-74 sets.
- EVIDENCE: LEAD-RULINGS-A181.md:14: "until they answer, the default is: not in 2.5.0, and stage F's ADR and README say so in
  words."
- FIX: add STAGEF entry "ADR-05xx and lodestar/README.md state in words that 2.5.0 ships without ruling 16 (the delta basis /
  Finish Variance), unless the operator's answer to the R-74 question says build it" (src LEAD-RULINGS-A181.md:14); mark
  STAGEF-045's "ruling 16's sentence" as conditional on that answer.

### F-03 [LAW 1 / fidelity] seven OPEN E-06/E-07 LAW 1 lines tell the verifier to expect "NO source line" — a gap R-43 closed by building it
- WRONG: LAW1-161 (E-07, Pb-RETURN.md:15) reads "Stage E checks LAW 1 for Pb: ... marking strips on every sheet, and no source line
  on the printed sheet (Q-Pb6)". Six more open lines state the same absence as the thing to check, with no word that it fell:
  LAW1-144 (ATK-D2e-RETURN.md:8), LAW1-154 (D2e-brief-RETURN.md:12), LAW1-170 (ATK2-Pj-RETURN.md:20), LAW1-195
  (ATK-Pb-RETURN.md:33), LAW1-264 (LEAD-RULINGS-A178.md:46), LAW1-142's "(no source line on paper)" (D2e-v1-RETURN.md:6).
- EVIDENCE: Pb-RETURN.md:15 quoted: "LAW 1: sentinel nowhere (4 sinks, both kinds); strips every sheet; NO source line." — an
  observation of G4's head, not a requirement. LEAD-RULINGS-A178.md:90-91 (R-39): "G5's rulings expose the export source string
  once and print it on every sheet of both programs"; :114-116 (R-43): "the line is BUILT BY SCRIPT at print time on every sheet
  (K = 1 included) beside the two strips"; :121-123 (R-44) for POLARIS². The tree has it: src/schedule_forensics/web/
  lodestar_studio.py:2708 `def source_line(st: OnePagerSession, page: str, deck: Deck | None, made: dt.date) -> str | None:`.
- FIX: re-word these seven as historical (status "superseded-by LEAD-RULINGS-A178.md:114 (R-43) / :121 (R-44)"), and keep ONE
  open E-06 line that states the REQUIRED behaviour: "each printed sheet of both programs carries exactly one source line == the
  export's `source` string, K = 1 included, beside the two strips; a host with no source prints none" (srcs R-43, R-44,
  LAW1-191, LAW1-219). As written, a verifier checking LAW1-161 literally would call a correct sheet a failure.

### F-04 [NUM / LAW 1 / ZF09] four lines of R-52's stage-E list (STAGE-E-G5.md) were SUPERSEDED because a test was named for them
- WRONG: NUM-476 (N2: "pager K == headline 'on K slides' (Timeline only)"), ZF09-031 (same line as ZF-09), LAW1-252 (L8: strips,
  source line and pager not translated in a non-English session), LAW1-260 (L16: a print during a preview carries the printed
  slide's line) are in the appendix, "superseded" by STAGE-E-G5.md:45.
- EVIDENCE: STAGE-E-G5.md:3: "STAGE-E LIST for G5 (every NUMBERS / LAW 1 line; stage; the test that holds it — 'unnamed' = the
  brief/addendum orders a proof and names no test)". The closing passage, :45: "Stage-E list above: N2 -> F3; L8 -> F8a for the
  STRIPS only; L16 -> E2's test." — it RE-POINTS the holding test; it does not drop the line, and for L8 it says "STRIPS only"
  (the source line and pager under translation stay open: :45 "STILL OP[EN]", = ATTACK-356). LEAD-RULINGS-A178.md:166-167
  (R-52 item 5): "`planR/STAGE-E-G5.md` = the critic's list (13 NUMBERS + 17 LAW 1)". The brief (_BRIEF-SYNTH.md step 3): "only
  the lead's model (Fable, stage E) closes a NUMBERS / LAW 1 line". With these four out, the work-list carries 12 of the 13 N
  lines and 15 of the 17 L lines.
- FIX: re-open all four: NUM-476 + ZF09-031 into E-05 (held by Pj-ADDENDUM F3), LAW1-252 into E-08 or E-07 (strips by F8a;
  source line and pager under translation STILL OPEN, src :45), LAW1-260 into E-06 (held by D2e-ADDENDUM E2).

### F-05 [ZF09] ZF09-028 CLOSED by an in-group verifier's oracle; ZF-09's final word is stage E's by ruling
- WRONG: ZF09-028 status "closed", closing passage = Pb-v2-RETURN.md:3 (G4's own second verifier).
- EVIDENCE: Pb-v2-RETURN.md:1 "# Pb-v2 RETURN — PASS · wt/Pb @ d20f393d"; :3 "headline lanes/ms/acts/'on K'; HUD ... Result: 150
  agree; 1 disagreement `x-noted` = ORACLE WRONG". LEAD-RULINGS-A178.md:6-8 (R-27): "the headline's 'on K slides' and the deck's
  swimlane count are BUILT now ... NUMBERS — stage E has the final word"; :143 (R-48): "stage E ... ZF-09's final word".
- FIX: status "open — verified in-group by Pb-v2-RETURN.md:3 (150 of 151 agree; the 1 is the oracle's)" in the ZF09 list and
  E-05. Related misfile: NUM-447 (the same Pb-v2 records "timeline-006 38/29/40 on 2 slides; t3 816/86/783 on 29; c3 K30;
  cap130-links '1 of 3'", Pb-v2-RETURN.md:4) sits in E-10 "The record (format 4)"; move it to E-05 (headline counts, ZF-09).

### F-06 [conflicts] X-02 lists ZF09-010 as an OPEN conflict while the appendix marks it superseded
- WRONG: conflicts X-02 "ZF-09 on POLARIS²: old seam byte-for-byte, or the new headline?" names entries ZF09-010 and ZF09-035;
  the appendix marks ZF09-010 superseded by PLAN-R.md:72.
- EVIDENCE: PLAN-R.md:72 is a heading ("### 1.2 More than one slide (stage P) ..."); the words that settle it are :74-75: "planP's
  'POLARIS² keeps the old seam' both / FALL", and LEAD-RULINGS-A178.md:6-7 (R-27) built it in "POLARIS²'s Timeline headline".
- FIX: cite PLAN-R.md:74-75 (not :72) as the closer, and drop X-02 from the open conflicts (later wins: session12 R-27 over the
  session9 P-PLAN default) — or, if kept, say it is resolved. Same citation fault: NUM-373 is "superseded" by
  LEAD-RULINGS-A177.md:136, a heading ("# PRE-CARRY-IN RULINGS ..."); the closing words are :137 (R-17 "R-5 ruled at the carry-in
  ... KEPT. NUMBERS (stage E)"), which keeps the line open as NUM-376 — the supersession is right, the citation is not.

### F-07 [LAW 1 / fidelity] the "no-slide page prints unmarked middle sheets" lines stand OPEN as defects; #756 fixed them, R-62 answered the record
- WRONG: LAW1-209 (E-07), LAW1-211 (E-07), LAW1-213 (E-07), LAW1-272 (E-13), ATTACK-318, ATTACK-322, STAGEF-101 are open and
  phrased as live defects / owner questions; RECORD-153 ("to be taken to the operator as a POLARIS fix in its own PR") is open.
- EVIDENCE: session13/NEXT-LEAD-PROMPT.md:14: "#756 (ADR-0565, every printed sheet carries the CUI marking) MERGED by A179 on the
  operator's yes (R-62)"; :21-22: "The lead made the browser module's R-56 and K = 1 sentences true on the merged tree (#756 fixed
  the no-slide middle sheets)". LEAD-RULINGS-A179.md:14 (R-62): "THE OPERATOR'S YES ON #756". LAW1-272's own src,
  LEAD-RULINGS-A178.md:215-216: "RULED: not fixed in #738 ... taken to the operator as a POLARIS fix in its own PR".
- FIX: RECORD-153 -> closed by LEAD-RULINGS-A179.md:14 (asked and answered; #756 merged). STAGEF-101 / ATTACK-318 / ATTACK-322
  -> superseded by session13/NEXT-LEAD-PROMPT.md:21-22. The four LAW 1 lines -> ONE open E-07 line: "every printed sheet of a
  no-slide page (/onepager under an empty window; Compare's 17-sheet case; /help's 21 sheets) carries the marking — fixed by #756
  (ADR-0565), re-checked by stage E", with Firefox / Safari held separately by the print guard (#757, R-69). Move LAW1-272 from
  E-13 to E-07.

### F-08 [RECORD] the R-55 / R-56 TEETH: three Opus-found mutants are CLOSED in the appendix and OPEN in BACKLOG at once
- WRONG: BACKLOG-241 (Alt / Meta dropped from the key guard) and BACKLOG-245 (KEEP regex widened) — both PjAB-RETURN.md — are
  "closed by Pj-v1-r1-RETURN.md:6"; BACKLOG-330 (the same three TEETH, LEAD-RULINGS-A178.md:210) is open. Not listed in conflicts.
- EVIDENCE: Pj-v1-r1-RETURN.md:6 "v1's D1-D9 are fixed (checked by my own runs, below)" — Pj-v1's D-list, not PjAB's (PjAB ran
  later on a replay tree: PjAB-RETURN.md:1 "2026-12-08 16:26Z"). LEAD-RULINGS-A178.md:209-210 (R-56, later, a ruling): "three TEETH
  (Alt / Meta unguarded, the KEEP set widened, the overflow threshold at +200) — stage E's backlog checks each against the FINAL
  tests (UNVERIFIED whether any still survives there)".
- FIX: BACKLOG-241 and -245 back to OPEN, joined to BACKLOG-330 / BACKLOG-249 / UNVER-283 as one costed backlog item; no closing
  passage exists for them.

### F-09 [RECORD] Q15 asks the operator to "keep" a full-screen change the lead REVERSED (R-55); its own srcs say the opposite
- WRONG: record_questions Q15: "On a screen wider than about 1436 pixels, the one-slide full-screen picture now fits inside its
  frame instead of hanging past it - keep the change?" srcs "Pj-fix-v2-r2-RETURN.md:41; Pj-v2-r2-RETURN.md:54".
- EVIDENCE: Pj-fix-v2-r2-RETURN.md:41: "K = 1 full screen keeps H5's old clipping on screens wider than ~1436 px (the slide hangs
  past its host"; Pj-v2-r2-RETURN.md:54: "K = 1 full screen keeps H5's sideways hang past ~1436 px". LEAD-RULINGS-A178.md:192-195
  (R-55): "AT K = 1 FULL SCREEN STAYS H5'S PICTURE ... H5's own sideways hang of a one-slide list on screens wider than about
  1436 px ... is an OLDER defect: BACKLOG, after 2.5, not stage F." The "now fits" wording is RECORD-120 / RECORD-122 (Pj-v2:50,
  Pj-fix-v1-r1:18), both before R-55 and both still OPEN.
- FIX: drop Q15 from the operator's questions; mark RECORD-120 and RECORD-122 superseded by LEAD-RULINGS-A178.md:192-193; keep
  BACKLOG-329 (after 2.5) as the only entry. (The operator then gets 17 questions + the R-74 one, not 18.)

### F-10 [R-74] ruling-16 lines sit inside stage E's CHECK AREAS
- WRONG: NUM-051 in E-11 ("C3 adds ONE archive member (reports/schedule_variance.py): MODULES and the member census move from 59",
  STAGE-C-PLAN.md:30); NUM-114 in E-15 ("C3, C4, C7, C8, C9 are numbers and wait for the operator's answers and the lead's model",
  REST-OF-C-PLAN.md:174); NUM-099 in E-12 driving slack ("The delta basis ... is not to be built now", S7-lead.md:133); NUM-102 in
  E-09 ("ruling 16 numbers are not built", NEXT-SESSION.md:57). Also NUM-100 in E-11 is session 8's TEST BUILD archive
  ("1,725,242 bytes, 59 members ... stage C but ruling 16", TEST-BUILD.md:3), not the head's (S14-lead.md:31: "LODESTAR.pyz
  current (1,848,003 bytes)").
- EVIDENCE: LEAD-RULINGS-A181.md:12 (R-74): "stage E's CHECK AREAS hold only lines of what IS built at the head. No agent builds any
  part of ruling 16 (C3, C4, C7, C8, C9)." Tree check (grep, read-only): no reports/schedule_variance.py; `variance_days` /
  `FieldMapping.basis` absent from src/ and lodestar/ (the only "schedule_variance" hits are POLARIS's EVM
  `compute_schedule_variance`, unrelated).
- FIX: move NUM-051, -099, -102, -114 to the R16 list ("awaits the operator", F-01); move NUM-100 to the appendix as historical
  (superseded by the head's archive, S14-lead.md:31). Caution for whoever moves R16 lines by grep: G6 / Pe's tests are ALSO named
  C1-C4 (e.g. LAW1-278 "A2, B1, C1 and C3", Pe-RETURN.md:13) — those are built lines and stay in E-04 / E-07.

### F-11 [NUM / LAW 1] a verifier's whole "for stage E" block reached the work-list only as an UNVER line, in no area
- WRONG: D2p-v2-RETURN.md's stage-E block is UNVER-151 ("Unverified: paper print; NUMBERS and LAW 1 for stage E are all of the
  verifier's lines above"), category UNVER, area none. Its numbers appear in no NUM / LAW1 entry (the find over raw srcs gives
  only RB:174-176 for this file).
- EVIDENCE: D2p-v2-RETURN.md:33 "UNVERIFIED: paper print. NUMBERS / LAW 1 for stage E: all of the above." — "the above" is
  :12-20: "3795 bars match `x0` / `progress_x` / `x1` ... The 3515 bars the layout does not shade show no tone"; "the progress box
  is 10 × 5, left 6 in the tone, no mark. The DS glyph ... centred within 0.18 pt"; "345 lanes have edge colour == chip colour";
  "LAW 1: clean"; "Lowest inside-text contrast: 4.85"; "Reveal under scaleX: 54 checks, 0 problems".
- FIX: add one NUM entry (E-02) and one LAW1 entry (E-08) with src D2p-v2-RETURN.md:12-20,:33, status "open — verified in-group";
  keep UNVER-151 for "paper print" only. The builder's own list (NUM-298, LAW1-116) covers the seam, so the loss is the verifier's
  witness counts (an oracle the stage E verifier can reuse), not the seam itself.

### F-12 [nit, areas] misfiled open lines (the work-list itself says a verifier should move them; listed so they are moved)
- NUM-447 (headline counts, Pb-v2-RETURN.md:4) in E-10 "the record" -> E-05; LAW1-291 (the marking's size "MARKING_PT 8.0",
  CUI-v2b-RETURN.md:27) in E-03 "the deck's cut" -> E-07; LAW1-166 (A4 sheet spills at the 120-char name cap, Pj-v1-RETURN.md:18,
  "per sheet marking 1 (not 2)") in E-09 "server doors" -> E-07; NUM-314 (legend box moveto x + 0.83335; LONG k 2276 / 0.999561,
  D2c-fix-r2v-RETURN.md:30) in E-03 -> E-01/E-02; LAW1-272 (F-07) in E-13 -> E-07.

### F-13 [nit, dedupe] two merges dropped a name from one side (no number merge found wrong)
- STAGEF-111: RD:202 (D2e-fix-v1-r1-RETURN.md:25) lists "hygiene" among the files not re-run; the canonical text (RD:213) drops it.
- UNVER-125: RC:165 (Px-v1-RETURN.md:18) "PowerPoint and browsers not verified"; canonical "PowerPoint not verified" drops
  "browsers". R16-038 drops D6:123's condition "(every NUMBERS line of LEAD-RULINGS-A176 included)" (session10/NEXT-LEAD-PROMPT
  .md:34). FIX: union the wording. Checked 30 merged entries (10 whose raw number sets differ + 20 sampled): no merge joined two
  different numbers; the 10 number-set differences are restatements (e.g. BACKLOG-344 "about 1 h" x2, RECORD-124 three wordings).

### F-14 [nit, stale premise] open NUM lines still say "until the operator answers" for questions answered on 2026-12-06
- NUM-171 (PLAN-R.md:160) "L-3: PROGRESS_LEGEND default until operator answers question 1"; NUM-175 (PLAN-R.md:179) and NUM-252
  (LEAD-RULINGS-A176.md:49) "L-14 ... operator asked". EVIDENCE: LEAD-RULINGS-A176.md:56 "Q1 the key: 'Through the Stop date
  (Recommended)' → `PROGRESS_LEGEND = "Shaded: work done through the Stop date"` (L-3 settled)"; :58 "Q3 POLARIS² daylight: 'Darker
  shade (Recommended)' → THE TONE RULE as written (L-14 settled)". FIX: keep the three as NUM checks of the built words / tones, with
  the note "settled by the operator, A176:56 / :58".

### F-15 [RECORD] six questions the operator or the lead ANSWERED stand OPEN in the RECORD list
- WRONG: RECORD-065 (PLAN-R.md:196, question 1: the key's words + optional UID 6997 screenshot), RECORD-066 (:200, question 2: one
  slide at a time), RECORD-067 (:202, question 3: daylight darker), RECORD-070 (session9/NEXT-LEAD-PROMPT.md:19, "Ask the operator
  in one question box"), RECORD-075 (LEAD-RULINGS-A176.md:59, the operator's answer itself, filed as an open record), RECORD-076
  (G3-CRITIC-RETURN.md:3, Q-Px1 "unanswered at the time of the critic") are all OPEN.
- EVIDENCE: session10/S10-lead.md:19-21: "~03:20Z THE OPERATOR ANSWERED (question box): key 'Through the Stop date (Recommended)';
  slides 'One at a time, arrows (Recommended)'; daylight 'Darker shade (Recommended)'; the screenshot question, in their words:
  **'round it to whole days for now.'**"; LEAD-RULINGS-A176.md:56 "(L-3 settled)", :58 "(L-14 settled)"; LEAD-RULINGS-A177.md:171
  "## R-21 (Q-Px1 ...) — DROP THE CLAUSE FOR A SCHEDULE'S DECK ONLY." (RECORD-074, the same L-3 answer, IS closed — the work-list
  is inconsistent with itself.)
- FIX: close RECORD-065/-066/-067/-070 by S10-lead.md:19-21; RECORD-075 is an answer, not a question (close; its follow-up is Q14);
  RECORD-076 closed by LEAD-RULINGS-A177.md:171 (R-21). Same treatment for NUM-171 / -175 / -252's wording (F-14).

## Task (1) — the 21 coverage-uncovered marker lines, read in their files
| reader / src | verdict |
|---|---|
| D5 S14-lead.md:5 "no NUMBERS / LAW 1 BUILD work; stage E (Fable) after" | NOT an item (the session card; ATTACK-372 carries stage E's scope) |
| D5 S14-lead.md:47 "Hand-off ... for the stage E lead" | NOT an item (process). NOTE :54-60 (Pj-guard-v C1 FAIL: non-Chromium deck print = notice only, no marking) has no raw item of its own, but it is closed in words by :64-67 R-70 and :93 "DECK PASS (T2 ... 32/32 ONE clean sheet)"; R-72 item 4 is BACKLOG-374/-378 |
| D6 S10-lead.md:16 "L-3 / L-14 built at default, the operator asked; L-13 stage F" | covered (STAGEF-066/-057; RECORD-074) — but see F-14/F-15: the "operator asked" premise is answered at :19-21 |
| D7 REST-OF-C-PLAN.md:1 "(ruling 16 aside)" | covered by R16-027 (:174) |
| D8 STAGE-C-PLAN.md:58 C3 row, :59 C4 row | ITEM (R16): the definitions of C3 ("exact or refused by row, SHOWN only where the two candidate rules agree; held to the converter's stored figure in its own unit") and C4 ("the mapping's fourth key, the item's figure, the document's basis, the action's refusals") are in no entry; R16-023 names the ids only. Add to R16 "awaits the operator" with F-01 |
| D8 STAGE-C-PLAN.md:236 "without it ruling 16's figure stood nowhere on a no-script page" | NOT a new item (the no-script tables rule is built for the other columns; the ruling-16 half goes with F-01) |
| D8 attack-law2.md:33 SKC2-01 header | covered by R16-008 / NUM-052 / BACKLOG-024 (all superseded; restore per F-01) |
| RB D2p-v2-RETURN.md:16 "LAW 1: clean" | ITEM missed — F-11 (:33 makes :12-20 stage-E lines) |
| RB D2p-v2-r1-RETURN.md:21 "LAW 1 clean" | NOT an item (in-group verifier evidence; no "for stage E" in that file: :37 "UNVERIFIED: paper print") |
| RE D2e-v1-r2-RETURN.md:6 "LENS A — NUMBERS / LAW 1 (my own probes on the BUILD)", :9 LAW 1 | NOT an item (in-group verification of D2e's own lines, which are NUM-481 / LAW1-253 etc.); useful as the E-06/E-08 verifier's oracle: :10 "Task 007 2/7 = 0.285714, Task 021 ... 2/8 = 0.25" |
| RE D2e-v2-r2-RETURN.md:9 "LAW 1 bytes: no form of the sentinel" | covered by LAW1-240 (:54) |
| RF Pj-v2-r2-RETURN.md:22, PjAB-RETURN.md:17 | NOT items (verifier evidence; Pj's L-lines are LAW1-191..-199, -219, -222) |
| RH Pe-v1-RETURN.md:39 D3 TEXT | covered by LAW1-283 / LAW1-282 (fixed by Pe-fix-v1) |
| RH Pe-v2-RETURN.md:21 "One LAW 1 property survives in no module (D1)" | covered by LAW1-295 (:40, K1Z) |
| RH CUI-v2b-RETURN.md:1, :6 | headers; the file's items are RH:98-107 (LAW1-291 etc.) — covered |
| RH FF-v1-RETURN.md:7, FF-v2-RETURN.md:1 | headers; covered by LAW1-280 / -290 / -296 |
So: 2 real misses (D8 C3/C4 definitions -> R16; RB D2p-v2 stage-E block -> F-11); the rest are headers, process lines or in-group
verifier evidence.

## Task (2) — 24 RETURN files (every 7th of the 178 session 10-13 RETURN paths in assign/R*.txt; list: scratchpad/atkc/pick24.txt)
Read whole: D2a-v2-A, P0-verifier (s10); CI-v, D2b-r2v-r1, D2c-fix-r2v, D2p-builder, D2p-v2-r2, G3-CRITIC, ORC-A, Pa-v1-r1,
Px-v1-r2 (s11); ATK-D2e, D2e-brief, D2e-v1-r2, Pb, Pj, Pj-v1, PjAB (s12); Pe-fix-v1, Pe-v2-r1 (s13). Four picked files —
Pq-fix-v1, Ps-fix-v1-r1, Ps-v2-r1, PsX2-v-r2 — were checked through their raw items only, not read line by line (UNVERIFIED for
those four). Result for the 20 read: every NUMBERS / LAW 1 / UNVERIFIED / findings line reached an entry, EXCEPT D2p-v2's stage-E block
(F-11). Fidelity faults found on the way: LAW1-161 (F-03), LAW1-166 misfile (F-12), BACKLOG-241/-245 (F-08), Q15 (F-09), ZF09-028
(F-05). Session 13 is thin in an every-7th pick (2 files); Pe-v1 / Pe-v2 / CUI-v2b / FF-v1 / FF-v2 were checked via task (1).
Pe-fix-v1 and Pe-v2-r1: every line reached an entry (LAW1-276/-279/-282, LAW1-300, NUM-529, LAW1-297, BACKLOG-352/-358).

## Task (3) — closed / superseded entries checked (36 distinct, plus the 67-entry S7-lead:133 batch)
NUM / LAW1 / ZF09 / SLACK (all 18 not in the S7 batch): wrong — LAW1-252, LAW1-260, NUM-476, ZF09-031 (F-04), ZF09-028 (F-05);
citation only — ZF09-010 (F-06), NUM-373 (F-06); acceptable — NUM-124 (replaced by L-1/L-15; the cited S8-lead.md:408 is the
operator's earlier "match MS Project", the words that settle it are LEAD-RULINGS-A176 L-15 — re-cite), NUM-245, NUM-251, NUM-374
(R-20 :163 "bounds unchanged", kept open as NUM-378), SLACK-002, SLACK-019, SLACK-023, SLACK-024 (superseded by "SEEN on the real
pair (UNVERIFIED all session)" — right only because the SLACK list keeps the rightness open), SLACK-032, SLACK-036, ZF09-009 (the
risk-is-not-a-milestone detail survives as NUM-182 / NUM-219). Others: BACKLOG-218/-219/-221/-241/-245 (241/245 wrong, F-08);
14 sampled at random (ATTACK-050, -091, -127, -154, -209, BACKLOG-079, -099, -113, -198, -223, -262, RECORD-051, UNVER-063, -234):
each closing passage does close it in words. The S7-lead.md:133 batch of 67: wrong as a class (F-01).

## Task (5) — the three passages
- session14/NEXT-LEAD-PROMPT.md (read whole, 70 lines): every STAGE E / RECORD / STAGE F item is in the work-list (LAW1-320,
  BACKLOG-374/-375/-377, BACKLOG-364, RECORD-165 / Q11, UNVER-310/-311, BACKLOG-376 / -369 / -344, Q1-Q10, Q18, STAGEF-134 / -133).
- session13/NEXT-LEAD-PROMPT.md (read whole, 58 lines): same set; its :21-22 "#756 fixed the no-slide middle sheets" was NOT
  applied to the open no-slide LAW 1 lines (F-07).
- LEAD-RULINGS-A178.md:140-212 (read whole): R-48 (ATTACK-363), R-50's RECORD (NUM-470 / Q6), R-52 1-9 (LAW1-252 F-04,
  ATTACK-231, NUM-489, STAGEF-087, Q5), R-53 (BACKLOG-322 / -328, ATTACK-364), R-54 (ATTACK-365), R-55 (BACKLOG-329, STAGEF-124;
  Q15 contradicts it, F-09), R-56 (BACKLOG-330, UNVER-283, LAW1-272, RECORD-153 — stale, F-07; BACKLOG-241/-245, F-08). STAGE-E-G5
  (R-52 item 5): 12 of 13 N and 15 of 17 L lines open before F-04; all 30 after it.

## What this attack could not do (UNVERIFIED)
- Four of the 24 picked RETURN files (Pq-fix-v1, Ps-fix-v1-r1, Ps-v2-r1, PsX2-v-r2) were not read line by line.
- Pointer existence (step 4 of the synth brief) was not re-checked beyond the ruling-16 grep in F-10.
- Whether O3 / O5 were in fact never put to the operator rests on R-74's reading of NEXT-SESSION.md:249 plus RECORD-028's note
  "Later 'the operator answered the six questions' (23:38Z) but this file does not say these were O1-O6" — the lead has ruled
  (R-74), so F-01 follows the ruling; the 23:38Z passage itself was not read by this attacker.
