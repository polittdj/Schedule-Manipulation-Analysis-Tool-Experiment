# 747-verify2 — independent verification of the 2nd uncommitted merge (origin/main 5b907599, #749) into #747 (HEAD e394313f)

Worktree: /tmp/claude-0/s/860729141718/scratchpad/wt/747 (branch claude/modest-bell-r39bw3, HEAD e394313f, MERGE_HEAD 5b907599, merge-base 676ee840, MERGE_MODE no-ff)
Scratch: /tmp/claude-0/s/860729141718/scratchpad/build/747-verify2/
Stance: the merge is WRONG until refuted. No edits, no commits in the worktree. Merger's notes: build/747.md "# Second merge".

## Progress log (written as I go)
- 13:47:10Z read COMMON-S6.md, 747-verify.md (first verifier), 747.md (merger, both merges), S6-lead.md.
- 13:47:14Z `git ls-remote origin`: main = 5b907599 (not moved), claude/modest-bell-r39bw3 = e394313f. MERGE_HEAD = 5b907599 = current main.
- `git status`: "All conflicts fixed but you are still merging"; 24 staged paths (#749's 24).

## (a) unresolved files + conflict markers — DONE, PASS
- `git ls-files -u` 0; `git diff --name-only --diff-filter=U` 0; worktree == index (git diff empty); untracked 0. 5 state docs: worktree blob == index blob (cmp).
- Anchored markers `^(<<<<<<<|>>>>>>>|=======|\|\|\|\|\|\|\|)( |$)` via `git grep --cached` over docs/: 0 hits; whole index (<<<, >>>, |||): 0. Main 5b907599 docs/: 0.
  RED control: same regex on a scratch copy of index SESSION-LOG with 3 markers inserted -> 3 hits.
- Unanchored `<<<<<<<|>>>>>>>` in docs/: 2 prose hits (archive:5712, LESSONS:3173), both inherited (on 5b907599 at archive:5661, LESSONS:3136).
- Placeholder-only lines (`@@GATE@@`/`@@LOG-GATE@@`/`@@ADR-GATE@@` alone on a line): index 0; main 3 (archive:215, SESSION-LOG:21025, ADR-0555:350).
  `@@X@@` anywhere (minus @@SF@@): index 3 = quotes inside #745's archived section, archive:17-19 (identical lines 17-19 on main).

## index vs commits
- index vs 5b907599: 8 paths = #747's 8 docs (DESIGN-SYSTEM, ARCHIVE, LESSONS, NSP, SESSION-LOG, USER-GUIDE, ADR-0555, lodestar/README); HANDOFF.md == main's.
- index vs e394313f: #749's 24 paths; all 20 non-conflicted-doc paths (hook, ADR-0557, ADR-0559, 9 installers, pyproject, loader.py, xer.py, app.py, 3 tests) blob == 5b907599's.
- #747's 4 non-state docs: index blob == 87396bdc == e394313f (DESIGN-SYSTEM 4d7ffa5c, USER-GUIDE 4af57209, ADR-0555 da14ecce, README c4e4f8a9); main's differ.
- Lead's edits in e394313f re-derived independently: re-ran 747-verify/sections.py on the first verifier's index blobs (F) -> 9/9 PASS (F = oracle of merge 1);
  diff F vs e394313f = exactly: HANDOFF.md the 6-line note (after #745's "Recorded first" paragraph); SESSION-LOG 3 refs (21008-9, 21042-3, 21067); LESSONS 2 refs (465-6, 534). ARCHIVE, NSP: no change.

## Oracle for merge 2 — sections2.py (extends 747-verify/sections.py; built ONLY from 676ee840 / e394313f / 5b907599 (+87396bdc for H3))
`python3 -I sections2.py blobs` -> rc 0, 18/18 PASS:
 P1 #749's rotation verbatim (main archive == head + demote(676ee840 section) + 676ee840 body); P2 pointer tails equal; P3 e394313f section == 676ee840's + the note only; P3b note right after "Recorded first";
 H2 HANDOFF.md == 5b907599's; H1 archive == head + demote(e394313f section) + e394313f archive body (note aside); H1b note offset == oracle's; H1c note words == e394313f's with ONLY
 "top section," -> 'section "2026-12-03 (LODESTAR 2.4.0 …)",' (F1); H1d note lines all "> "; H3 archive's 2026-12-03 section == demote(87396bdc HANDOFF section) verbatim; H3b it is the 2nd section;
 S0 main log == 676ee840 + blank + #749 entry; S1 merged log == e394313f with #749's entry between #745's and #747's; L0 main lessons == base + #749 entry at Part VIII top;
 L1 merged lessons == e394313f with #749 before #745; N0 main NSP == base with 16th section + 15th heading + closing line; N1 merged NSP == e394313f + those three.
Red: `python3 -I mutants2.py blobs` -> 17/17 caught BY NAME (mutants2-out.txt). Instrument correction (QC-1): first run expected m_note_moved to fail H1 too; H1 compares the archive
 minus the note BY DESIGN, so only H1b catches it (it did); expectation corrected, not the check.

## Second mechanism — git merge-file (git's own 3-way regions; base 676ee840, ours e394313f, theirs 5b907599), mfresolve.py — DONE, PASS
- `git merge-file -p` on extracted blobs (scratch mf/): conflicts HANDOFF 1 (16-39), ARCHIVE 1 (3-83), LOG 1 (21065-21144), LESSONS 1 (438-491); NSP 0 — the merger's regions, reproduced.
- NSP: merge-file's clean result == index NSP (cmp).
- mfresolve.py (regions resolved by rule: HANDOFF theirs; ARCHIVE theirs' block + ours' note after "Recorded first" + ours' corrected #744 heading; LOG theirs,blank,ours; LESSONS ours,blank,theirs):
  index == rule result for HANDOFF, LOG, LESSONS, NSP; ARCHIVE == rule result + F1 (and != without F1). rc 0.
  RED: same with index := e394313f -> 5/5 BAD (rc 1); index := 5b907599 -> 4 BAD (HANDOFF OK, it IS main's) (rc 1).
- F1 undo checked on a scratch COPY: m2/revert_f1.py(index archive) == my rule-resolved pre-F1 archive == merger's m2/archive.prefix.md (all True); F1's whole diff = archive lines 25-26.

## F1 — premise proven, new words true
- e394313f: note in HANDOFF.md:20; archive top section @3 = #744's corrected one -> "top section" TRUE then.
- index: note at archive:22, INSIDE the top section (#745's @3); #744's corrected section @85 (2nd) -> "top section" would be FALSE. F1 premise TRUE.
- New words: exactly one archived section matches '# (prior) Handoff — 2026-12-03 (LODESTAR 2.4.0 …)' (@85, the only 2026-12-03 section), and it is #747's corrected record (H3). TRUE.
- The note's other claims: paragraph directly above = #745's "Recorded first" paragraph (TRUE); quotes "three unfilled placeholders", "verbatim", "not filled here" all in it (TRUE);
  "#745 itself merged at 2026-12-04 09:43:36Z as `676ee840`" == REST pulls/745 merged_at 2026-12-04T09:43:36Z, merge_commit_sha 676ee840 (TRUE); placeholders filled in index (0 marker-only lines) (TRUE).
- Lead call (not mine): rule (2)'s "verbatim" — F1 is the merger's one change beyond the rules; it is minimal (2 lines reflowed, words checked by H1c) and makes the note true.
- API 13:5xZ: #749 merged 2026-12-04T12:47:31Z as 5b907599; #747 open, head e394313f, draft=false, mergeable_state "dirty".

## (b) per-correction locate — locate747b.py (reuses 747-verify/locate747.py's parser/bounds; lead's edits derived by difflib F->e394313f) — DONE, PASS
- As-is locate747.py on the new index: 45 OK, 5 BAD = exactly the 5 runs holding the lead's 5 renamed references (rc 1).
- locate747b.py: 26/26 added runs found EXACTLY ONCE in their own section (5 lead-edited; each of the 5 edits applied exactly once), 24/24 removed runs absent: rc 0 (locate747b-green.txt).
  HANDOFF runs -> archive#744 at 85..302 (2nd section); SESSION-LOG -> log#744 20935..21040, log#747 21082; LESSONS -> lessons#747 438, lessons12-03 526..548; NSP -> kickoff#14 53..85, workflow 758.
- RED: main as index -> 20/20 archive runs BAD then exit "bound not found in LESSONS" (rc 1). Control e394313f as index: 0 BAD.
  Mutants KILLED: one H word (ink) reverted; a lead-renamed ref reverted; @@LOG-GATE@@ re-added; NSP "One exception" reworded.
- Whole-section (sections2 H3): archive's 2026-12-03 section == demote(87396bdc HANDOFF section) byte for byte.

## (c) #749's + #745's text intact — intact2.py — DONE, PASS (one blind spot, covered by H2)
- Labelled notes per file in the index: HANDOFF 0, ARCHIVE 1 (after #745's "Recorded first" paragraph), LOG 0, LESSONS 0, NSP 0.
- 30 '+' runs (#749 15, #745 15; HANDOFF runs counted across HANDOFF+ARCHIVE; archive read with the note removed): index count == main count for 27; 3 INFO = #745 runs #749 rewrote on main
  (#745 HANDOFF heading -> demoted on main and index 1x/1x; NSP 15th heading -> + " — MERGED as `676ee840`" 1x/1x and its 11-line body 1x/1x; closing line -> 0559/1.0.311 1x/1x, index ends with it). 5 skipped = #745's rotation of #744's section ((b)). rc 0.
- RED: index := e394313f -> 18 BAD; mutants KILLED: #745 archived word, #749 lessons word, #749 log line, #745 log heading word, #749 NSP-16 word.
  SURVIVED: one word of a #749 HANDOFF line that is a diff CONTEXT line ("**Traps this session paid for, by name.**", shared with #745's section) — outside a '+'-run lens by construction;
  sections2 H2 (HANDOFF.md == main byte for byte) KILLS it by name. So (c) = intact2 + H2 + H1 together.
- ADR-0557, ADR-0559 index blobs == 5b907599's.
- "No note owed in HANDOFF.md" (the merger's claim) — CHECKED: probe_note.py (tokens #747 removed + #747 subject words) on #749's section (61 lines): 0 lines;
  RED control on #745's section: 8 lines incl. 15-17 (the placeholders sentence the lead's note qualifies). Plus a whole reading of #749's section: it names #744 nowhere,
  `bb33bd23` only as #745's parent (true); shared tokens with #747's diff are generic (`main`, `.mpp`, `node --check`, pdfdetach in #749's own container, AUDIT doc) — none contradicted.
  Archived sections: 349 on main and index, same list. => no second note owed; none present. TRUE.

## DISCLOSURE — two stray git writes by this verifier (14:02:2xZ and 14:02:33Z, by `date -u` around them)
- I ran `git write-tree` twice in the worktree (once as a leftover inside the sandbox-copy command line, once by a careless line meant as a no-op).
  `git write-tree` writes the index's tree objects into the SHARED object store (content-addressed; the same tree a commit of this index would write) and may refresh the
  index file's cache-tree extension. It changes NO ref, NO staged entry, NO worktree file: after it, `git ls-files -s | sha256sum` = 3990e2c1… (same as before the
  tests), `git status --porcelain` sha = c047a168… (same), HEAD e394313f, MERGE_HEAD 5b907599 (file mtime 13:32:33, untouched), "All conflicts fixed but you are still merging".
  No other git command that writes was run (no fetch, add, commit, merge, checkout, reset).

## (d) landing order + every entry/section reference in #747's text — refs2.py — DONE, PASS
- Landing order read from the REST API (14:05Z): #744 merged 2026-12-04T03:51:43Z (bb33bd23, head 2067c991); #745 09:43:36Z (676ee840); #749 12:47:31Z (5b907599); #747 open (lands last).
- ORDER (0-based in refs2 output; 1-based here): SESSION-LOG #744 20932 < #745 21045 < #749 21065 < #747 21082 = last "## " entry; LESSONS Part VIII first entry = #747 438 < #749 472 < #745 491 < 12-03 511;
  kickoff 16th 29 < 15th 40 < 14th 53 < 13th 97 < 12th 112; archive #745 @3 < #744 corrected @85 < 2026-12-02 (f) @303.
- References (target exists exactly once, on the stated side, and holds what is claimed):
  R1 log:20935 "(**The merge**, below)" -> bullet "**The merge (2026-12-04).**" log:21002, same entry. TRUE.
  R2 log:21008-9 'the entry "2026-12-04 — The record of #744, corrected after the merge" below says how' -> heading 21082 (below; has "Why.", "corrected"). TRUE.
  R3 log:21042-3 "The gate that ran is the correction's: the entry "…", below" -> 21082, its "- **The gate" bullet 21128. TRUE.
  R4 log:21084 '(the entry "2026-12-03 — LODESTAR 2.4.0: a bar's dates stand at the bar", above)' -> 20932 (above); it records "a third (`2067c991`" and "the third snapshot is what was merged". TRUE.
  R5 lessons:465 'The entry of 2026-12-03 ("A split is a claim; …") records the first ("at 00:35Z" for 00:15:06Z)' -> 511, holds both times. TRUE (named; no side stated).
  R6 lessons:553 '(the entry "2026-12-04 — A pull request can be merged the moment it is green …", above)' -> 438 (above); it says #744's head "was the third snapshot" and "the operator merged it". TRUE.
  #744's own words kept in #747's sections: R7 kickoff:63 "Wherever a section below says "LODESTAR 2.4" of #738" (2 hits below); R8 kickoff:78 "the twelfth section below names" -> 12th @112 names --depth 1;
  R10 archive:300 / R11 lessons:535 "the kickoff's twelfth section says" (scratch repository) TRUE. R13 log:21138 "the lessons entry of 2026-12-03 keeps its 14 bullets" -> 14 top-level bullets. TRUE.
- Unnamed "the entry (of DATE) above/below" whole-file count: index LOG 2 / LESSONS 0, both inherited (log:20419 "Correction to the entry above", 20561 "#736 (the entry above)"; same lines on main);
  the first merge's F had LOG 5 / LESSONS 2 (red baseline: the lead's 5 renamed). None in #744's/#747's entries.
- RED: mutants KILLED by name: index := main (ORDER log/lessons + crash), log swap #749/#747 (ORDER log), #747 log entry moved above #744's (ORDER, R2, R3, R4), #747 lessons below 12-03 (ORDER, R6),
  twelfth section renamed (ORDER kickoff + crash), 12-03 time altered (R5), R4 un-named (R4), "The merge" bullet renamed (R1), a 15th bullet (R13). Instrument note: refs2's R0 line filter skips
  lines with "**" (weak) — the whole-file regex count above is the real unnamed-reference check.
- Information: date labels do not encode landing order — LESSONS reads "2026-12-04" (#747), "2026-12-04 (b)" (#749), "2026-12-04" (#745); LOG has two plain "2026-12-04" entries. The named references make this unambiguous.

## (e) HANDOFF structure + highest ADR — DONE, PASS
- HANDOFF.md 7,442 B (<= 65,536); "^# (prior)" headings: 1 (line 62, the archive pointer). Highest ADR on disk 0559 (no duplicate number; 0556/0558 absent = #746/#748's reservations per #749's text;
  no untracked file in docs/adr). "ADR-0559" in HANDOFF.md x4, SESSION-LOG.md x3. pyproject 1.0.311, in HANDOFF.md x2.

## (f) tests + statics — DONE, PASS (one pytest process at a time; PYTHONDONTWRITEBYTECODE=1, -p no:cacheprovider; PYTHONPATH=<wt>/src proven -> wt/747/src/schedule_forensics/__init__.py, without it -> main tree)
- State-doc readers (`grep -rlE 'HANDOFF|SESSION-LOG|LESSONS-LEARNED|NEXT-SESSION-PROMPT|HANDOFF-ARCHIVE' tests` -> 9 files): test_state_docs 5 passed; test_standing_rules 7 passed;
  audit _doc 1 passed, 16 xfailed; _tst 12 xfailed; _cpm 50 xfailed (68 s); engine actual_start_floor 4 passed; chain_acumen 3 passed; evm_acumen 6 passed; guards/test_precommit_blocklist 179 passed. All rc 0 (pytest/*.txt).
- Whole tree (ruff 0.16.9): `ruff check --no-cache .` "All checks passed!" rc 0; `ruff format --check --no-cache .` "1476 files already formatted" rc 0.
- RED first in a SANDBOX COPY (747-verify2/sandbox: src docs tests tools pyproject; PYTHONPATH=sandbox/src, proven): r0 control 6 passed (state_docs + DOC-014);
  r1 HANDOFF := e394313f's -> FAILED test_handoff_references_latest_adr + test_handoff_top_section_pins_the_current_pyproject_version; r2 a 2nd "# (prior)" stacked -> FAILED
  test_handoff_stays_one_pass_readable; r3 SESSION-LOG := e394313f's -> FAILED test_session_log_references_latest_adr; r4 NSP := e394313f's -> FAILED DOC-014; r5 restored 6 passed.
- Instrument untouched by the tests: `git ls-files -s | sha256sum` 3990e2c1… and status sha c047a168… identical before (13:59Z) and after every run (see DISCLOSURE for write-tree).
- Extras: `.githooks/pre-commit` (read-only: git diff --cached / cat-file / rev-parse only) on this index: rc 0, silent; `tools/lodestar/build_lodestar.py --check` rc 0 "lodestar/LODESTAR.pyz is current
  (1,275,244 bytes)"; tests/web/test_docs.py 5 passed; tests/lodestar/test_lodestar_pyz.py 36 passed; `git diff --cached --check` vs e394313f and vs 5b907599 (docs/, lodestar/): 0 lines;
  triple blank-line runs main/ours/index equal in all 5 docs; each ends with one newline; no CR. TRIPWIRE tests/reports/test_record_2_2.py: not on this branch (a #738 file) — n/a.

## Testimony checked (merger's return) — all reproduced
- "merged 5b907599; main had not moved": TRUE (ls-remote 13:47:14Z and 14:05:03Z: main 5b907599). Conflicts HANDOFF/ARCHIVE/LESSONS/LOG one region each, NSP auto-merged: TRUE (git merge-file, same regions).
- "HANDOFF.md = 5b907599's byte for byte, no note (#749's section says nothing about #744)": TRUE (H2; probe; reading).
- Archive / Log / Lessons composition and order: TRUE (sections2 H1/H3/S1/L1; mfresolve; refs2). F1: premise TRUE, change minimal (lines 25-26), undo script verified on a copy.
- "0 conflict markers; 0 placeholder lines (main 3); ... lead's 5 edits once each (main 35 BAD) ... ADR-0557/0559 = main's ... HANDOFF 7,442 B, one "# (prior)"; ADR-0559 x4 / x3; index differs from main
  only in #747's 8 docs": TRUE (my own instruments; my run counts differ from the merger's by splitting, not by outcome: 26 add / 24 del runs of #747; 30 runs of #749/#745).
- Tests/ruff/hook/archive figures: reproduced exactly (179, 1476 files, rc 0, current).

## ISSUES (none is a defect of this merge; all are lead/operator calls)
J1 F1 (judgment call, merger's one change beyond the rules): archive:25-26, the lead's note "`HANDOFF-ARCHIVE.md`'s top section" -> 'section "2026-12-03 (LODESTAR 2.4.0 …)"'. Premise PROVEN (after #749's
   rotation the note itself sits in the top section, #745's @3; #744's corrected record is @85). The new words are TRUE and the only change (H1c). If the lead wants the note verbatim it becomes
   FALSE; undo = `python3 -I /tmp/claude-0/s/860729141718/scratchpad/build/747/m2/revert_f1.py docs/STATE/HANDOFF-ARCHIVE.md` then `git add` (verified on a scratch copy).
J2 carried, still open: SESSION-LOG.md:21082 heading "· v1.0.307" and :21090 "LODESTAR stays 2.4.0 and the product v1.0.307" — on this merged tree the product is v1.0.311 (pyproject), and the entry
   follows #749's v1.0.311 entry. LODESTAR 2.4.0 still TRUE (archive unchanged, --check current).
J3 carried, still open: NEXT-SESSION-PROMPT.md:760-762 "(One exception … because `main`'s injected hand-off would otherwise have stayed false until #738 closed.)" — stale since #745 (09:43:36Z)
   rotated #744's section out of the injected HANDOFF.md; true as the 04:25Z ruling's reason.
J4 information, not #747's: #749's HANDOFF.md:4 and kickoff 16th section say "draft pull request — the OPERATOR merges" — stale since #749 merged 12:47:31Z (API). Same for #745's archived
   section/15th section (the 15th's heading now says MERGED). The lead's marker grep still hits 3 quotes at archive:17-19 (#745's words; the note right below qualifies them).
J5 information: reading of "after #745's first paragraph" — the note follows #745's first BODY paragraph ("Recorded first…"), after the blockquote header; the same place the lead committed
   in e394313f (P3b) and the only place where "The paragraph above describes `main` as #745 found it" is true.

## VERDICT: PASS-WITH-ISSUES — (a)-(f) all PASS with red-before-green and mutants; J1 is a ruling for the lead (I find F1 correct and minimal); J2/J3 carried; J4/J5 information.
Evidence: /tmp/claude-0/s/860729141718/scratchpad/build/747-verify2/{sections2.py, mutants2.py, mutants2-out.txt, mfresolve.py, mf/, locate747b.py, locate747b-green.txt, locate747b-red-main.txt,
 locate747-asis.txt, intact2.py, intact2-green.txt, probe_note.py, refs2.py, refs2-green.txt, pytest/*.txt, ruff-check.txt, ruff-format.txt, hook.txt, lodestar-check.txt, blobs/} (sandbox/ removed after the red runs; it had been restored to control first, r5 6 passed)
