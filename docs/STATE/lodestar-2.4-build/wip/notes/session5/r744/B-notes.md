# B-notes — R744-B, the writer (applies the rulings, runs the gate, fills the three markers)

Started 2026-12-04T05:54:46Z (date -u in this command). Worktree /tmp/claude-0/s/681654402863/scratchpad/wt-744 = bb33bd23, branch
claude/modest-bell-r39bw3, `git status --short` 0 lines at start. My probes and logs: /tmp/claude-0/s/681654402863/scratchpad/r744/b/.
(WORKING NOTES, kept as I go so that a restart loses nothing; the summary sections are written last.)

## 0. Log of steps (clock read in the command that wrote each line)

- 05:50Z read R744-B.md, R744-COMMON.md, A-notes.md (594 lines), RULINGS.json (54 entries, all read in b/rulings_readable.txt),
  the evidence README and fix-and-gate-workflow.js.txt (L1-L9), STAGE-RULES.md, the full-gate skill, HANDOFF.md and ADR-0555 whole.
- 05:51:37Z-05:52:41Z my own API reads (b/api/*.json, times in b/api/READ-TIMES.txt): pulls/744, issues/744/events, git/commits x2,
  check-runs and check-suites on 2067c991, actions/runs for 2067c991 / bb33bd23 / 0e2dd346 / b09bcf17 / a9ff8845, the jobs of
  CI #2096, #2094, #2093, #2091, #2089 and installer-smoke #876, #875, the macOS job's annotations, the floor job's log of #2089,
  pulls/738, issues/738/events, the repository activity, branches/main, the open pulls.
- 05:53Z b/apply.py --dry: 54 entries, every `old` found exactly once, 47 with a `new`, 0 problems.
- 05:54:32Z b/pristine_2fe49955/src = `git archive 2fe49955 src` (LODESTAR_PRISTINE_SRC; VERSION 2.2.2 read).
- 05:54:46Z UNTOUCHED-MAIN BASELINE started in the worktree BEFORE any edit (HEAD bb33bd23, clean): b/gate/pristine/known_reds
  (the three modules that hold the five known container reds) then b/gate/pristine/doc_tests (A's 45 document-reading files).
- 05:54:34Z-05:54:50Z known_reds on UNTOUCHED main (tree file: HEAD bb33bd23, status 0 lines, empty diff): exit 1,
  "5 failed, 62 passed in 14.78s" — exactly the five container reds (pdfdetach x2; caption box [3] and [40] at
  495.978 > 496.5; panelkit click [jarvis] "[20, 19] / assert 2 == 1").
- 05:55:56Z re-read pulls/738: head moved to 60ef7fab (pushed 05:55:16Z, 51 commits). The rulings' texts are dated readings at
  ddecafcb / events, so they stay true as dated readings.
- 05:56:30Z F08 probe re-run (b/probes/f08.out): a 4-pt bar mid-chart -> three runs; at the chart's LEFT or RIGHT edge -> None
  (ONE date without a place is enough). 05:56:36Z-05:57:36Z N13 probe re-run (b/probes/n13.out): start beside / inside
  11,331 / 827; finish 10,437 / 1,721; bars with runs 6,084 + 6,074.
- 05:58:09Z-05:59:47Z N10 probe on the worktree (b/probes/n10_wt.out, .json): 648 slides, 20,281 labels beside a shape,
  4,167 with a check, judge ONE fault (label_not_by_own_shape, timeline-056 item 0, 7.7355 / 8.2175 pt), replica 1 / 0,
  2 texts not matched (timeline-017 label 46, compare-115 label 7). 05:59:47Z-06:01:15Z on 2fe49955 (b/tree_2fe49955 from
  git archive): 20,533 / 4,138, the same label at the same two distances, replica 1 / 0, 2 texts not matched
  (timeline-149 label 44, compare-320 label 28). EQUAL to the ruling's figures [25].
- 2026-12-04T06:02:49Z (this line) waiting for b/gate/pristine/doc_tests (A's 45 files on untouched main; started 05:54:50Z) before any edit.

## 1. Facts I read myself from the REST API (b/api/, 05:51:37Z-05:52:41Z; #738 again 05:55:56Z)

- pulls/744: closed, merged, merged_at 2026-12-04T03:51:43Z, merged_by = the pull request's author = the repository's owner
  (type User): the operator. merge_commit_sha bb33bd231c16cbaf67ad0b0e57f769260211d6ad. head 2067c991 (claude/zealous-hamilton-4ldkzt),
  base main @ 2fe49955, 5 commits, 60 changed files. Title still "... (WIP - close-out in progress)"; body still says
  "Status 2026-12-04 02:15Z — still a work in progress; do not merge." and "WORK IN PROGRESS — the close-out commit is still to come.
  Not ready to merge."
- issues/744/events: ready_for_review 03:51:38Z; merged 03:51:43Z; closed 03:51:43Z; head_ref_deleted 03:51:46Z.
- git/commits: squash bb33bd23 tree 86161b14bd60dc042f99f6e1caa0de64a97cb883, ONE parent 2fe49955, committer GitHub (web-flow) 03:51:43Z,
  verified; head 2067c991 tree 86161b14... (IDENTICAL tree), parent 0e2dd346, committed 02:13:54Z.
- check-runs on 2067c991: 11, all completed/success; the LAST is "check" 03:51:11Z-03:51:15Z; test (3.11) to 03:51:08Z;
  test (3.13) to 03:21:06Z; floor to 02:54:41Z; browser to 02:42:04Z; installers windows 02:18:58Z, linux 02:14:51Z;
  3.10 ubuntu / macos / windows 02:15:02Z / 02:15:33Z / 02:16:27Z; cui-guard 02:14:35Z. Merged 28 s after the last check
  (03:51:15Z -> 03:51:43Z). "03:51:25Z" (L9) is in NO API field.
- runs on 2067c991: CI #2094 (run 47249972412, pull_request) success; installer-smoke #875 (run 47249972432) success.
- main's own runs for bb33bd23: installer-smoke #876 (run 47262302129, push) success, ended 03:55:17Z; CI #2096 (run 47262301969,
  push) completed/success, updated 05:18:22Z — nine jobs, all success: cui-guard 03:52:13Z, 3.10 ubuntu / macos / windows
  03:52:39Z / 03:53:00Z / 03:53:34Z, floor 04:26:39Z, test (3.13) 05:12:01Z, test (3.11) 05:13:48Z, check 05:13:51Z-05:13:55Z,
  browser 05:18:21Z (the last). branches/main = bb33bd23.
- CI #2093 (run 47241723226) on 0e2dd346: created 01:15:08Z, cancelled (updated 02:14:18Z): floor, test (3.13), browser,
  cui-guard, 3.10 ubuntu and windows success; 3.10 macOS cancelled 01:30:12Z, no step ran, annotation "The job was not
  acquired by Runner of type hosted even after multiple attempts"; test (3.11) cancelled 02:14:17Z; check cancelled.
  installer-smoke #874 success.
- CI #2091 (run 47231715250) on b09bcf17: failure (floor, test (3.13), test (3.11) failed; check skipped).
  CI #2089 (run 47221944111) on a9ff8845: cancelled; its floor job failed at 23:23:48Z; its log (b/api/floor_2089.log)
  lists four FAILED at 23:23:45Z: DOC-014, the wheel lockstep, the two state-doc guards.
- pulls/744/commits: 5038c56d 2026-12-03T22:41:02Z; a9ff8845 22:52:29Z; b09bcf17 23:55:12Z; 0e2dd346 2026-12-04T00:59:13Z;
  2067c991 02:13:54Z. Pushes (activity): 22:52:34Z, 23:55:15Z, 00:59:20Z, 02:13:57Z; pr_merge 03:51:43Z; branch deleted 03:51:46Z.
- #738: open, draft; renamed 04:19:57Z ("WIP — do not merge: LODESTAR 2.5.0 — ..."); pushes after 4838ff34 (00:09:54Z): 02:16:34Z
  (-> 6b60a180), 03:54:43Z, 04:01:19Z, 04:01:36Z, 04:02:04Z, 04:19:56Z (-> e2a21b07), 04:23:53Z, 04:27:44Z (-> ddecafcb) = eight;
  head at 05:55:56Z: 60ef7fab (pushed 05:55:16Z). Open pulls at 05:51:43Z: #738 only.

## 2. Tree facts I confirmed myself (worktree = bb33bd23, clean; #738's checkout read-only in place)

- All 54 `old` texts are in their files exactly once (b/apply.py --dry).
- F03: the twelve places hold at their lines; white on C55A11 = 4.3347 (computed). F13: session_payload.py FORMAT = 2,
  FORMATS = (1, 2). F14: src/schedule_forensics/lodestar/shortcut.py::ensure exists; lodestar/ holds no shortcut.py.
- X10 / X11: 2fe49955:lodestar/LODESTAR.pyz = 1,232,094 bytes; bb33bd23's = 1,275,244 bytes, sha-256 5dd622eb...ff95f.
- N16: the bold marks are in 2fe49955's README:10 and USER-GUIDE:299. N12: ADR-0554:155 "For #738's LODESTAR 2.4 README".
- N11 / F10 / F16 / N06 (on #738's checkout, git log / diff read-only): 639840f..3262dfc = ONE commit (2026-12-02T19:32:58Z),
  38 names; none of them changed 3262dfc..6b60a180 (24 other files did); 6b60a180 was #738's head at the merge; e2a21b07 =
  merge of main @ bb33bd23 (04:16:17Z); CONTRACT.md has stage D1b; the D1 notes are dated 2026-12-01 / 2026-12-02.
- F12: tests/reports/test_onepager_window.py:121 ("cut at it") and :552 ("run past the date window").
- F09: `whose_pdf` — the worktree's only hit is the ADR line; on #738 no such file, four mentions in notes.
- Inks (F04 / F05 / F11 / F15): 2fe49955's sheets set --accent-contrast / --panel inside a bar; exporters set white;
  the sheets' own comments define the dark candidate and --ink-darkest as the rulings say. (A's inks log, not re-run by me:
  70 pairs, 42 where #000000 would contrast more.)

## 3. The rulings' `new` texts — what I checked before applying (figures mine unless marked carried)

- 06:02:31Z UNTOUCHED-MAIN BASELINE of A's 45 document-reading test files (b/gate/pristine/doc_tests.log; HEAD bb33bd23,
  status 0 lines, empty diff): exit 0, "834 passed, 5 skipped, 106 xfailed in 457.11s (0:07:37)". Skips: two
  test_loopback_allowlist cases (by design) and the MPXJ pin's tree-equality leg x3 (the pin is not in this shallow clone).
- F07 re-run by me (a/f07_probe.py ON 06:03:03Z-06:03:41Z, OFF to 06:04:17Z; b/probes/f07_on.json, f07_off.json, f07_on.read2,
  f07_on.rule, f07_conn.out): 324 Compare slides, 6,736 bars, three runs 6,074, fallback 662 = 252 / 263 / 147 (142 a current
  bar); a side fits the chart 133, none 9; the rule's own two tests pass on a side for 0 of 142; label box on no ink 9
  (024, 058, 095, 138 x3, 174, 192, 218), with the halo 4 (024, 058, 095, 218); own prior shape past the bar's end 1.7285 /
  0.7444 / 0.6161 pt; compare-058 row end 0.8876 pt left of the bar; compare-192 nearest ink 0.0 pt; switch off: 024, 058,
  095, 218 (and 138 x3, 174) on rows of their own too, 192 not. EQUAL to ruling [26]. A reproduction with A's instrument, not
  an independent one.
- N10: section 0 above (equal to [25]). A reproduction with A's instrument.
- F02's mutation, my own scratch copy (b/mut_tree = git archive bb33bd23 without the intake; 06:07:58Z pristine "2 passed in
  0.47s"; 06:08:04Z one word of a docstring changed, src/schedule_forensics/reports/pptx.py "white gives 4.34" -> "4.33":
  tests/installer/test_installers.py::test_embedded_wheel_is_in_lockstep_with_the_source_tree FAILED and
  tests/lodestar/test_lodestar_pyz.py::test_committed_pyz_is_byte_identical_to_a_fresh_build FAILED, "2 failed in 0.52s").
- The audits (read in place): numbers 16 = wrong 2 / unsupported 3 / imprecise 10 / nit 1; prose 18 = wrong 1 / imprecise 8 /
  unsupported 1 / nit 8; every finding's file is one of the eight documents. verdicts-numbers.json: CONFIRMED 10, PARTIAL 3,
  REFUTED 3 (N07, N08, N09). verify-prose-NOTES.md: verdicts for ten (F01, F03, F04, F05, F07, F11, F12, F14, F15, F16).
  README: the workflow "was stopped at 03:59Z"; the prose verifier "stopped unfinished".
- The tallies over the 31 (A's table, recounted by me): APPLY 18 (F01 F03 F04 F05 F06 F08 F10 F11 F12 F13 F14 F15 F18 N01
  N11 N12 N15 N16), APPLY-PARTLY 11 (F07 F09 F16 N02 N03 N04 N05 N06 N10 N13 N14), left 2 (F02, F17); fallen 3.
- The operator's ruling: read by me in the lead's transcript ON THIS MACHINE (64b0f906-....jsonl, first timestamp
  04:07:49Z): the user message of 2026-12-04T04:25:38.102Z, "... do what you recommend." So "04:25Z" is read, not carried.
- "the transcript of the session that closed the release out is not on this machine": the only transcript under
  /root/.claude/projects/-home-user-.../ is 64b0f906-... (from 04:07:49Z); L7 names the earlier session's file
  (1cbea650-...jsonl), which is not there. TRUE.
- The evidence directory is committed on #738 (050974ff, 2026-12-04T04:01:17Z; in origin/claude/nice-fermi-vwsjau). TRUE.
- lss-start-date / lss-finish-date: src/schedule_forensics/web/static/lodestar_slide.js is the only file under src/ (grep).
- ci.yml: concurrency group per ref with cancel-in-progress: true — "cancelled by the next push" is the configuration's
  effect (run #2093 updated 02:14:18Z, the push 02:13:57Z).
- API compare 5038c56d...2067c991 (r744/cmp_5038c56d_2067c991.txt): 23 files = 9 documents, lodestar_shell.py, its two pins,
  the archive, pyproject.toml, nine installers. commits/2067c991 (a/commit_2067c991.json): 7 files, all documents.
- L3, L4, L8 as the texts give them match the facts file line for line (fix-and-gate-workflow.js.txt:26, :27, :31); they
  stay attributed to the lead's record (NOT READ at their source by me).
- Lessons: "at 00:35Z" for 00:15:06Z stands in the 2026-12-03 entry (LESSONS:498 before the edit). Kickoff: the earlier
  sections use "— MERGED as `<sha>`".

## 4. Applied (06:09:26Z, b/apply.py --write): 47 entries with a `new`, every `old` found exactly once, 0 problems

- 46 as RULINGS.json gives them; ONE with my override (b/overrides.json), entry [41] X20, the lessons entry's fourth bullet:
  "eight pushes old at the correction" was already false when I applied it — #738 had TEN pushes after 4838ff34 by 06:08:36Z
  (API activity, b/api/activity_738_b.json: 02:16:34Z, 03:54:43Z, 04:01:19Z, 04:01:36Z, 04:02:04Z, 04:19:56Z, 04:23:53Z,
  04:27:44Z, 05:54:04Z, 05:55:15Z; head 60ef7fab). Written as a dated reading: "eight pushes old when the correction read it
  again (05:10Z) and ten an hour later". In the same entry "two runs of about 80 seconds" -> "... each" (A's runs 83 s and
  76 s; mine under load 96 s and 87 s).
- Two edits of my own on top: (a) ADR header line 8 re-wrapped ("v1.0.307" on a line of its own): F10's "D1b" had made it
  122 characters; no test reads the line (grep "Built on" / "Ships" in tests/ and tools/: nothing). (b) HANDOFF "The merge
  of #744 (read through the API, 2026-12-04 04:28Z to 05:31Z)" -> "... to 05:52Z": my own reads of every field of that
  paragraph, 05:51:37Z-05:52:41Z, equal to A's.
- NOT applied (5, `new` null): F02 and F17 (left, with reasons, A-notes), N07, N08, N09 (refuted; stay). M1, M2: mine to fill.
- The tallies 18 / 11 / 2 (ADR, log) and 18 / 11 / 1 / 1 (lessons) stand: my override changes no ruling's verdict.
- After the write: `git status --short` = the eight documents and nothing else; HANDOFF.md 20,858 bytes then, one
  "# (prior)" heading; no new line over the file's width except headings (single lines by form).

## 5. The gate (in progress; b/gate/)

- 06:10:48Z-06:11:05Z collect-only: "8568 tests collected in 15.74s" (b/gate/collect.txt), 616 files.
- 06:11:44Z-06:12:03Z statics on the corrected tree, markers standing (b/gate/statics1/SUMMARY.txt; diff sha-256 10c6c8b1...):
  ruff check . exit 0 under 0.16.9 and 0.16.10 ("All checks passed!"); ruff format --check . exit 0 under both ("1472 files
  already formatted"); python -m mypy src/ exit 0 ("Success: no issues found in 190 source files"); bandit -q -r src exit 0
  (nosec warnings only); node --check per file 69 of 69 (node v22.23.5).
- 06:12:33Z the suite started: 15 chunks that partition the 616 files / 8,568 tests (b/gate/chunks.json, b/gate/cNN_*.files),
  ONE process at a time, niced, b/run_gate.sh -> b/run_chunk.sh, logs b/gate/logs/. The worktree is FROZEN until it ends.
- Document-reading tests: A's 45 files; my own grep (69 files naming a document or any .md; 31 tree walkers) adds none that
  reads one of the eight (b/gate/doc_readers_grep.txt, walkers.txt).
- (this line 2026-12-04T06:13:35Z)
