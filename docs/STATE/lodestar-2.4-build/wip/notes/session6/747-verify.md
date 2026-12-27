# 747-verify — independent verification of the uncommitted merge of origin/main (676ee840) into #747 (87396bdc)

Worktree: /tmp/claude-0/s/860729141718/scratchpad/wt/747 (branch claude/modest-bell-r39bw3, HEAD 87396bdc, MERGE_HEAD 676ee840, merge-base bb33bd23)
Scratch: /tmp/claude-0/s/860729141718/scratchpad/build/747-verify/
Stance: the merge is WRONG until refuted. No edits, no commits in the worktree.

## Progress log (written as I go)
- [start] read COMMON-S6.md. Merge state confirmed: MERGE_HEAD=676ee840, MERGE_MODE=no-ff, merge-base bb33bd23.

## (a) index state + conflict markers — DONE, PASS
- `git diff --cached --name-only` (vs HEAD 87396bdc): 18 paths = #745's 18 (5 state docs + ADR-0557 + 9 installers + pyproject + xer.py + test_xer_encoding.py). OK.
- `git diff --name-only --diff-filter=U`: empty (rc 0); `git ls-files -u`: empty; `git diff` (worktree vs index): empty; no untracked.
- Index vs main 676ee840: 8 paths (DESIGN-SYSTEM, HANDOFF-ARCHIVE, LESSONS, NEXT-SESSION-PROMPT, SESSION-LOG, USER-GUIDE, ADR-0555, lodestar/README). HANDOFF.md byte-identical to main's.
- Git conflict markers: `git grep --cached -nE '^(<<<<<<<|>>>>>>>|=======|\|\|\|\|\|\|\|)( |$)' -- docs/` -> 0 hits. Unanchored: 2 prose mentions of `<<<<<<<` (HANDOFF-ARCHIVE.md:5630, LESSONS-LEARNED.md:3154), both inherited (present on 676ee840 at :5585/:3117). Not markers.
- Placeholders `@@GATE@@`/`@@LOG-GATE@@`/`@@ADR-GATE@@`: on main standalone at HANDOFF-ARCHIVE:139, SESSION-LOG:21025, ADR-0555:350; in the index only quoted inside #745's sentence HANDOFF.md:15-17 (backticked). Standalone ones gone. (`@@SF@@` hits are an unrelated protocol tag, inherited.)

## (b)+(c) whole-section oracle — sections.py (scratch: 747-verify/sections.py, mutants.py)
Oracle built ONLY from the three commits (bb33bd23 base, 87396bdc #747, 676ee840 #745/main) by section surgery; compared with the index blobs.
- First run: S0/S1 FAILED — my own oracle bug (blank-line separator counted twice), not a merge defect; fixed the split and re-ran.
- Result `python3 -I sections.py blobs` -> exit 0: PASS H0 (#745's rotation verbatim: main archive == head + demote(bb33bd23 section) + bb33bd23 body),
  H1 (merged archive == head + demote(87396bdc HANDOFF section) + main's archive after the rotated section), H2 (HANDOFF.md == 676ee840's),
  S0, S1 (SESSION-LOG == prefix + 747's corrected #744 entry + #745 entry + #747 entry), L1 (LESSONS == 747's file with #745's entry inserted after #747's),
  L2 (tail from the 12-03 entry == 747's), L3 (#745's lessons entry present verbatim once), N1 (NEXT-SESSION == 747's + #745's fifteenth section before the fourteenth + #745's closing line).
- Red-before-green: `python3 -I mutants.py blobs` -> 14/14 mutants CAUGHT BY NAME (index:=main -> H1,L1,L2,N1,S1; index:=747 -> H1,H2,L1,L3,N1,S1; one H correction lost -> H1;
  H correction put in HANDOFF.md instead of archive -> H1,H2; placeholder left -> H1; one word of #745's HANDOFF -> H2; SESSION-LOG order swapped -> S1; S correction lost -> S1;
  one word of #745's log entry -> S1; LESSONS order swapped -> L1; L correction reverted -> L1,L2; #745 lessons sentence dropped -> L1,L3; NEXT tail kept as 747's -> N1; N exception sentence lost -> N1).
- The 4 non-conflicted docs (DESIGN-SYSTEM, USER-GUIDE, ADR-0555, lodestar/README): index blob == 87396bdc blob (git rev-parse). ADR-0557: index blob == 676ee840 blob.

## (b) per-correction locate — locate747.py — DONE, PASS
My independent list of #747's corrections (git diff bb33bd23 87396bdc): 34 hunks in 8 files. The 4 conflicted state docs hold 15 hunks =
26 added runs / 24 removed runs (runs split at headings): HANDOFF 6 hunks (10 +runs), LESSONS 3 (5), NEXT-SESSION 2 (4), SESSION-LOG 4 (7).
By content: HANDOFF 11 corrections (heading; blockquote merged-from-snapshot; STATUS MERGED; #738 paragraph; new "The merge of #744" para;
"How the close-out ran" (CI #2093, third snapshot, audits 16+18, the correction); The ink (darker of label ink and 2.2's inside ink); formats 1 and 2;
@@GATE@@ -> "The gate"; NOT done (compare-058 class, twelve places incl. test_onepager_painters.py:1417); Next) — LOG 9 (branch bullet + third snapshot;
formats 1 and 2; twelve places; "twice before the merge"; after the restart/audits/re-derivation; new "The merge" bullet; context wall 357k;
@@LOG-GATE@@ -> gate sentence; the new 2026-12-04 entry) — LESSONS 5 (new 12-04 entry; finish date 10,436/1,722; bold start and finish dates;
context wall 357k; stop-hook bullet + third snapshot) — KICKOFF 4 runs (fourteenth heading+para; twelve places + For #738; traps/third snapshot/357k/
correction's gate; PR-workflow "One exception"). Remaining 19 hunks are in 4 non-conflicted docs taken whole (blob == 87396bdc).
- `python3 -I locate747.py pr747.diff blobs` -> exit 0, 26/26 added runs found IN THE SECTION THEY BELONG TO (read off #747's own file:
  HANDOFF -> archive#744 at archive lines 3..220; log#744 20935-21041; log#747 21063-EOF; lessons#747 438; lessons12-03 507-529; kickoff#14 42-84; kickoff-workflow 747);
  24/24 removed runs absent from those sections (incl. @@GATE@@, @@LOG-GATE@@).
- Red: mutants -> gate para replaced by @@GATE@@ -> BAD ADD HANDOFF hunk5 +run1 + BAD DEL -run1; Next para moved to HANDOFF.md -> BAD ADD hunk6;
  @@LOG-GATE@@ left -> BAD ADD/DEL SESSION-LOG hunk4; LESSONS 12-03 correction moved into #747's entry -> "BAD ADD LESSONS hunk2 +run1 hits=[473] in=['lessons#747'] want=['lessons12-03']" + BAD DEL.

## (c) #745's own text intact — DONE, PASS
- `python3 -I locate745.py pr745-docs.diff blobs` -> exit 0: 15 added runs of #745 under docs/STATE (HANDOFF.md 10, LESSONS 1, NEXT-SESSION 3, SESSION-LOG 1)
  each found EXACTLY ONCE, verbatim, in the merged index (HANDOFF.md 1..75; LESSONS 472; NEXT 29, 42, 756; LOG 21043). 5 runs skipped = the archive hunk,
  which is #744's section rotated (H0 proves bb33bd23's verbatim; H1 proves it now carries #747's corrections, demoted heading kept). ADR-0557 blob == main's.
  First green-attempt flagged 3 "BAD" = sub-headings of the rotated #744 section (my run splitter cut it at "## "), i.e. #744's text corrected by #747, not #745's: fixed the skip to the whole rotation hunk.
- Red control: same check with index := 87396bdc -> 14 of 15 BAD (the one OK is the fourteenth-section heading "— MERGED as `bb33bd23`", which #745 and #747 wrote identically).
- Index vs main: only the 8 #747 documents differ; #745's code, tests, installers and pyproject are main's blobs.

## (d) HANDOFF structure + highest ADR — DONE, PASS
- HANDOFF.md 9,117 bytes (<= 65,536); `^# (prior)` headings: 1 (line 77, the archive pointer). Highest ADR on disk 0557 (worktree == index; no untracked, no duplicate numbers; 0556 absent by #745's stated reservation).
  "ADR-0557" in HANDOFF.md x2, SESSION-LOG.md x3. pyproject 1.0.309 in HANDOFF's top section x2.

## (e) tests + statics — DONE, PASS (one pytest process at a time; PYTHONPATH=<wt>/src proven: resolves to /tmp/.../wt/747/src/schedule_forensics/__init__.py; without it -> main tree)
- tests/test_state_docs.py: 5 passed in 0.26s | tests/test_standing_rules.py: 7 passed in 0.23s
- tests/audit/test_audit_20260923_doc.py: 1 passed, 16 xfailed (the pass = DOC-014, the kickoff closing-line pin) | _tst.py: 12 xfailed | _cpm.py: 50 xfailed in 53.59s
- tests/engine/test_actual_start_floor_own_calendar.py 4 passed | test_chain_acumen_reference.py 3 passed | test_evm_acumen_reference.py 6 passed
- tests/guards/test_precommit_blocklist.py: 98 passed in 27.69s
- (file list = `grep -rlE 'HANDOFF|SESSION-LOG|LESSONS-LEARNED|NEXT-SESSION-PROMPT|HANDOFF-ARCHIVE' tests` -> 9 files, all run)
- `ruff check --no-cache .` -> All checks passed! (rc 0, ruff 0.16.9); `ruff format --check --no-cache .` -> 1474 files already formatted (rc 0)
- Instrument untouched: `git ls-files -s | sha256sum` 6a97bfaf… before and after; worktree == index; status hash unchanged.
- Red-before-green in a SANDBOX COPY (747-verify/sandbox: src docs tests tools pyproject copied; PYTHONPATH=sandbox/src):
  control 5 passed + DOC-014 passed; HANDOFF:=87396bdc -> FAILED test_handoff_references_latest_adr + test_handoff_top_section_pins_the_current_pyproject_version;
  HANDOFF stacked (#747 section kept as a 2nd "# (prior)") -> FAILED test_handoff_stays_one_pass_readable; SESSION-LOG:=87396bdc -> FAILED test_session_log_references_latest_adr;
  NEXT-SESSION:=87396bdc -> FAILED test_a0923_doc_014_…; restored -> 5 passed.

## extra spot checks (beyond the brief; one process at a time) — all green, instrument unchanged (ls-files -s sha 6a97bfaf… after)
- tests/lodestar/test_lodestar_pyz.py 36 passed (archive still current/byte-identical with the merged src); tests/web/test_docs.py 5 passed;
  tests/audit/test_audit_20260923_cui.py 4 xfailed, _imp.py 9 xfailed, _web.py 5 xfailed.
- `git ls-remote origin`: refs/heads/main = 676ee840 (main has NOT moved; MERGE_HEAD is current), refs/heads/claude/modest-bell-r39bw3 = 87396bdc.
- Index vs main: 8 paths, all .md — no blocked extension staged relative to main.

## Testimony checked (merger's return)
- "HANDOFF.md byte-identical to #745's" TRUE (H2). "archive lines 3-175 match bb33bd23's section exactly, apart from the demoted heading" TRUE (H0, whole-file).
- "H1-H11 in archive lines 3-220" TRUE (section 3..220, next heading 221). "S1-S9 lines 20935-21063" TRUE. "L1-L5 lines 438-533": runs start 438/507/512/524/529, last run ends 536 — immaterial imprecision.
- "differs from main only in 8 documents" TRUE. Order "#744, #745, #747" / "#747, #745, 12-03" TRUE. Tests + ruff figures: all reproduced exactly.

## ISSUES (not (b)/(c) defects: no correction lost or misplaced, no #745 sentence altered) — consequences of the chosen order + of #745's verbatim text
I1 (broken ref) SESSION-LOG.md:21065 "#744 was squash-merged … from its third unfinished snapshot (the entry above)" — the entry above is now #745's XER entry (heading at 21043), not #744's (20932).
I2 (broken ref) LESSONS-LEARNED.md:465-466 "The entry below records the first ("at 00:35Z" for 00:15:06Z)" — the entry below is #745's (472); the "at 00:35Z" record is in the 12-03 entry (555).
I3 (misdirects) SESSION-LOG.md:21008 "the entry of 2026-12-04 below says how" and :21041 "the entry of 2026-12-04, below" — two 2026-12-04 entries below; the nearer (21043) is #745's.
I4 (misdirects) LESSONS-LEARNED.md:534 "(the entry of 2026-12-04, above)" — two 2026-12-04 entries above; the adjacent (472) is #745's.
   The alternative order (log #744,#747,#745; lessons #745,#747,12-03) would keep I1-I4 intact but breaks append-only/newest-first by landing order. A fix is a lead call: name the target entry in #747's own five sentences.
I5 (stale once #747 lands) HANDOFF.md:14-18 (#745's live, session-injected text, left verbatim as (c) requires): "`main` carries three unfilled placeholders … `@@GATE@@` in the handoff section this rotation moved to the top of HANDOFF-ARCHIVE.md (verbatim …) … **not filled here**" —
   in the merged tree the placeholders count 0/0/0 (archive, log, ADR-0555) and the archived section is the corrected one (H1). Lead/operator call.
(pre-existing on main, not introduced by the merge: #745's HANDOFF/kickoff still call #745 a "draft pull request".)

## VERDICT: PASS-WITH-ISSUES — (a)-(e) all pass with red-before-green shown; I1-I5 are reference/staleness issues for the lead to rule on.
Evidence files: 747-verify/{sections.py,mutants.py,locate747.py,locate745.py,locate-index.txt,pytest/*.txt,ruff-*.txt,blobs/}
(sandbox removed after the red runs; it had been restored to control first)
