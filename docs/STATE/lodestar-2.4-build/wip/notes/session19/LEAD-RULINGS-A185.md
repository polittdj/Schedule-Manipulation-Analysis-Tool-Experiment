# LEAD-RULINGS-A185 — session 19 (lead A185, Opus 5.5, effort high, Ultracode on), 2026-12-17 UTC. Wins over every brief of this session.
(R-1 … R-174 stand except where this says otherwise. Times are UTC, from `date -u`.)

## R-175 (12:41Z) — session 19's ground, measured
- `get_session`: model claude-opus-5-5, effort high, ultracode ON, context max 1,000,000 (autocompact threshold 901,600).
  rate_limit_info was NOT in the answer (the card's 12:24Z read said seven_day "allowed"): no warning seen.
- THE REPO IS PUBLIC AGAIN (API 12:41Z: private false, visibility public) — the card's 12:31Z "private true" is superseded; the
  operator acted. The lead re-ran the two refused runs (CI #2261 run 50053296784, installer-smoke #970 run 50053303223,
  rerun-failed-jobs): runners were assigned and jobs RAN (billing no longer refuses).
- New container: deps installed editable from #738's tree (/home/user/b738), playwright 1.63.0 (chromium 158.0.8127.88),
  Python 3.10.20 (uv). ba09ff5 (the old local name of #738's code) does not exist in this clone; #738's code == 35bb85e and
  P-B.patch applies clean to it (16 files): T = $B/wt/PB = 35bb85e + P-B.patch.

## R-176 (12:55Z) — CI #2261 (re-run) RED at test 3.11 / 3.13 "Types (mypy, strict)": UPSTREAM DRIFT, mypy 2.5.0. FIXED on #738
- CI installed mypy 2.5.0 (pyproject: "mypy>=2,<3"; CI #2258 on 12-12 ran an older 2.x, green on the SAME code). Error:
  `reports/onepager_compare.py:2541: Incompatible types in assignment (… tuple[tuple[float, float] | Any, ...] … variable has
  type "tuple[tuple[float, float]] | tuple[()]")`. REPRODUCED in an isolated venv (mypy 2.5.0: "Found 1 error"); mypy 2.3.1:
  "Success". MAIN carries the same line (onepager_compare.py:2031 on ad6bfebe), so any new PR to main is red the same way.
- FIX (type only, no behaviour change): `tags: tuple[tuple[float, float], ...] = (…)` on the line that first binds `tags`.
  After: mypy 2.5.0 and 2.3.1 "Success: no issues found in 195 source files"; ruff check / format clean (whole tree);
  `pytest tests/reports -k compare` 393 passed. The archive carries the module, so LODESTAR.pyz rebuilt (--check current) and
  the wheel + nine installers rebuilt (version unchanged, 1.0.319, as lane RS did on #738); test_installers + test_lodestar_pyz
  111 passed; test_lodestar_py310 11 passed.
- NOT pinning mypy below 2.5: the new check is real strictness; the floor policy (pyproject's comment) raises, it does not cap.
- MAIN: not hot-fixed from this session (no PR to main is pending; POLARIS is paused; #738 carries the fix into main when it
  merges, and a separate main PR would take an ADR number ahead of 2.5.0's). The operator is asked (default NO).

## R-177 (12:58Z) — lane R: R1 + R2 RULED and launched now; R3 + R4 wait for DD (with DD's rulings)
- Read by the lead: DESIGN-R-v2 §0, §9, §10, §11 (the rest is the builder's). MEASURED by the lead: R-proto-v2.patch (all of R1-R4)
  `git apply --check` CLEAN on f197e16 + P-B.patch (offsets only) — so R1 + R2 are disjoint from lane P on the current tree.
- RULED (R1 + R2's questions; the designer's defaults, each attacked by R-A and re-measured by R-F): Q1 YES (a non-UTF-8 DECLARATION
  is refused even over all-ASCII bytes — fidelity first: a refusal by name beats a possible misreading; cost: such a file, which
  reads right today, is refused; 0 of 42 tracked files declare it); Q2 YES (`UTF8` refused); Q5 YES for R1 + R2's words (default
  words, the operator's at close-out); Q7 BACKLOG; Q14 BACKLOG (pdf_read's 32 MiB cap unchanged); Q15 YES (width + grid bounds);
  Q11 YES (R1 + R2 now, one builder; R3 + R4 after DD's carry-in).
- ROUTING (ADR-0564): builder R12-B Opus high; first verifier R12-V1 FABLE high (strongest available — met); a NUMBERS / LAW 2
  stage, so a second verifier (Fable high) after the fix loop. Brief: $B/lanes/R12-BUILD.md; tree $B/wt/R12 = f197e16.
- Run beside lane P's fix round (4 CPUs): agents keep their runs serial; a browser timeout is re-run alone once.

## R-178 (13:16Z) — THE OPERATOR's answers (typed ~13:05Z) to the lead's six questions (DD §11 Q1-Q3, Q5; R Q8; a main hotfix)
- Verbatim: "1. Yes  2. Yes - but leave the ability for the user to adjust it.  3. The current status date should never be
  earlier than the priors but if it is then alert the user.  4. I don't understand your question. Go with YES for now but we may
  end up changing this later.  5. YES  6. Do whatever the best practice would tell you to do in a situation like this."
- So: DD A7 = the CURRENT slot's status date (Swap moves it). DD A8 = today's date when a file has none — AND the user can always
  adjust: DD-v3 §0 (2) keeps the analyst's TYPED date first, so the builder must keep that door open and the verifier must prove a
  typed date wins over both the status date and the clock on both pages (a witness, not a reading). DD Q3 = keep the reversed-roles
  alert (L5 / W6). DD Q5 (the F-1 words) = YES PROVISIONALLY: the operator did not understand the question — the words stay
  "default words, the operator's to change", and stage F's hand-off re-asks it in plainer words with a screenshot. R Q8 = YES
  (N3's class fixed in the POLARIS-shared modules while POLARIS is paused; the ADR names the POLARIS behaviour change).
  DD §11 Q4 (the slide's words) was not asked: its default (no change to the slide) stands.
- Q6 (main): best practice = fix the defect where it lives, in its own PR from main (a red main blocks any emergency hotfix, a
  LAW 1 one included; ADR-0564: rule / process changes travel in their own PR). R-179.

## R-179 (13:16Z) — PR #760 to main (draft): the mypy fix + a REAL guard defect the lead's own rebuild exposed; #738's installers carry a graft pin
- THE LEAD'S DEFECT, measured: #738's f197e16 rebuilt the nine installers in the worktree /home/user/b738 and they pin MPXJ to
  9d5541af… (this shallow clone's graft boundary) instead of 163d1942… (grep of install-tier1.sh: 35bb85e's 163d1942 x2, f197e16's
  9d5541af x2). test_installers passed (111). MECHANISM: build_installers.py and its guard test read `shallow` under
  `git rev-parse --git-dir` = .git/worktrees/b738 in a worktree (no shallow file there). PROVED: unfixed test 3 passed / fixed test
  RED by name in b738; unfixed tool resolved 9d5541af / fixed tool refused. 9d5541af's tools/mpxj tree == 163d1942's (diff empty),
  so the bytes the installers fetch are the same — the pin is an attribution artifact, not a wrong file. Not hot-fixed on #738:
  regenerated (SF_MPXJ_REF=163d1942…) at #738's merge of main after #760 lands (the installers conflict there anyway).
- PR #760 (claude/sleepy-gates-hizd3z from ad6bfebe, 778e5026): the same onepager_compare hunk as f197e16, `--git-common-dir` in
  the tool and its test, v1.0.320 (wheel, installers with SF_MPXJ_REF, pyz), HANDOFF moved to the archive and replaced, SESSION-LOG,
  LESSONS Part VIII entry, NEXT-SESSION-PROMPT's version line (test_a0923_doc_014 went red on it first — fixed). No ADR. Local gate
  green (551 + 111 + 10). Merge: the lead, after CI green and an independent review (ADR-0564).

## R-180 (13:58Z) — the JOINT ATTACK of DD-v3 + lane R R3/R4 (DDR-A, Opus high, wf_427a64c2-10e): RULED; DD's build launched
- Read by the lead: DDR-A's return (summary, rulings table, F1-F10); document $B/dd/ATTACK-DDR.md. Verdicts: the apply order
  P -> R1+R2 -> DD (-3 on one palette hunk) -> R3+R4 (two hunks resolved by keeping both edits; patch saved) SURVIVED; the F-8 / A-2
  conflict: DD alone 35 + 40 route 500s and /api/today 500 at 9999-03-01 (NOT 9999-12-31: too far from the data to widen the axis —
  witnesses use a near-edge date); DD + R3 + R4 + Q10b: 0 HTTP 500, refused by name, echoed False. Typed-wins SURVIVED (34 checks).
- RULED (DDR-A's recommendations, each with its printed line): DD-v3 §10 Q1 … Q11 YES as written (Q8 accepted as the typed-date
  geometry — re-measured on pristine f197e16 with the date typed — with the census clock PINNED). R-v2 §10 Q3 YES, Q4 YES, Q6 YES,
  Q9 YES, Q10 YES, Q10b YES AND R4 ADDS the record-key half (F2: m_noQ10b = 40 route 500s; the bound after `_iso` in
  schedule_from_record -> 0, session untouched), Q12 NO, Q13 no change, Q16 YES.
- F1 PRODUCT (the operator's R-178 answer 3 is unconditional): a typed data date HIDES the reversed-roles alert on DD-v3
  (`st.onepager_today is None` guard) -> DD's builder drops it (words without the "data date follows" clause), witness + mutant.
- F3 TEETH (R-178 answer 2): a DIRECT typed-wins witness (MT2 survives all but W9 / T7p). F4 NUMBERS: the census instrument was
  lost (DD-F2's container) and its K list depends on the clock -> commit it (*.py.txt), pin the clock, define "shaded" (DDR-A
  counts 10,375 vs DD-F2's 8,688: different instruments). F5 TEXT: two more false sentences. F6: no alert after a restore (L1) —
  accept and DISCLOSE. F7 / F9 / F10 notes. F8 (the way back to the clock is typing today's date): NOTE; README says it; a possible
  operator question at stage F.
- DD routing (ADR-0564; NUMBERS + LAW 1): builder DD-B Opus high; first verifier DD-V1 FABLE high; a second verifier after the fix
  loop. Brief $B/lanes/DD-BUILD.md; tree $B/wt/DD = f197e16. DDR-A's probes saved to $B/dd/instr/ (committed under session19/dd-instr
  as *.py.txt with this ruling).

## R-181 (14:08Z) — lane P loop 1 DONE (P-FIX1 Sonnet, P-RV1 Opus): TEETH-A RULED (witness it), TEXT-A fix, NOTE-B a named limit
- P-FIX1: TEETH-1 (24 hostile-display witnesses; vForceLayer / vForceId RED BY NAME; vForcePlain shown equivalent on DISPLAY only),
  TEETH-2 (W7 Unclassified deck + launch; vFrameAlwaysCui red by name), CI-1 (browser job JDK step = the test job's words; the 5
  ci.yml readers green), TEXT-1..3 (README Print bullet = OPERATOR'S WORDS TO CHANGE). No assert deleted / changed; no src code /
  CSS / JS line. Diff vs f197e16 + P-B.patch: 6 files (P-RV1 measured).
- P-RV1 (Opus): TEETH-A — vForcePlain is NOT equivalent: the plain copy holds the guard's ONLY `position:static!important`; under
  `body>*{position:absolute!important;top:-300in!important}` (and fixed / (0,2,1) twins) vForcePlain and vPos print ONE BLANK
  UNMARKED sheet on 12 of 12 rows, T prints marked, and both survive the 65 tests. RULED: NOT dismissed as unreachable — the display
  shapes are equally unreachable today and were witnessed as LAW 1 teeth against a future page rule (R-70's class); consistency
  demands the position force is too. Witness it (tests only). TEXT-A: a comment's specificity (0,0,2) -> (0,0,1). NOTE-B: a
  higher-specificity `visibility:hidden!important` page rule blanks the guard on T (and on POLARIS): a NAMED LIMIT for the ADR, not
  built. NOTE-A settles TEXT-1: in the real dialog the title box's selection comes BACK after print (the README sentence is true).
- ROUTING: P-FIX2 Sonnet -> P-RV2 Opus high -> P-V2 Fable high (brief: $B/lanes/P-FIX.md LOOP 2).

## R-182 (15:07Z) — lane P loop 2 DONE (TEETH-A witnessed: vForcePlain / vPos red by name on 12); PRODUCT-1 (latent LAW 1) RULED: BUILD
- P-FIX2 (Sonnet): 18 position witnesses, 83 tests green; vForcePlain / vPos RED BY NAME (12 behavioural each); earlier mutants still
  red; TEXT-A fixed; NOTE-B named in a comment. Only the guard test module changed (66 added, 4 comment / docstring lines removed,
  no assert). P-RV2 (Opus, its own mutator) confirmed; NOTE-2: P-FIX2's reworded docstring is TRUE — kept.
- P-RV2 PRODUCT-1: `body *{display:none!important}` / `body *{position:absolute!important;top:-300in!important}` ((0,0,1), R-70's
  class) print ONE BLANK UNMARKED guard sheet on LODESTAR's T (deck with / without @layer, launch); POLARIS holds the display half
  (its bars + notice are body children). Latent (no current page rule reaches it). RULED: BUILD (lane P's own CSS), not disclose —
  a LAW 1 guard weaker than its POLARIS twin on a shape of the class it already witnesses is the defect R-70 exists for. Routing:
  P-FIX3 OPUS high (a CSS behaviour change in a LAW 1 guard is not a Sonnet text / test fix), P-RV3 Opus high, then P-V2 FABLE.
  Brief: $B/lanes/P-FIX.md LOOP 3.
- POLARIS BACKLOG (not lane P; POLARIS paused, R-142): P-RV2 NOTE-1 — POLARIS's print guard has NO position force:
  `body>*{position:absolute!important;top:-300in!important}` blanks /help and /launch's guard sheet (its own _judge: no bars, no
  notice). Latent. Carried to the POLARIS item after 2.5.0 (R-142 / R-156 / R-157) and to stage F's hand-off.

## R-183 (16:13Z) — PR #760 MERGED (the operator: "Merge 760 when green", ~15:44Z); main merged into #738; the graft pin on #738 GONE
- #760: CI run 50076581197 on cefb3b85 — macOS lodestar-3.10 CANCELLED by GitHub ("The job was not acquired by Runner of type hosted
  even after multiple attempts" / macOS arm64 capacity); ONE re-run (rerun-failed-jobs) -> success 16:04:12Z; latest check-runs 12 of
  12 success; mergeable clean; base = main's tip ad6bfebe. Independent review (Opus, read-only, own scratch clones): APPROVE-TO-MERGE;
  its SHOULD (no CI test could catch a revert of --git-common-dir) FIXED before merge with a worktree test proved red on the reverted
  tool. Marked ready, SQUASH-MERGED by the lead -> main = 16368b22 (v1.0.320). Session branch restarted with --prune.
- #738 merges main (a merge commit, R-104 / ADR-0564): conflicts only in the nine installers, LODESTAR.pyz and LESSONS-LEARNED
  (Part VIII: main's 2026-12-17 entry above #738's three 2026-12-12 entries, newest first). The lead's slip corrected in the
  merge: the 12-17 entry's title said "Green on Friday" — 2026-12-12 was a SATURDAY (python datetime) -> "Green on 2026-12-12,
  red on 2026-12-17". Regenerated from the merged tree: LODESTAR.pyz (1,952,514 B, 59 members), wheel 1.0.320, nine installers with
  SF_MPXJ_REF=163d1942… — 18 of 18 pins 163d1942, 0 of 9d5541af (R-179's graft pin GONE). Gate on the merge: ruff clean, format
  2,506, mypy 195 clean under 2.3.1 AND 2.5.0, bandit 0, installers + pyz + state docs + doc audit 118 passed / 16 xfailed,
  py310 11 passed. Lanes P / R12 / DD build on f197e16 worktrees: their carry-ins re-apply on this head (no src overlap with #760).

## R-184 (16:14Z) — lane R R1 + R2 BUILT (R12-B Opus) and FIRST-VERIFIED (R12-V1 FABLE — ADR-0564 met): 0 PRODUCT; T1-T3, X1-X5 RULED
- R12-B: 18 premises survived on pristine (3.13 + 3.10); witnesses red -> green (encoding 13f -> 23p; bounds 18f -> 22p; restore_api
  W15 4f -> 20p; py310 deep doors 6f -> 23p on a rebuilt copy); E8 / D / H mutants red by name; census identical; mypy 2.3.1 + 2.5.0
  clean; 201 non-browser files 6,072 passed (reds: 9 lockstep = REBUILD NEEDED, 2 pdfdetach = this machine's, red on pristine too);
  29 browser files 1,007 passed. Test file moved to tests/lodestar/ (bare-name imports) — accepted.
- R12-V1 (Fable): diff only §9's R1 / R2 functions; 3.10 == 3.11 == 3.12 == 3.13 digests; A-1 linear re-measured (8x size -> 4.4-13x
  time, 8 MiB worst 2.35 s / 3.28 s), fuzz 6,000 docs 0 disagreements; LAW 1 held (fixed words, session untouched); census 103 files
  READ 72 / REFUSED 31 identical (72 not 71: a fixture with a late <Project> the old rule missed — the conclusion stands).
- RULED: FIX T1 (W16b's two separating ids; H9 / H10), T2 (risk register width + grid; H11 / H12), T3 (a population case over every
  non-UTF-8 codec alias; E13), N4 (pin RESTORE_COLUMNS x 1,048,576 < MAX_PADDED_CELLS), X1-X5 texts — tests + text only, Sonnet
  fixer, Opus re-verify (X1 is a src docstring), then the FABLE second verifier (NUMBERS / LAW 2 stage).
- ACCEPTED AND DISCLOSED (ADR, stage F): N3 — the 20,000,000-cell budget is per row set; a Compare record carries three, so a crafted
  record can hold the one lock ~3 x the 22.7 s Q15 was ruled on (memory does not add). A total budget would over-refuse the program's
  own maximal Compare export (6 + 6 + 8 columns x 1,048,576 = 20.97 M). N2 (PowerPoint door: a 60 MiB alt text 0.66 s -> 13.74 s,
  bounded by pptx_read's 64 MiB budget) joins Q14's backlog. N5 (a 3,000-deep alt text now restores 3 of 4 items with no word —
  pre-existing toast gap) -> stage E backlog. N8: 3.10.0-3.10.6's int-digit difference UNVERIFIED (both refuse).

## R-185 (16:38Z) — lane R R1 + R2 loop 1 DONE (R12-FIX1 Sonnet, R12-RV1 Opus); F1 PRODUCT (pre-existing) + N3 RULED: BUILD in this lane
- R12-FIX1: T1 / T2 / T3 (606 codec names on 3.13) / N4 pin / X1-X5 — tests + text only; every new check red on its mutant by name;
  no assert removed (14->17, 30->33, 315->315). R12-RV1 (its own mutator incl. MAC-ROMAN / KOI8-R / utf-8-sig / CP65001 variants)
  confirmed; X2's 3.10 / 3.11 figures vary 993-995 with stack depth (N1: "about 1,000" true).
- F1 PRODUCT (pre-existing, R-110 H1 / A-3's class through a third carrier): `xlsx_read._row_number` bounds only an explicit `r=`;
  rows without `r=` count past 1,048,576 — the program's own export with its last restore row moved past 1,048,600 empty rows
  RESTORES (200) while the same record via PowerPoint is refused by name; the export then writes past Excel's last row (13.7 MB,
  10.1 s, 1.1 GB peak). Same on f197e16. It refutes R12-V1 N4's premise (F2: the N4 pin's docstring overclaims). RULED: BUILD —
  the implicit row number bounded like the explicit one; N4's arithmetic then holds and its docstring says exactly that.
- N3 (refusal words echo the file's text: "unreadable row number r='…'" reaches the restore toast): RULED: BUILD with F1 (same
  module; the repo's rule "a refusal's words are fixed, never the input echoed").
- ROUTING: R12-FIX2 OPUS high (src behaviour), R12-RV2 Opus high (runs ALL committed .xlsx through restore: none newly refused),
  then the FABLE second verifier R12-V2.

## R-186 (20:49Z) — PLAN MODE (~17:47Z-20:47Z) and THE OPERATOR's ORDER: finish LODESTAR 2.5.0, a compass icon, their test, THEN merge; the POLARIS CP audit waits for "GO"
- Plan mode came on at ~17:47Z (the operator's CP-audit request) and bound EVERY running agent: R12-RV2, DD-V1 and P-V2 went
  read-only mid-campaign (their unfinished steps are in session19/lane-notes/*-planmode.md). Their measured results:
  P-V2 (FABLE second verifier, lane P final tree): 0 PRODUCT; TEETH-CI (lane P's two browser modules run only in CI's `browser`
  job, not in `check`'s needs — ADR-0568 / R-104's hole for POLARIS, open for lane P), TEETH-2 (no witness that the guard block is
  print-only), TEXT-1, TEXT-2, TEXT-B; NOTES 1-6; owed reruns (jobs2.txt). DD-V1 (FABLE first verifier): 0 PRODUCT; NUMBERS held
  (independent StatusDate oracle 72/72; R-178 probe 108/108; LAW 1 differential byte-identical); 8 TEETH (V4 first). R12-RV2
  (Opus): loop 2 holds, 0 PRODUCT / TEETH; X1 TEXT (refusal words). Not yet ruled finding by finding: the next lead step.
- THE OPERATOR's CP-AUDIT REQUEST (verify a Claude Duet audit of POLARIS; plan fixes; a CP Comparative Analysis report like their
  docx) was VERIFIED read-only (wf_4f6b3b5c-fbc: 4 Fable + 1 Opus verifiers + a Fable critic). Record: session19/CP-AUDIT/
  (PLAN-APPROVED.md = the approved plan with the verdict table; verifiers/*.md; REPORT-SPEC.md; the audit, its test and patch as
  .txt; the workflow result). The operator's answers: report = a new POLARIS page + Word + Excel; figures renumbered in reading
  order; SSI exports optional (may be removed later); F1's path numbers change only once proven vs SSI.
- THE OPERATOR's ORDER (rejecting the first plan, ~20:35Z): "make sure that we have finished with the new version of Lodestar and
  that the new program is downloaded to my computer, a new unique Icon [on] my desktop, that is NOT a star ... Only then and only
  after I say "GO" do you begin to implement this plan and we will begin it in a new session." Then: icon = "A nautical compass";
  merge timing = "After my test passes". RULED: the approved plan (Part A) is the lead's order of work: finish the three lanes,
  carry P -> R1+R2 -> DD -> R3+R4, the compass icon (an INSTRUMENT, not a multi-point rose — a rose reads as a star; the operator
  sees a PNG preview first), stage E / F, deliver the build with PowerShell steps (R-165), their test, THEN merge. POLARIS work
  (the CP audit) does not start until they type "GO", in a new session.
- The three lanes' uncommitted builds saved as session19/wip/{PB,R12,DD}-build-on-f197e16.patch (a lost container loses nothing).

## R-187 (20:51Z) — the cut-short findings RULED; ROUND 2 launched (wf_67bbbd87-b5b): P loop 4, DD fix + Fable 2nd verifier, R1+R2 fix + Fable 2nd verifier, the COMPASS ICON
- CI: main 16368b22 12/12 (macOS on its one re-run); #738 8771201d (main merged) 12/12.
- Lane P (P-V2 Fable): FIX TEETH-CI (both lane P browser modules into ci.yml's print-marking job; the PASSED floor = the measured
  total in ci.yml AND test_print_marking_ci_wiring.py MIN_PASSED), TEETH-2 (print-only witness, behaviour reds), TEXT-1/2/B, and
  P-V2's owed reruns. Sonnet fixer, Opus re-verify (lane P's Fable second verifier is DONE: 0 PRODUCT).
- DD (DD-V1 Fable): FIX its 8 TEETH (V4 first: a Compare EXPORT draws CURRENT's status date) + TEXT + V3 / V2b; Sonnet (tests
  only; STOP on src), Opus re-verify, then DD-V2 FABLE (second verifier, NUMBERS + LAW 1).
- R1 + R2 (R12-RV2): X1 refusal words (src text: Opus), R12-RV2's unrun battery; then R12-V2 FABLE (NUMBERS second verifier).
- ICON (the operator's "A nautical compass", R-186): a compass INSTRUMENT, not a rose; new icon file names (cache); the
  shortcut-replacement premise proven first; previews for the operator BEFORE it ships. Builder Opus, verifier Opus.
- Brief: session19/lane-notes/S19-ROUND2.md. Trees: $B/wt/PB, $B/wt/DD, $B/wt/R12 (f197e16 + builds), $B/wt/ICON (8771201d).
