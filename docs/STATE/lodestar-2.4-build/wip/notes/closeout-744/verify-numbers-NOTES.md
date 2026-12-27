# verify-numbers NOTES (read-only on the repository)

Started: 2026-12-04 03:07:48Z (read with `date -u`).
Task: re-derive N01..N16 of /tmp/claude-0/s/490878426883/scratchpad/wf2/result_3.json independently.
Repo HEAD at start: 2067c99198d3f576f6676abcf9ef7e4f649ee9e1; origin/main 2fe499555fe552c38398aa3250418d968b05a003.

## Log
- 03:08Z (clock): L1 re-read with git: `git log 2fe49955..HEAD` = 5 commits 5038c56d 22:41:02Z, a9ff8845 22:52:29Z, b09bcf17 23:55:12Z, 0e2dd346 00:59:13Z, 2067c991 02:13:54Z.
  `git diff --name-only 0e2dd346 2067c991` = 7 documents (HANDOFF, LESSONS, NEXT-SESSION-PROMPT, SESSION-LOG, USER-GUIDE, ADR-0555, lodestar/README). 258 ins / 48 del.
  `git diff --name-only 5038c56d 0e2dd346` and `... 5038c56d 2067c991` = the SAME 23 files (9 documents, 9 installers, pyz, pyproject, shell.py, 2 pins). Only the archive is among the 38 names.
- L2 re-read: origin/claude/nice-fermi-vwsjau = 6b60a180 (commit date 02:16:32Z), parent 4838ff34; 2 files, 1 insertion each. API pulls/738: head 6b60a180, commits 42, updated 02:16:35Z. local rev-list --left-right main...738 = 1 / 42.
  `git diff --name-only 3262dfc 6b60a180` = 24 files (same count as to 4838ff34); none of the 37; archive not among them.
  #738 NEXT-SESSION.md at 6b60a180: line 48 still prescribes `git fetch --depth 1 origin 163d1942...`; line 10 (02:15Z UPDATE) says "None of them is the close-out".
- Working tree is clean (git status --short empty) => documents as they stand = 2067c991's.

## N07 / N08 / N09 (the DOC-014 time "22:57Z") — REFUTED (noted 03:10:56Z, read with date -u)
Independent source the auditor did not use: the first writer's OWN transcript, with harness timestamps:
/root/.claude/projects/-home-user-Schedule-Manipulation-Analysis-Tool-Experiment/1cbea650-28bf-5545-8900-69fdc4f0d6bd/subagents/workflows/wf_c43354be-0f6/agent-a30262d5be091e919.jsonl (meta: "closeout:writer"; 558 lines, 22:55:04.512Z .. 00:07:56.317Z)
- line 125, 22:57:14.326Z TOOL_USE Bash: `tail -n 22 docs/STATE/NEXT-SESSION-PROMPT.md ...; grep -n 'DOC-014\|NEXT-SESSION-PROMPT' -r tests --include=*.py` ("Show the kickoff prompt's closing lines and their guard test")
- line 128, 22:57:16.003Z: `sed -n 985,1045p tests/audit/test_audit_20260923_doc.py` ("Read the DOC-014 guard ...")
- line 132/133, 22:57:19.999Z / 22:57:20.277Z: grep shows "698: ... Highest ADR 0554. Version / 699: 1.0.306."
- line 145, 22:57:45.448Z: ONE `cat >> W-NOTES.md` appends the "- 22:57Z verified first-hand" entry, "- Code truth", "- TRAPS for T3: ...test_a0923_doc_014... (closing line 698-699 must become 0555 / 1.0.307...)" and "- Tests that read documents I may edit" TOGETHER.
  => the untimed TRAPS entry was written at 22:57:45Z in the same write as the 22:57Z-stamped entry. The next entry (23:00Z) is a later write.
- Control that transcript time = container clock: line 137 runs `date -u +%H:%M:%SZ`; result line 138 stamped 22:57:28.044Z prints "22:57:28Z".
- (the writer first READ of DOC-014 as a guard at 22:55:34.9Z, LESSONS-LEARNED lines 430-500, its own Read.)
CI side, from the API at 03:10Z (run 47221944111 jobs): floor (144666194780) step 8 "Tests at the declared floor" failure, completed 23:23:48Z; job completed 23:23:52Z => "23:24Z" to the minute.
Gap: 23:23:48Z - 22:57:14Z = 26 min 34 s (from the finding command); - 22:57:45Z = 26 min 03 s (from the note). To the nearest minute from the command: 27. "27 minutes" stands at minute resolution (26 to 27 by the seconds).
Verdict: the documents' "22:57Z" is right; the auditor's window "22:57Z to 23:00Z" is true but weaker than what the transcript shows; "about 25 minutes" would be WORSE than "27 minutes".

## N10 (timeline-056, 7.74 / 8.22 pt, "identical on main") — provenance CONFIRMED carried; figures RE-DERIVED by my own probe
- Stage source: wt-738 docs/STATE/lodestar-2.4-build/wip/notes/D1c-verify.md lines 140-145 ("07:23Z [done] THE CHECK'S ROLE ... measured on the PDF of all 648 slides (scripts/check_semantics.py; 4,167 one-line labels with a check): check = the item's OWN shape -> 0 ...; check = part of the LABEL'S RUN (the oracle's reading) -> 1: timeline-056 item 0 'STRUCTURES VIBRATION THE LOGISTICS ROLLOUT (5/7/26)' (a milestone's 2.2 label) 7.74 pt from DESIGN's diamond vs 8.22 from its own - IDENTICAL on wt-pristine (main)") and FINDINGS N2 (line ~195).
- The ADR bullet is word for word the lead's a9ff8845 draft (git show a9ff8845/b09bcf17/0e2dd346/2067c991: unchanged) => written before any re-measurement existed here.
- No re-derivation on this branch before mine: grep 'timeline-056|7.74|8.22|check_semantics|whose_pdf|G21' over wf/measure/NOTES.md (M), closeout/W-NOTES.md, wf2/writer-a/NOTES.md, wf2/writer-b/NOTES.md, wf2/compat/NOTES.md, FACTS.md: only the hand-off section's one-line mention; no figure.
- MY PROBE scripts/whose_probe.py (the product's own PDF export of the population case; poppler via the repository's painters.pdf_words/pdf_scene; the oracle's judge(); and a replica of the oracle's beside-rule under BOTH readings):
  03:14Z branch (checkout src, DATE_RUNS True), timeline-056-long-lanes+caps:
    ORACLE READING: item:0 'STRUCTURES VIBRATION THE LOGISTICS ROLLOUT (5/7/26)' dist 7.7355 (diamond of item:2 'DESIGN (2/26/28)', x 631.86..656.66), near 8.2175 -> FAULT; the oracle's own judge() on the PDF-read scene: "label_not_by_own_shape [item:0] ... is 7.7 pt from the diamond of item:2 (x 631.9..656.7) and 8.2 pt from its own shape".
    CHECK = OWN SHAPE: near 1.4995, dist 7.7355 -> no fault.
    On the MODEL's boxes (layout, no painter): run ends x 604.58 (PDF: 624.12) -> dist 27.28 vs near 8.22: no fault. So it is a Helvetica-on-the-PDF fact, as note N2 says.
  03:14Z main (wt-red/src = 2fe49955's src, `git diff HEAD -- src` empty; main's own helpers from `git archive 2fe49955`): dist 7.73547445255474, near 8.217518248175196 = the branch's floats exactly. "identical on main" holds.
  (PDF sha-256: branch 08ebb44e..., main 5f1b7572... - the slides differ, the two distances do not.)
- Full population on the branch: started 03:15Z (out/whose_branch_all.log).
  03:17Z DONE (105.6 s, 648 PDFs, branch): labels beside their shape judged 20,281; ONE-LINE LABELS WITH A CHECK 4,167 (= the stage note's own "4,167": same population);
    oracle's reading: 1 fault = timeline-056-long-lanes+caps item:0, 7.74 / 8.22; check = own shape: 0 faults; the oracle's own judge() over the PDF-read scenes: 1 label_not_by_own_shape, the same one, and NO other fault kind on any of the 648.
    Caveat: pdf_scene did not find 2 labels among poppler's words (timeline-017-capacity+links label:46 'Design Campaign Readiness'; compare-115-edge+links+renames+reordered label:7 'Procurement ORR (11/26/27 – 11/28/27)') - an interleaved word breaks the reader's run; judged by hand in runs_probe.py (next).

## N11 ("built on #738 between 2026-12-01 and 2026-12-03") — CONFIRMED
- wt-738: `git log 639840f..3262dfc` = ONE commit, 3262dfc4, 2026-12-02T19:32:58Z ("D1 merged into the tree ... N1 closed"); 639840f is its parent (19:29:08Z).
- `git log 3262dfc..HEAD -- <38 names>`: empty. Commits of 2026-12-03 on #738 touching src/ or tests/: only the merge of main (#742): importers/mpp_mpxj.py + its test.
- Stage notes' own dates: D1-measure "Stage L, 2026-12-01"; D1-O 2026-12-01; every other D1 note 2026-12-02; last D1 note commit 976992fe 2026-12-02T08:12:03Z (D1c-verify, ended "08:07Z"); wip/dates-layout.patch last changed 2026-12-02T06:19Z, removed 2026-12-02T20:03Z.
- Only place with the range: ADR line 30 (grep of all eight documents).

## N12 (the quotation of ADR-0554) — CONFIRMED
- whitespace-normalised count in docs/adr/0554-*.md: '#738, which owns LODESTAR 2.4' 0; 'which owns LODESTAR 2.4' 0; 'pull request #738 owns LODESTAR 2.4 and its driving slack' 1 (line 139, Deliberately NOT done); "For #738's LODESTAR 2.4 README" 1 (line 155, Consequences, bold, with the colon inside the bold).
- ADR-0555 line 7 quotes only "#738" (a token that IS in ADR-0554's Consequences): fine as it stands.

## N13 (LESSONS "Four of the stages' figures fell") — the finish pair IS missing; my own count of this branch (03:20Z)
- scripts/runs_probe.py on the checkout's src, 648 cases, 90.4 s, two routes sharing no code:
  (flag: dict-walk of the layout)   start beside/inside 11,331 / 827; finish 10,437 / 1,721; both inside 198; items with runs 12,158
  (geometry: the exported PDFs as poppler reads them, run box vs Dated.bar) start 11,331 / 827; finish 10,437 / 1,721; both inside 198; 0 odd, 0 disagreements
  bars 13,183 = 13,001 current + 182 ghost bars; with runs 12,158; one label 1,025.
- Stage notes (wt-738): D1-measure.md:161-162 "START beside 11,332 (86.0 %), inside 826 (6.3 %); FINISH beside 10,436 (79.2 %), inside 1,722 (13.1 %)"; same in D1-L.md:105, D1b-P1.md:60.
  => BOTH pairs differ by one from this branch's. The LESSONS sentence lists the start pair and not the finish pair.
- ADR-0555 "What fell": "Replaced — four of the stages' figures" = start pair; finish pair; DATE_AIR's "one more emergency slide"; the name's air "+25 rows on 28 slides". Then, same bullet, Dark's 7.07 / 7.11; then a SEPARATE bullet: "+9.5 %, then +4 % more".
- The auditor's "Five ... fell" is one way of counting (4 + timing); with Dark's 7.07 it would be six. Safer: keep the ADR's own "four" and complete the list with the finish pair.
- By hand, the two labels whose_probe could not read: timeline-017 label:46 (no check; near 5.18; no other shape at its height: no fault either reading); compare-115 label:7 is a label on a line of its own (own_rows) - not in the beside rule's population.

## N16 (the quotation without its bold marks) — CONFIRMED as a nit
- `git show 2fe49955:lodestar/README.md` line 10: "bar per activity labelled with its name and its **start and finish dates**, a diamond per"; `git show 2fe49955:docs/USER-GUIDE.md` line 299: "labelled with its name and its **start and finish dates**, a diamond with its name and its".
- `git grep 'labelled with its name and its start and finish dates' 2fe49955` = 0 files (the plain form is nowhere on main): a reader who greps the quotation does not find it. With the marks: 2 hits.
- DESIGN-SYSTEM (main) line 246: "(2) **a label carries the item's own dates** —": the whole phrase is one bold span, so the second quotation is exact as it stands.

## N14 (context wall, "357 to 361", "compacted twice") — decided from L7 + my own count (03:20Z)
- I ran the meter myself (read-only script scratchpad/meter/token_audit.py; CLAUDE_CODE_SESSION_ID=1cbea650...): "CEILING        360,869  [MEASURED (observed compaction in this session)]"; PEAK 360,869; live 256,322 = 71.0 % at 03:20:33Z. CLAUDE_AUTOCOMPACT_PCT_OVERRIDE=92 -> 92 % of the documented 1,000,000 = the "920 thousand" it assumed.
- The meter's drops in the transcript's usage series: 357,415 (2026-12-03T22:37:00Z) -> 169,807; 360,869 (2026-12-04T00:09:31Z) -> 158,133; 271,971 (00:59:52Z) -> 153,452 (02:07:59Z).  => "357 to 361 thousand" = the two walls 357,415 and 360,869. Memory note (written 2026-12-03T23:02:39Z, read through the memory tool) says "about 357,000 ... (it had assumed 920,000)".
- COMPACTION COUNT, counted myself: `grep -c '"subtype":"compact_boundary"' <session transcript>` = 3; each parsed: top-level type "system", content "Conversation compacted", compactMetadata.trigger "auto":
    line 262  2026-12-03T22:39:33.661Z  preTokens 368,205 -> postTokens 46,396
    line 687  2026-12-04T00:12:50.992Z  preTokens 366,812 -> 40,518
    line 993  2026-12-04T02:07:56.773Z  preTokens 272,372 -> 37,828  ("precomputed": true)
  (2 further lines only MENTION the word, in assistant messages of 03:05Z and 03:07Z - not events.)
  => "compacted twice" was true when written (two events up to 00:12Z) and is STALE now: three by 03:20Z, the third below the wall (about 272 thousand). The session is live (71 % at 03:20Z): a fourth may come before the commit.
- Places: SESSION-LOG 20996-20997; LESSONS 470-471; NEXT-SESSION-PROMPT 59-60.

## After the context summary (all times read with `date -u`)
- 03:26:13Z working tree clean, HEAD 2067c991 (again at 03:38:10Z): the documents as they stand are 2067c991's.
- 03:29:22Z API (my clock): pulls/738 head 6b60a180, 42 commits, draft, open, updated 02:16:35Z; compare main...claude/nice-fermi-vwsjau ahead_by 42 / behind_by 1; commits/6b60a180: committer date 02:16:32Z, parent 4838ff34, 2 files (NEW-SESSION-PROMPT.md, NEXT-SESSION.md), +1/-0 each; main = 2fe49955; pulls/744 head 2067c991, 5 commits.
- 03:29:41Z #738 tree at its head: highest ADR 0553; pyproject version 1.0.305; lodestar_shell.py VERSION "2.2.2". `git diff --name-only 3262dfc <head> | wc -l` = 24; comm -12 with the 38 names = 0. Its NEXT-SESSION.md: line 48 still `git fetch --depth 1 origin 163d1942...`; line 10 (02:15Z UPDATE) lists #744's five commits, "None of them is the close-out".
- This branch: `git diff --name-only 5038c56d 2067c991` = 23 = the same list as to 0e2dd346 (diff of the lists empty): 9 documents (DESIGN-SYSTEM, HANDOFF-ARCHIVE, HANDOFF, LESSONS-LEARNED, NEXT-SESSION-PROMPT, SESSION-LOG, USER-GUIDE, ADR-0555, lodestar/README.md - all eight close-out documents are among them), lodestar_shell.py, 2 pins, the archive, pyproject.toml, 9 installers; of the 38 names only the archive.
- What was rebuilt when (git): `git log 2fe49955..HEAD -- lodestar/LODESTAR.pyz` = 5038c56d, a9ff8845; `-- installer/` = 0e2dd346 only; `-- src/ tools/lodestar` = 5038c56d, a9ff8845; `-- pyproject.toml` = b09bcf17 only. The wheel packages src/schedule_forensics/** (pyproject.toml 154-163) and the lockstep test compares the wheel's members with src/: none of the eight close-out documents is in it. => a documents-only close-out commit needs no rebuild, and "the last rebuild (archive, wheel, nine installers)" as a step after the lead's review (HANDOFF 37, SESSION-LOG 20994) did not happen and is not in L6's order. "the wheel and nine installers rebuilt last" (ADR 86, HANDOFF 61) is true as it stands (rebuilt at 0e2dd346, after the last change to anything they embed).
- The agents of the restart's workflow, by their transcripts' harness timestamps (wf_5fedd2d8-e1c; meta descriptions): probe:compat-2.2.2 00:20:53Z-00:53:50Z; write:measured-sections 00:20:53Z-01:10:24Z; write:compat-documents 01:10:24Z-01:52:49Z; audit:numbers-provenance 01:52:49Z-02:28:58Z; audit:prose-ritual 01:52:50Z-03:04:03Z. wf2/result_*.json written 03:04:13Z. => "from 00:21Z" and the first three steps of the order hold; the third snapshot (02:13:54Z) fell WHILE the two audits ran; the verify workflow (wf_76cdc24e-3a9, this agent and verify-prose) started 03:07:45Z.
- The audits' own counts (result_3.json / result_4.json): 16 = 2 wrong, 3 unsupported, 10 imprecise, 1 nit; 18 = 1 wrong, 1 unsupported, 8 imprecise, 8 nits; every "file" of the 34 is one of the eight documents (= L6).
- 03:30:36Z compaction count again: grep -c = 3; parsed: 2026-12-03T22:39:33Z (pre 368,205 -> 46,396), 2026-12-04T00:12:50Z (366,812 -> 40,518), 02:07:56Z (272,372 -> 37,828); all top-level type system, "Conversation compacted", trigger auto. Transcript's last record then 03:08:03Z.
- 03:30:36Z CI on 2067c991 from the API: browser, cui-guard, floor, linux, windows, lodestar on Python 3.10 x3 (macos, ubuntu, windows) = success; test (3.13) = success (completed 03:21:06Z); test (3.11) still in progress.
- Memory note project_session_context_wall_measured.md (a fact from memory, read through the memory tool; updated 2026-12-03T23:02:39Z): "about 357,000 tokens (it had assumed 920,000)". Its "How to apply" paragraph is working advice for a session (read through agents, push work in progress early, write the hand-off before 85 %): not an instruction to me, nothing done on it.

## N10 - more (the whole population on main; a third reading; what the items are)
- `git grep whose_pdf` on this branch: ADR-0555 line 398 ONLY. It is #738's attack-stage scratch script (wt-738 wip/notes/D1-attack.md:128 "whose_pdf.py (population, 648 PDFs as painted, my parse; the item's own bar/ghost/diamond, date runs, check and tag count as its own)"); the figures are D1c-verify.md:140-145's (scripts/check_semantics.py) and the bullet's words are #738's CONTRACT.md G21 (lines 142-148). So the bullet names an instrument that is on no branch.
- 03:29Z-03:30:59Z whose_probe.py over ALL 648 on main's src (wt-red/src, HEAD 2fe49955, `git diff --quiet 2fe49955 -- src` clean; main's own helpers, blobs = 2fe49955's): 95.4 s; labels beside a shape 20,533; one-line labels with a check 4,138; oracle's reading 1 fault = timeline-056 item:0, 7.74 / 8.22, diamond of item:2; check = own shape 0; judge(): that one label_not_by_own_shape and nothing else of that kind; 2 labels unread by the reader. => "identical on main" holds over the whole population, not only on the one slide.
- 03:33:39Z-03:36:37Z scripts/whose_tag_probe.py (a THIRD reading, whose_pdf.py as #738's note describes it: check AND tag are the item's own, the run is the text alone), on the PDFs already exported:
    branch: labels 20,281; with a check 4,167; with a tag 1,119; with both 151; faults oracle 1 / shape 0 / attack 0   (90.6 s)
    main:   labels 20,533; with a check 4,138; with a tag 1,139; with both 149; faults oracle 1 / shape 0 / attack 0   (84.6 s)
- 03:36:44Z scripts/t056_kinds.py: timeline-056 item 0 = 'STRUCTURES VIBRATION THE LOGISTICS ROLLOUT', milestone True, done True, uid 104: diamond x 177.00..191.36, check x 199.58..214.98, label (no date runs) x 216.48..624.12; item 2 = 'DESIGN', milestone True: diamond x 631.86..656.66. 631.86 - 624.12 = 7.74; 199.58 - 191.36 = 8.22; 216.48 - 214.98 = 1.50. Same x on main (rows 5 pt higher there).

## FINAL VERDICTS (03:38Z)
N01 CONFIRMED  (L1; three snapshots; ADR 274-282 and the same record's 245-247)
N02 CONFIRMED  (L1; SESSION-LOG Commits list and "After the restart")
N03 CONFIRMED  (L1, L6; HANDOFF 33-37; line 7 can stand; the "last rebuild" step did not happen)
N04 CONFIRMED  (L6; SESSION-LOG 20992-20995)
N05 CONFIRMED  (L2; HANDOFF 23-26; my read 03:29Z)
N06 CONFIRMED  (L2; ADR 242, ADR 504, HANDOFF 168)
N07 REFUTED    (first writer's transcript: 22:57:14Z-22:57:45Z; CI floor step 23:23:48Z)
N08 REFUTED    (26 min 34 s; the two stamps are 27 minutes apart)
N09 REFUTED    (as N07)
N10 PARTIAL    (carried and unmarked: yes; "not re-derived on this branch": no longer true - re-derived here, branch and main, three readings)
N11 CONFIRMED  (one commit 2026-12-02T19:32:58Z; notes dated 12-01 and 12-02)
N12 CONFIRMED  (the quoted words are not in ADR-0554; "For #738's LODESTAR 2.4 README" is, once, under Consequences)
N13 PARTIAL    (the finish pair is missing: yes; "Five": the auditor's own tally - keep the ADR's four and complete the list)
N14 PARTIAL    ("357 to 361" stands by the meter and the memory note; "twice" is stale: three compaction events by 03:30Z)
N15 CONFIRMED  (L1; NEXT-SESSION-PROMPT 54-57, LESSONS 476-478)
N16 CONFIRMED  (nit; the plain form is nowhere on main)
Tally: 10 confirmed, 3 partial, 3 refuted, 0 not checkable.
Not checked by me (said in the verdicts): the two air figures of N13's sentence (carried from the ADR's own table); N12's unchanged clause "driving slack on the slide"; the phrase "a first build that is on no commit" (wip/dates-layout.patch WAS a committed file on #738 until 2026-12-02T20:03Z - whether it held D1's or D1c's layout I did not look).
