# A-notes — R744-A, the re-deriver (READ-ONLY on the worktree)

Started 2026-12-04T04:31:35Z (date -u in this command). Worktree /tmp/claude-0/s/681654402863/scratchpad/wt-744 = bb33bd23
(branch claude/modest-bell-r39bw3), clean at start. My probes: /tmp/claude-0/s/681654402863/scratchpad/r744/a/.
Every time below was read from the clock or from an API field in the command that produced the line.

## 0. Facts read from the REST API by me (gh api, 04:28Z-04:31Z on 2026-12-04)

- pulls/744 (04:28:24Z): merged true, merged_at 2026-12-04T03:51:43Z, merged_by the operator's account, merge_commit_sha
  bb33bd231c16cbaf67ad0b0e57f769260211d6ad, head 2067c99198d3f576f6676abcf9ef7e4f649ee9e1 (claude/zealous-hamilton-4ldkzt),
  base main @ 2fe49955, 5 commits, 60 changed files, title "LODESTAR 2.4.0: a bar's dates stand at the bar (WIP -
  close-out in progress)", draft false at the read.
- issues/744/events (04:28:58Z): ready_for_review 03:51:38Z (the operator's account); merged 03:51:43Z (bb33bd23); closed 03:51:43Z;
  head_ref_deleted 03:51:46Z.
- git/commits (04:28:30Z): squash bb33bd23 tree 86161b14bd60dc042f99f6e1caa0de64a97cb883, one parent 2fe49955,
  committer "GitHub" <noreply@github.com>, author the operator's account, date 03:51:43Z, verified true; head 2067c991 tree
  86161b14bd60dc042f99f6e1caa0de64a97cb883 (IDENTICAL), parent 0e2dd346, committer date 02:13:54Z.
  The squash message ends "Co-authored-by: Claude <noreply@anthropic.com>" and each of the five bullets carries
  "Co-Authored-By: Claude <noreply@anthropic.com>": a product name, no model version (matters only if a document
  were to say "the squash message carries no model name" - whoever writes that sentence must read the message).
- commits/2067c991/check-runs (04:28:41Z): 11 check runs, all completed / success: check (03:51:11Z-03:51:15Z),
  browser (measured-box proof) (to 02:42:04Z), floor (declared minimum) (to 02:54:41Z), lodestar on Python 3.10
  ubuntu / macos / windows (to 02:15:02Z / 02:15:33Z / 02:16:27Z), test (3.11) (to 03:51:08Z), test (3.13) (to
  03:21:06Z), cui-guard (to 02:14:35Z), installer-smoke's linux (to 02:14:51Z) and windows (to 02:18:58Z).
  check-suites: CI's suite 127783012207 completed/success, updated_at 03:51:16Z; installer-smoke's 127783012281 success.
- actions/runs?head_sha=2067c991 (04:28:52Z): CI #2094 (run 47249972412, pull_request) success, updated 03:51:16Z;
  installer-smoke #875 (47249972432) success, updated 02:18:58Z.
- actions/runs?head_sha=bb33bd23 (04:28:52Z): CI #2096 (run 47262301969, push) IN PROGRESS; installer-smoke #876
  (47262302129) success (linux to 03:52:32Z, windows to 03:55:16Z). Jobs of #2096 at 04:28:58Z: cui-guard success,
  floor success (04:26:39Z), lodestar on Python 3.10 x3 success, test (3.11) / test (3.13) / browser IN PROGRESS;
  the aggregate "check" job not listed yet (8 jobs).
- **NOT REPRODUCED: "check_suite completed 03:51:25Z"** (LEAD FACT L9; the memory note's "18 seconds after"). The REST
  fields say: the check run "check" completed 03:51:15Z, CI's suite and run updated_at 03:51:16Z. By these fields
  #744 was marked ready 22-23 s and merged 27-28 s after CI went green. 03:51:25Z may be a webhook's delivery time;
  I could not read it anywhere.
- pulls/744/commits (04:30:56Z): 5038c56d 2026-12-03T22:41:02Z; a9ff8845 22:52:29Z; b09bcf17 23:55:12Z; 0e2dd346
  2026-12-04T00:59:13Z; 2067c991 02:13:54Z (= L1). compare 0e2dd346...2067c991: 7 files, all documents (HANDOFF +37/-8,
  LESSONS +17/-4, NEXT-SESSION-PROMPT +19/-8, SESSION-LOG +30/-8, USER-GUIDE +3/-1, ADR-0555 +135/-17, lodestar/README
  +17/-2 = 258 / 48). compare 5038c56d...0e2dd346 and 5038c56d...2067c991: the SAME 23 files (9 documents, the
  number's file, its two pins, the archive, pyproject.toml, nine installers).
- The five branch commits are ABSENT from this clone (git cat-file -e fails; the clone is shallow): everything about
  them here is the API's.
- pulls/738 (04:29:09Z): open, draft, head ddecafcb (updated 04:27:45Z), 49 commits, title "WIP — do not merge:
  LODESTAR 2.5.0 — native .mpp with field mapping, % complete shading, driving slack to a target Unique ID";
  compare main...claude/nice-fermi-vwsjau: ahead 49, behind 0, merge base bb33bd23. So #738 HAS merged main (local
  commit e2a21b07, 2026-12-04T04:16:17Z, "Merge main @ bb33bd23 ...") and IS retitled 2.5.0. Its head moves every few
  minutes (another session is pushing): a document must not pin "its head" without the reading's time.
- Open pull requests at 04:29:09Z: #738 only (the correction's own pull request did not exist yet).


## 1. Verdict vocabulary used in RULINGS.json

- APPLY: the finding stands as the auditor / the earlier verifier wrote it; "new" is the exact replacement.
- APPLY-PARTLY: the finding stands in part, or its offered fix is itself untrue / overtaken; "new" is MY replacement.
- DROP: the finding does not stand, or the only true action is to leave the sentence; "new" is null (nothing to apply).
- EXTRA (id X..): no audit covered it, the facts require it; "new" is the exact replacement.
- MARKER (id M..): one of the three markers; "new" is null - R744-B fills it with the gate that RAN.
An entry's "old" is verbatim from the bb33bd23 file and occurs exactly once in it (checked by the generator, a/build_rulings.py, on every run).
Where two findings fall on the same sentence they are ONE entry (id "F16+N06" etc.) so that no two spans overlap.

## 2. Findings re-derived (my own checks; every figure below is mine unless marked "testimony")

### F07 (the one that claims a NEW measurement) - REPRODUCED IN PART -> APPLY-PARTLY
Probe: a/f07_probe.py (my own obstacle list from the layout's fields + the committed glyph tables; no oracle), reader
a/f07_read2.py, rule decomposition a/f07_rule.py, geometry a/f07_conn.py. Switch ON run 04:37:29Z-04:38:02Z (31.3 s),
switch OFF run 04:42:37Z-04:43:08Z (29.0 s). Tree measured: the worktree (asserted in the probe: both imports under it).
- Counts reproduce the ADR's: 324 Compare slides, bars 6,736 (182 ghost-only), three runs 6,074, fallback 662 = left 252 /
  right 263 / rows of its own 147 (142 a CURRENT bar, 5 ghost-only), inside 0. (662 / 6,736 = 9.83 %: F06's figure too.)
- Width control: my label width = the layout's label_width on 140 of 140 one-line labels.
- Of the 142: for 133 a side fits the chart (measured from the bar's end), for 9 none does.
- THE RULE'S OWN TWO TESTS (place_label steps 1 and 2, read from a spy on its arguments, f07_rule.py): on NONE of the
  142 do both tests pass on a side; on ALL 133 with a side that fits the chart the item's own row reaches PAST the bar
  on that side (its prior shape, that shape's reserve, or its move's connector). So Decision 3's "only when neither
  side has room" is true in the rule's sense for all 142 - "room" = the row ends there with the current shape AND the
  label fits the chart.
- Set beside the bar all the same (3 pt off, its check first), in the layout as drawn:
  124 labels would stand on ink (own prior shape / connector, another item, a link);
  9 would touch none (label box, zero clearance allowed, halo ignored): compare-024 item 27 R, -058 item 3 L,
    -095 item 14 R, -192 item 5 R, -218 item 22 L (= the auditor's five) AND -138 items 6, 39, 54 L, -174 item 95 L;
  the four the auditor does not name would stand directly under their own move's connector (its line 0.84 pt above the
    label's box in -138, 0.12 pt in -174: inside the 0.21-em halo);
  -192: the label would START exactly at its prior diamond's tip (0.0 pt; the halo is on it);
  with the halo free too: FOUR - 024 R (own ghost BAR 1.7285 pt past the bar's end, text 7.39 pt clear), 095 R
    (ghost bar 0.7444 past, 8.82 clear), 218 L (ghost DIAMOND's tip 0.6161 past the bar's start, 2.38 clear), 058 L
    (4.66 clear; the ghost diamond's INK starts 1.6645 pt INSIDE the bar - nothing is drawn on that side; the row's
    "left" is 0.888 pt left of the bar, the diamond's reserve: the ADR's "0.9 pt" holds).
- "a side free of all ink on their row" (the auditor's words) is true of compare-058 ONLY.
- Switch off (in memory): 024, 058, 095, 218 are on rows of their own too; 192 is not. HOLDS.
- "The rule is 2.2's": place_label's two side tests are byte-identical at 2fe49955 and bb33bd23 (AST segment diff: the
  release adds only the parameters "under" and "inside").
- NOT READ: the auditor's scripts free_side2.py / five_off.py (they are in no tree I can reach): why its measure leaves
  out -138 and -174 is my inference (a connector counted as ink at the label's height), not a reading.

### F01 / N01 / N02 / N15 (three snapshots, not two) - CONFIRMED -> APPLY
API (04:30:56Z and 04:48:20Z, commits/<sha>): five commits. 5038c56d 22:41:02Z = 38 files (archive 1, src 14, tests 23);
a9ff8845 22:52:29Z = 6 (2 documents, the archive, 1 src, 2 tests); b09bcf17 23:55:12Z = 10 (9 documents, pyproject.toml);
0e2dd346 00:59:13Z = 13 (4 documents, 9 installers); 2067c991 02:13:54Z = 7 documents and nothing else. So the nine
installers were built ONCE on the branch (0e2dd346), the archive last at a9ff8845, and nothing was rebuilt afterwards:
SESSION-LOG's "then the close-out (the finished documents and ADR; the wheel and the nine installers once more ...)"
names a commit that never existed, and HANDOFF's / SESSION-LOG's "the last rebuild (archive, wheel, nine installers)"
a step that never ran.

### F02 (staleness "is not the reason") - REFUTED AS OFFERED -> DROP (the sentence stands; F03 and F12 change it)
- The offered parenthesis "this pull request rebuilds the archive, the wheel and the nine installers last in any case"
  is false of what happened (see F01: no rebuild after 0e2dd346; merged at the third snapshot).
- The clause it would strike is TRUE, by execution (a/tree, my scratch copy; 04:54:05Z-04:54:08Z): pristine = 16
  passed; ONE word of a docstring under src/ changed (reports/pptx.py:193 "4.34" -> "4.33") =
  tests/installer/test_installers.py::test_embedded_wheel_is_in_lockstep_with_the_source_tree FAILED and
  tests/lodestar/test_lodestar_pyz.py::test_committed_pyz_is_byte_identical_to_a_fresh_build FAILED. CI said the same
  on a9ff8845 (floor job's log, 23:23:45Z: "embedded wheel is STALE vs source").
  => In THIS documents-only correction none of the twelve places can be touched: an edit under src/ forces a rebuild.
- What F02 gets right (the two places under tests/ make nothing stale; the notes are layout output) is already in
  the sentence ("and the two notes are part of the layout, so a new wording has to follow the switch") or carried by
  F03's new sub-bullet. NOT re-derived: its "switch-off windowed layouts equal main's, note included; 6 of 6 exports
  byte-identical" (its scripts are in no tree I can reach) - not needed once the fix is dropped.

### F03 (a twelfth place) - CONFIRMED -> APPLY (four documents)
All eleven cited places hold at bb33bd23 at the cited lines; the twelfth is
tests/reports/test_onepager_painters.py:1417 ("G9's two inks left the orange at 4.34"). My WCAG arithmetic: white on
C55A11 = 4.334702 -> 4.33. Count now: twelve = two notes + two docstrings above them + six comments or docstrings (ten
under src/) + two under tests/. Of the six, THREE are docstrings (onepager_links.py:267-268 a class's, onepager.py:7-8
the module's, pptx.py:193 a function's; read 05:36Z) and three are comments: the ADR's list says "six comments or
docstrings" (ADR:476) while HANDOFF:145 and SESSION-LOG:20957 said "six comments" - brought to the ADR's words in
the two rewritten sentences (no audit raised it). Twins: ADR 467 (+ the list's last sub-bullet), HANDOFF 143-148, SESSION-LOG 20957-20958,
NEXT-SESSION-PROMPT 44.

### F04 - CONFIRMED -> APPLY; F05 / F11 / F15 - CONFIRMED -> APPLY (a/inks.py; logs a/inks_*.log)
On 2fe49955: .lss-label.is-in{fill:var(--accent-contrast)} (Dark #070B11, Bright #FFFFFF, Contrast #000000, Console
#02110F, print #FFFFFF), .op-label-in{fill:var(--panel)} (console #0E1522, daylight #FFFFFF, apollo #0C0F09, jarvis
rgba(7,25,40,.80)); the exporters: ink = _WHITE if p.inside else _INK. So "2.2 set white on every hue" is true of the two
exports and the three light views only. inks.py (my own CSS parser + WCAG arithmetic; control: reproduces the ADR's nine
per-view minimums; red control with one token broken: 1 "NOT best of three", 1 under 4.5): 70 hue-and-view pairs, the
token = the best of the three candidates on 70 of 70; the dark candidate is the LABEL ink in 3 of 9 views (Bright,
print, daylight) and the ink 2.2 set inside a bar in the six dark ones, where --ink-darkest resolves to that same ink;
pure black would contrast more than the ink set on 42 of 70 pairs (POLARIS console lane 1 #5B9CF0: #0E1522 6.4911
against 7.4585).

### F06 - CONFIRMED -> APPLY (my wording)
My probe: 662 of 6,736 Compare bars (9.83 %) keep ONE label with both dates after the name; the README's Timeline
bullet has the fallback clause, the Compare bullet has none. The README's pins (tests/lodestar/test_lodestar_surface_uid.py
:636-648, :657-661; test_lodestar_pyz.py:771-780, :1220) do not touch the sentence; a new README sentence must not
contain "2.2.2", "2.2.1", "2.2.0" or "2.1.0" (test_lodestar_surface_uid.py:639).

### F08 - CONFIRMED -> APPLY (a/f08_probe.py on the worktree)
place_runs: a 4-pt bar in mid-chart -> three runs (control); the same bar at the chart's LEFT edge, where the finish
date has a place beside it -> None (the one label); at the RIGHT edge -> None; a 200-pt bar at the left edge -> three
runs, the start date inside. ONE date without a place is enough: the title's "neither date" is narrower than the rule.
The title's clause stands on ADR line 1 only (grep of the tree); no test names it.

### F09 - CONFIRMED; N10 - see below (one merged ruling)
`whose_pdf`: the worktree's only hit is ADR:398; on #738's checkout (ddecafcb) no file of that name, four mentions in
notes (CONTRACT.md:145, wip/notes/D1-attack.md:128, D1c-verify.md:90 and :195).

### F10 - CONFIRMED -> APPLY
#738's CONTRACT.md:537 has stage D1b (D1's painters (five), contrast ink (G9)); notes D1b-P1.md and D1b-P2.md exist
there; ADR line 8 names D1 and D1c only while HANDOFF:5 and SESSION-LOG:20936 name all three.

### F12 - CONFIRMED BY MUTATION -> APPLY (a/tree; 04:54:08Z-04:54:22Z)
M2: the Timeline note without "cut at it" -> tests/reports/test_onepager_window.py:121 StopIteration (1 failed, 14
passed). M3: the Compare note without "run past the date window" -> :552 StopIteration (1 failed, 14 passed).
M4 (control): the QUOTED words reworded ("each item keeps ...", "every item and move keeps ...") -> 15 passed.
grep of the whole tree for the quoted words: src (onepager.py:3102, :3209; onepager_compare.py:1537) and the archive only.

### F13 - CONFIRMED -> APPLY (three documents)
reports/session_payload.py: FORMAT = 2, FORMATS = (1, 2), record_format() = 2 with the Unique ID column else 1
(:63-64, :109-112); pinned by tests/lodestar/test_lodestar_surface_uid.py:652-663.

### F14 - CONFIRMED (nit) -> APPLY (two places)
lodestar/ holds LODESTAR.bat, LODESTAR.command, LODESTAR.pyz, README.md, lodestar.sh; def ensure is
src/schedule_forensics/lodestar/shortcut.py:260.

### N07 / N08 / N09 (the DOC-014 time) - STAY REFUTED, with one half NOT READ BY ME -> DROP (leave the three sentences)
- CI's half, read by me (API 04:49:35Z + the job's log): CI #2089 = run 47221944111 (pull_request, head a9ff8845);
  job "floor (declared minimum)" 144666194780: step "Tests at the declared floor" failed 23:23:48Z, job completed
  23:23:52Z; its log at 23:23:45Z: "FAILED tests/audit/test_audit_20260923_doc.py::test_a0923_doc_014_... -
  AssertionError: 'Highest ADR 0554. Version 1.0.306.' (tree: ADR 0555, version 1.0.306)" - one of FOUR failures (with
  the wheel's lockstep and the two state-document guards). "23:24Z" holds.
- The writer's half, 22:57Z: NOT READ. The first writer's transcript (wf_c43354be-0f6/agent-a30262d5be091e919.jsonl) and
  its notes (W-NOTES.md) are not on this machine (the lead's transcript here begins 2026-12-04T04:07:49Z; the earlier
  session's scratchpad is gone). The auditor's window ("between 22:57Z and 23:00Z") and the earlier verifier's reading
  (22:57:14Z / 22:57:45Z) both put the finding before CI's report; nothing I could read contradicts "22:57Z" or
  "27 minutes" (23:24Z less 22:57Z).

### N11 - CONFIRMED -> APPLY
#738's checkout: git log 639840f..3262dfc = ONE commit, 3262dfc4, 2026-12-02T19:32:58Z; git diff --name-only 639840f
3262dfc = 38 names = exactly the 38 files of 5038c56d (API); git log 3262dfc..6b60a180 -- <the 38 names> prints
nothing. The stage notes on #738 are dated 2026-12-01 and 2026-12-02 (earlier verifier; I read D1-measure / D1-L /
D1b-P1 / D1c-layout for their figures, not every note's date: the dates of the notes are TESTIMONY, the one commit is mine).
ADDED 05:09:29Z (read by me on #738's checkout at ddecafcb): the eleven D1 / D1b / D1c notes hold the dates 2026-12-01
(D1-O, D1-R, D1-measure) and 2026-12-02 only, and were first committed 2026-12-02T01:27:13Z to 06:35:18Z. No note and
no commit of the stages is dated 2026-12-03. The dates are no longer testimony: N11 is CONFIRMED by my own reading.

### N12 - CONFIRMED -> APPLY
docs/adr/0554-*.md, whitespace-normalised: "#738, which owns LODESTAR 2.4" 0 times; "For #738's LODESTAR 2.4 README"
once (line 155, under Consequences, which starts at line 150); "pull request #738 owns LODESTAR 2.4 and its driving
slack" once (line 139, Deliberately NOT done).

### N13 - CONFIRMED IN PART -> APPLY-PARTLY (the earlier verifier's text)
a/n13_count.py on the worktree (layout flags, 648 slides, 54.3 s): bars with three runs 12,158 (Timeline 6,084,
Compare 6,074); start beside / inside 11,331 / 827; finish 10,437 / 1,721. #738's notes: D1-L.md:105, D1-measure.md
:161-162, D1b-P1.md:60 say 11,332 / 826 and 10,436 / 1,722. So the finish pair fell too and the lesson leaves it out;
"Five ... fell" is the auditor's tally, the ADR's own count is four (start, finish, the air's slide, the name's air),
the timing apart. NOT re-run by me: the two air figures (65 emergency slides; 23 rows on 27 slides).

### N16 - CONFIRMED (nit) -> APPLY
git show 2fe49955:lodestar/README.md line 10 and :docs/USER-GUIDE.md line 299 read "labelled with its name and its
**start and finish dates**"; without the marks: no hit; DESIGN-SYSTEM.md:246 holds the second quotation in one bold span.

### More facts read from the API by me (04:48Z-05:01Z)
- repos/.../activity (05:00:32Z) - PUSH times: branch claude/zealous-hamilton-4ldkzt created 2026-12-03T22:52:34Z at
  a9ff8845; pushes 23:55:15Z (-> b09bcf17), 2026-12-04T00:59:20Z (-> 0e2dd346), 02:13:57Z (-> 2067c991); pr_merge of
  main 2fe49955 -> bb33bd23 at 03:51:43Z; the branch deleted 03:51:46Z. #738: 00:09:54Z (-> 4838ff34), 02:16:34Z
  (-> 6b60a180), 03:54:43Z (-> 00acb201), 04:01:19Z, 04:01:36Z, 04:02:04Z, 04:19:56Z (-> e2a21b07, the merge of main,
  committed 04:16:17Z), 04:23:53Z, 04:27:44Z (-> ddecafcb).
- issues/738/events (04:51:07Z): renamed 2026-12-04T04:19:57Z, from "WIP — do not merge: LODESTAR 2.4 — dates at the
  bar, native .mpp ..." to "WIP — do not merge: LODESTAR 2.5.0 — native .mpp with field mapping, % complete shading,
  driving slack to a target Unique ID". pulls/738 (04:51:02Z): open, draft, head ddecafcb, 49 commits.
- CI on the snapshots (05:00:15Z): b09bcf17 = CI #2091 (run 47231715250) failure: floor 144700361706, test (3.11)
  144700361808, test (3.13) 144700361807 failed; browser 144700361967, cui-guard, the three 3.10 jobs success; check
  skipped. 0e2dd346 = CI #2093 (run 47241723226, created 01:15:08Z although pushed 00:59:20Z; run_attempt 1) CANCELLED:
  floor success (01:54:27Z), test (3.13) success (02:07:37Z), browser success (01:47:41Z), cui-guard, 3.10 on ubuntu and
  windows success; 3.10 on macOS CANCELLED 01:30:12Z with the annotation "The job was not acquired by Runner of type
  hosted even after multiple attempts" (L5 holds, word for word); test (3.11) and check cancelled 02:14:17Z by the next
  push; installer-smoke #874 (47241722907) success. 2067c991 = CI #2094 (47249972412, created 02:14:02Z, attempt 1)
  success, installer-smoke #875 success.
- main's own runs for bb33bd23, read again 04:58:06Z: installer-smoke #876 success; CI #2096 STILL IN PROGRESS (floor,
  cui-guard, three 3.10 jobs success; test (3.11), test (3.13), browser not finished). R744-B must read it again.
- pulls/744 body (05:00:42Z): begins "> **Status 2026-12-04 02:15Z — still a work in progress; do not merge.** This
  branch holds five commits and none of them is the close-out." and line 3 "**WORK IN PROGRESS — the close-out commit
  is still to come. Not ready to merge.**" (L9's "its description said do not merge" holds).
- The operator's ruling for THIS correction: the lead's transcript on this machine holds the operator's message (origin
  "human") at 2026-12-04T04:25:38Z. Read there; it is the only source of that time I have.
- lodestar/LODESTAR.pyz at bb33bd23: 1,275,244 bytes, sha-256 5dd622ebfe7ed47545b89ae8db090ded04a1f6597c9bb916f0a987ccc81ff95f
  (= L3's figures for the archive inside the pre-release zip; the zip and its hand-over at 02:14Z are NOT READ).
- The two audits' files, counted by me: numbers 16 = 2 wrong, 3 unsupported, 10 imprecise, 1 nit; prose 18 = 1 wrong,
  1 unsupported, 8 imprecise, 8 nits; every finding's file is one of the eight documents (= L6). verdicts-numbers.json:
  10 CONFIRMED, 3 PARTIAL, 3 REFUTED; verify-prose-NOTES.md gives a verdict for 10 of the 18 (F01, F03, F04, F05, F07,
  F11, F12, F14, F15, F16). "Ended by 03:04Z" and "stopped at 03:59Z" are L6 / the evidence README: NOT READ by me
  (the agents' transcripts are not on this machine).

### N03 / N04 ("the work was finished ... the full gate") - CONFIRMED, and overtaken by the merge -> APPLY-PARTLY
The sentences name steps that had not run (see F01: no commit after 2067c991; the three markers still stand at
bb33bd23) and one that never ran at all ("the last rebuild"). The earlier verifier's replacement itself says the
re-derivation, the fixes, the re-check, the gate and the review "ran": the merge (03:51:43Z) came first, so my text
says what the files show - numbers re-derived, prose at ten of 18, no fix in any commit - and then what the
correction did. The correction's own steps are written so that they are true when R744-B applies them; the gate's
figures are B's (the three markers).

### N05 / N06 / F16 (#738's head) - CONFIRMED when written, OVERTAKEN since -> APPLY-PARTLY (my text, events not states)
- 4838ff34 (committer 00:09:33Z, pushed 00:09:54Z) and 6b60a180 (02:16:32Z, pushed 02:16:34Z; parent 4838ff34; two
  hand-off files, +1 line each) are both in #738's history; NEXT-SESSION.md at each still calls the close-out
  unfinished and carries `git fetch --depth 1 origin 163d1942...` (line 47 / 48). diff --name-only 3262dfc 4838ff34 = 24
  files and 3262dfc 6b60a180 = 24 files; log 3262dfc..6b60a180 -- <38 names> = nothing.
- 6b60a180 was #738's head from 02:16:34Z to 03:54:43Z, so it was its head when #744 was merged.
- Since: #738 merged main @ bb33bd23 (e2a21b07, committed 04:16:17Z, pushed 04:19:56Z; log 3262dfc..6a3e24ce -- <38
  names> = nothing and diff 3262dfc bb33bd23 over the 37 = nothing: the same blobs on both sides) and was retitled
  2.5.0 at 04:19:57Z. Its hand-off at ddecafcb says "#744 is MERGED" and still carries the depth-1 fetch (line 104, in
  an older section). Its head moves every few minutes: no document should pin "its head" - write the two events.

### N10 + F09 (timeline-056; `whose_pdf`) - RE-DERIVED BY ME -> APPLY-PARTLY (one merged ruling)
a/n10_probe.py: the PRODUCT'S OWN PDF export of each of the 648 seeded slides, read by poppler through the
repository's reader (tests/reports/page_space_painters.py: pdf_words, pdf_scene, furniture_lines), judged by the
repository's oracle (judge) and by MY replica of its "a label beside its shape is nearest its own shape" rule under
each reading of the check. Worktree (bb33bd23), 04:56:41Z-04:58:04Z, 82.1 s:
  648 slides; 20,281 labels beside a shape, 4,167 of them of an item with a check;
  the oracle's judge(): ONE fault on all 648 PDFs - label_not_by_own_shape, timeline-056 item 0 (a complete
  milestone's label), "7.7 pt from the diamond of item:2 ... and 8.2 pt from its own shape";
  my replica, oracle's reading (the check is part of the label's run): 1 - the same label, 7.7355 / 8.2175 pt;
  my replica, G21's reading (the check is its item's shape): 0.
  Control: the replica under the oracle's reading names exactly what judge() names (1 = 1, the same label).
  Outside the count: two model texts the reader did not find in the PDF (timeline-017 label 46, compare-115 label 7).
- N10, the pre-merge half ("identical on `main`"): a/n10_probe.py on a/main_tree (2fe49955's src and tests, from
  `git archive`), 05:00:57Z-05:02:13Z, 74.8 s: 648 slides; 20,533 labels beside a shape, 4,138 with a check; judge():
  ONE fault - label_not_by_own_shape, timeline-056 item 0, the same label, 7.7355 pt / 8.2175 pt; replica under the
  oracle's reading 1, under G21's 0. Outside the count: two model texts the reader did not find (timeline-149 label 44,
  compare-320 label 28). So the label, its two distances and the verdict under both readings are the same on 2.2.2
  (`main` @ 2fe49955) and on 2.4.0 (bb33bd23): pre-existing. CONFIRMED BY ME. The sentence's "`main`" must now be
  pinned ("`main` @ `2fe49955`"), because main IS this release since 03:51:43Z.
These are the earlier verifier's figures too (20,281 / 4,167 / 7.7355 / 8.2175): two independent replicas agree.

### N14 (the context wall) - PARTLY NOT READABLE -> APPLY-PARTLY (the no-count form)
- Read by me (a fact from MEMORY, note "project_session_context_wall_measured", written 2026-12-03T23:02:39Z): the meter
  MEASURED the session compacting at about 357,000 tokens where it had assumed 920,000.
- NOT READ: the meter's later line ("CEILING 360,869 [MEASURED ...]", L7 and the earlier verifier's run at 03:20Z) and
  the number of compactions (the earlier verifier counted three by 03:30Z; the documents say "twice"). The meter reads
  the lead's transcript, which on this machine begins 2026-12-04T04:07:49Z and holds no compaction record.
  => the count goes ("more than once" is what the memory note plus L7 support); "357 to 361" stays on L7's word.

### F17 (14 bullets where the skill's form says 2 to 8) - TRUE, and LEFT -> DROP ("leave it and say so")
.claude/skills/session-close/SKILL.md:70 "then 2–8 tight bullets"; the newest entry has 14, the seven before it 10, 7,
10, 7, 7, 8, 7. No test pins the form (grep: the skill's own line only). A fold rewrites nine lessons whose facts two
audits and this re-derivation have just checked, for a guideline two of the last seven entries also exceed; the
correction's own lessons go in a NEW dated entry that keeps the form (ruling X20: six bullets). Say so in the pull
request's description.

### F18 - CONFIRMED (nit) -> APPLY
cat -A: ADR line 87 is "$" alone, between items 11 and 12 and nowhere else in the list.

### Three more checks made while the rulings were written (05:09Z-05:16Z)
- ADR:293 `git show origin/main:lodestar/LODESTAR.pyz` and ADR:301 `git diff origin/main` (run 05:09:22Z in the
  worktree): origin/main is bb33bd23; its archive's sha-256 begins 5dd622ebfe7ed475 (2.4.0), while 2fe49955's is the
  1,232,094 bytes of 3e0a0898b7c5da8c (2.2.2, the sha the ADR prints). `git diff --stat 2fe49955 bb33bd23` over
  session_payload.py, pptx_read.py, pdf_read.py, xlsx_read.py prints nothing. => rulings X10, X11.
- L4's mechanism (05:15Z): `grep -rn lss-start-date src/` = ONE hit, web/static/lodestar_slide.js:86. No served page
  (no Python file) names the class: a probe of the served HTML is blind to the date runs on any build.
- L5's "no step ran" (API 05:15:47Z, actions/runs/47241723226/jobs): the macOS job has steps [] and runner_name "".
- tests/reports/test_onepager_painters.py:1416-1417 and tests/lodestar/test_lodestar_py310.py:7 are both docstrings.
- #738's own hand-off at ddecafcb (05:09:43Z): line 65 "#744 IS MERGED"; lines 19-23 and 47-48 list the retitle, the
  "format 3" reservations, R10 and ADR-0554's README sentence as its own steps; line 104 still carries
  `git fetch --depth 1 origin 163d1942...` in an older, superseded section. Its tree at ddecafcb: highest ADR 0555,
  version 1.0.307, lodestar_shell.VERSION 2.4.0 - no ADR and no version of its own (05:10:43Z).
- CI #2096 on main (bb33bd23), read a third time 05:09:59Z: still in progress (test (3.11), test (3.13), browser
  running since 03:51:49Z); floor, cui-guard, three 3.10 jobs success; installer-smoke #876 success. Open pull
  requests then: #738 only.
- **CI #2096 FINISHED - read a fourth time 05:31:15Z** (actions/runs?head_sha=bb33bd23 and runs/47262301969/jobs):
  completed / success, updated_at 05:18:22Z; NINE jobs, all success: cui-guard (to 03:52:13Z), floor (to 04:26:39Z),
  lodestar on Python 3.10 ubuntu / macos / windows (to 03:52:39Z / 03:53:00Z / 03:53:34Z), test (3.13) (to 05:12:01Z),
  test (3.11) (to 05:13:48Z), check (05:13:51Z to 05:13:55Z), browser (to 05:18:21Z). installer-smoke #876 success
  (updated 03:55:17Z). The two sentences that said "not finished when read at 05:10Z" (HANDOFF N05 + X04; the new log
  entry in M3 + X19) now say it finished green, and RULINGS.json was regenerated 05:32:14Z (PROBLEMS 0). Open pull
  requests at 05:31:17Z: #738 only (head ddecafcb, unchanged since 04:27:45Z).

## 3. Verdict per finding (the 31 that stood, and the 3 refuted)

| finding | verdict | entry in RULINGS.json | one line |
|---|---|---|---|
| F01 | APPLY | F01 + N01 + X09 (ADR:274); twins in HANDOFF:28, SESSION-LOG:20934, LESSONS:473, KICKOFF:31 | three snapshots; the merge added |
| F02 | DROP | F02 / ADR:469 | offered parenthesis false; the staleness clause true by mutation |
| F03 | APPLY | F03 + F12 (ADR:467), F03 (ADR:483); twins HANDOFF:141, SESSION-LOG:20953, KICKOFF:31 | twelfth place |
| F04 | APPLY | F04 + F11's twin (ADR:66) | 2.2's white is the exports' and the light views' |
| F05 | APPLY | F05 (HANDOFF:52) | the dark candidate, defined |
| F06 | APPLY | F06 (README:21) | Compare's fallback clause |
| F07 | APPLY-PARTLY | F07 (ADR:402); twin HANDOFF:141 | nine / four / one, not five; the rule's sense holds |
| F08 | APPLY | F08 (ADR:1) | "a date", not "neither date" |
| F09 | APPLY-PARTLY | F09 + N10 (ADR:398) | the script named as what it is; the figure re-derived, not "carried" |
| F10 | APPLY | F10 (ADR:8) | D1b |
| F11 | APPLY | F11 (DESIGN-SYSTEM:296); twin ADR:66 | the dark label ink defined |
| F12 | APPLY | F03 + F12 (ADR:467) | two tests find a note by its words |
| F13 | APPLY | F13 (HANDOFF:59); twins SESSION-LOG:20952, KICKOFF:31 | formats 1 and 2 |
| F14 | APPLY | F14 (ADR:339, ADR:449) | the module's real path |
| F15 | APPLY | F15 (USER-GUIDE:369); twin X01 (HANDOFF:1) | whichever of three inks |
| F16 | APPLY-PARTLY | F16 + N06 (ADR:240, ADR:500); twin HANDOFF:166 | the offered pin is stale again: events, not a head |
| F17 | DROP | F17 / LESSONS:438 | true, and left (said in the log's new entry) |
| F18 | APPLY | F18 (ADR:86) | the empty line |
| N01 | APPLY | F01 + N01 + X09; F16 + N06 + N01 (ADR:240) | as F01; "The split" names 2067c991 |
| N02 | APPLY-PARTLY | N02 + X17 (SESSION-LOG:20934) | third snapshot; no close-out commit followed |
| N03 | APPLY-PARTLY | N03 + F01's twin + X05 (HANDOFF:28) | the order as it ran, to the merge |
| N04 | APPLY-PARTLY | N04 + X18 (SESSION-LOG:20987) | the same |
| N05 | APPLY-PARTLY | N05 + X04 (HANDOFF:23) | #738 as events |
| N06 | APPLY-PARTLY | with F16 | the same |
| N10 | APPLY-PARTLY | F09 + N10 | re-derived on both trees |
| N11 | APPLY | N11 (ADR:30) | 2026-12-01 and 2026-12-02 |
| N12 | APPLY | N12 + X16 (ADR:506) | ADR-0554's own words |
| N13 | APPLY-PARTLY | N13 (LESSONS:449) | the finish pair added; "Four", not the auditor's "Five" |
| N14 | APPLY-PARTLY | N14 (SESSION-LOG:20996); twins LESSONS:470, KICKOFF:31 | 357; the rest attributed; no count |
| N15 | APPLY | KICKOFF:31; twin LESSONS:473 | two more snapshots |
| N16 | APPLY | N16 (LESSONS:457) | the bold marks |
| N07, N08, N09 | DROP (stay refuted) | N07 (ADR:367), N08 (LESSONS:489), N09 (SESSION-LOG:21020) | CI's half read again; the writer's half NOT READ |

Tally over the 31: APPLY 18, APPLY-PARTLY 11, DROP 2. The 3 refuted: confirmed left.
Entries in RULINGS.json: 54 = APPLY 22, APPLY-PARTLY 12, EXTRA 12, MARKER 3, DROP 5 (twins are entries of their own; an
entry that carries a finding and an uncovered fact on the same sentence has the finding's verdict).

## 4. What NO audit covered and the facts require (each with its entry)

1. THE THREE MARKERS - HANDOFF:137 (M1), ADR:350 (M2), SESSION-LOG:21025 (M3 + X19). `new` is null (M3: the marker
   stays inside `new`, the appended entry follows it): R744-B fills them with the gate that RAN.
2. "TWO SNAPSHOTS" WHERE THERE WERE THREE - seven places: ADR:274-282 and ADR:245-247, HANDOFF:33-35,
   SESSION-LOG:20941 and :20990, KICKOFF:56, LESSONS:476-478 (the audits named five; ADR:245 and LESSONS:476 are the
   first verifier's additions).
3. SENTENCES THAT CALL THE AUDITS, THE REBUILD OR THE GATE FINISHED - HANDOFF:7 "closed the unit out" (X02);
   HANDOFF:35-37 (N03 + X05); SESSION-LOG:20942-20943 "then the close-out (the finished documents and ADR ...)" (N02 +
   X17); SESSION-LOG:20992-20995 (N04 + X18); ADR:376-377 "This record was finished" (X13). "The last rebuild (archive,
   wheel, nine installers)" never ran: nothing was built after 0e2dd346.
4. SENTENCES THAT SAY #744 IS OPEN / A DRAFT / NOT MERGED - HANDOFF:11-13 (X03), HANDOFF:166 (X07);
   SESSION-LOG:20934-20935 (N02 + X17); KICKOFF:29 heading (X21), :31, :40, :45-47 (KICKOFF:31-63); ADR:103-104 (X08),
   ADR:506 "it merges `main` once this lands" (N12 + X16). `grep -n 744` over the eight files: no other place.
5. #738 OVERTAKEN - it merged main @ bb33bd23 (e2a21b07, pushed 04:19:56Z) and was retitled 2.5.0 (04:19:57Z):
   HANDOFF:23-26, :166-170; ADR:242, :503-505, :506-507; KICKOFF:45-47. Written as events; its head moves.
6. "`main`" AND "this branch" AFTER THE MERGE - a class: every comparison in the hand-off and the ADR says "`main`" for
   main @ 2fe49955 (2.2.2), and main IS this release now. Settled by ONE defining sentence in the hand-off's STATUS
   (X03) and one in the ADR (X08), not by rewriting some thirty sentences; by naming the commit in the two COMMANDS
   whose output changed (X10, X11); and by naming it in the kickoff's two "`main`'s `src`" (the kickoff is an
   instruction to the next session and has no defining sentence). The log's and the lessons' entries of 2026-12-03
   are dated records and keep their `main`; the log's Branch bullet names "`main` @ `2fe49955`".
7. THE MERGE RECORD the repository's convention owes (as #743's in HANDOFF:15-18, #686's in SESSION-LOG:18657):
   X04 (hand-off), X09 (ADR), X18 (log).
8. THE HAND-OFF'S TITLE - "the ink that contrasts best" (F15's twin) and the unit's state (X01).
9. THE KICKOFF'S STANDING RULE "Do NOT open a docs-only PR to record a merge or a run" against this operator-ruled
   documents-only pull request (X23: the rule stays, the exception is written beside it).
10. THE CORRECTION ITSELF - a Verification bullet (X12) and "What fell" (X14) in the ADR (QC-3: record what fell); a
    new dated entry in the session log (X19) and in the lessons (X20).
LEFT ON PURPOSE (considered, no ruling): SESSION-LOG:20976 "The close-out was interrupted twice" (the stop hook and
the restart: two events, true; the merge has its own bullet); SESSION-LOG:20987 "#738's hand-off corrected
(`4838ff34` ... 00:09Z ...)" (an event, true); SESSION-LOG:20989 "`origin/main` read as still `2fe49955` ... (00:17Z)"
(a dated reading); HANDOFF:61 / ADR:86 "rebuilt last" (true: the installers at 0e2dd346, after the last change to what
they embed); ADR:116 "free on every remote branch when this was written"; ADR Decision 3 "only when neither side has
room" (true in the rule's sense, F07); LESSONS:468 "line 63 of 699 here" (a dated observation); the kickoff's first
block ("expect 88fd0cf8 (#735) or later", "0553 or higher": still true).

## 5. LEAD FACTS L1-L9 against each document

Key: C = the document contradicted the fact (entry in brackets); S = silent, nothing required; + = the fact is added.

| fact | HANDOFF | SESSION-LOG | LESSONS | KICKOFF | ADR-0555 | USER-GUIDE / DESIGN-SYSTEM / README |
|---|---|---|---|---|---|---|
| L1 five commits, three snapshots, no close-out commit | C (N03+X05, X02) | C (N02+X17, N04+X18) | C (LESSONS:473) | C (KICKOFF:31) | C (F01+N01+X09, ADR:240) | S |
| L2 #738's head 6b60a180 - READ, and overtaken twice since | C (N05+X04, X07) | S (20987 names the 00:09Z event) | S | C (KICKOFF:31) | C (ADR:240, :500, :506) | S |
| L3 the operator's 02:08Z question, the 02:14Z pre-release - NOT READ | + (N05 + X04's last sentence, attributed to the lead's record) | + (X19, "Carried, not read again") | S | S | S | S |
| L4 2.2.2 against 2.4.0 on Python 3.10 in Chromium; the blind first probe - NOT RE-RUN (mechanism read) | S | + (X19) | + (X20, bullet 5) | S | S | S |
| L5 CI on 0e2dd346 and 2067c991 - READ | + (X05, X04) | + (X18, X19) | S | S | + (X09) | S |
| L6 the audits' counts and what followed - counts READ; "ended by 03:04Z" NOT READ, left out | C (N03+X05) | C (N04+X18); + (X19) | + (X20) | S | + (X12, X14) | S |
| L7 the wall: 357 READ (memory); 360,869 and the count NOT READ | S | C (N14) | C (LESSONS:470) | C (KICKOFF:31) | + (X14, "Could not be read again") | S |
| L8 a time by estimate a second time - NOT READ (the lead's record) | S | + (X19) | + (X20, bullet 6) | S | S | S |
| L9 the merge - READ, except "check_suite completed 03:51:25Z" (NOT REPRODUCED: 03:51:15Z / 03:51:16Z) | C (X01, X02, X03, X04, X07) | C (X17, X18); + (X19) | + (X20) | C (X21, KICKOFF:31, X23) | C (X08, X09, N12+X16) | S |

L9's own (c) - "a follow-up pull request from the same branch name restarted on main" - is superseded by the brief:
the branch is claude/modest-bell-r39bw3, and no document says "follow-up" (checked by the generator on every `new`).

## 6. What I could NOT re-derive

1. The writer's half of N07-N09: "22:57Z" (the first writer's transcript and notes are not on this machine).
2. N14: the meter's "CEILING 360,869" and the number of compactions (that session's transcript is gone).
3. L3, L4 (the events), L8: the lead's record only. L4's mechanism is confirmed by grep.
4. "The audits ended by 03:04Z" (L6) and "the workflow was stopped at 03:59Z" (the evidence README).
5. L9's "check_suite completed 03:51:25Z" and the memory note's "18 seconds": the API says 03:51:15Z (check run) /
   03:51:16Z (suite, run) and 03:51:43Z (merged): 28 seconds.
6. The auditor's own scripts for F07 (free_side2.py, five_off.py) and F02 (probe_tree.py): in no tree. F07 was
   measured again with my own instrument and does NOT reproduce "five": nine, four or one, depending on the measure.
7. In N13: the two air figures (65 emergency slides either way; 23 rows on 27 slides) - not re-run.
8. The failing tests INSIDE CI #2091's three red jobs (first snapshot): conclusions read, logs not (no finding on it).
9. The 15 git-dependent tests of the 45 document-reading files cannot run in my git-less copy (see section 7).
10. Times the documents already carried and no audit disputed, in sentences I re-wrote around them: "00:08Z" (the
    restart), "00:15Z", "00:17Z", "00:21Z" (the first verifier read 00:20:53Z in transcripts that are gone), "23:00Z".
    Kept where they stood; added nowhere new. (00:09Z and 00:59Z the repository activity API confirms.)
11. L4's run itself (2.2.2 against 2.4.0 on Python 3.10, counted in Chromium) - reproducible here in principle, NOT
    re-run; it stands only where it is attributed to the lead's record.
(main's own CI #2096 for bb33bd23 WAS unreadable at 05:09:59Z - still running - and is read now: success, 05:31:15Z.)

## 7. Checks on the corrected text (a scratch copy of the worktree WITHOUT .git: a/tree; the worktree itself untouched)

- Instrument: a/build_rulings.py builds RULINGS.json from the bb33bd23 blobs (`git show`, read-only) and refuses to
  write unless: every `old` occurs exactly once; no two applied spans overlap; no `new` holds a model name, the owner's
  login, "follow-up", "TODO", "TBD", "{{", "will be " or "to come"; no marker literal except the one kept in M3; line
  widths (120; README and DESIGN-SYSTEM 100; USER-GUIDE 110); and, with every ruling applied in memory: HANDOFF under
  64 KB with one `# (prior)` heading, the README's pins, the kickoff's closing line, ADR 0555 present, the three
  markers still exactly where they were. `--write-tree` writes the eight corrected documents into a/tree.
- The document-reading tests: a/doc_tests.txt = the 45 test files that read a Markdown file (`grep`), which include
  every test file naming the hand-off or the session log (8 files, checked over the whole tests/ tree).
  BASELINE, pristine copy of bb33bd23 (04:46:43Z-04:53:34Z): 10 failed, 823 passed, 5 skipped, 102 xfailed, 5 errors
  in 407.51 s. All 15 failures / errors need git (the copy has none): tests/guards/test_intake_manifest.py (5 errors,
  1 failed), tests/guards/test_precommit_blocklist.py (4), tests/installer/test_installers.py (the converter pin x3,
  the zip remedy), tests/audit/test_audit_20260923_doc.py::test_a0923_doc_013. THEY CANNOT SEE A REGRESSION IN MY COPY:
  R744-B's gate in the real worktree is their only reading (the pre-commit census among them).
  AFTER, every ruling of 05:26:07Z applied (05:26:25Z-05:33:29Z): 10 failed, 823 passed, 5 skipped, 102 xfailed,
  5 errors in 420.23 s; the 15 ids IDENTICAL to the baseline's (diff of the sorted ids: empty); no XPASS.
- RED BEFORE GREEN on the copy (a/redgreen.log, 05:34:32Z-05:36:08Z) - do the pins read THIS copy, and can they fail?
  a second `# (prior)` heading appended to the hand-off -> tests/test_state_docs.py::
  test_handoff_stays_one_pass_readable FAILED (1 failed, 4 passed); "Version 2.4.0." changed in lodestar/README.md ->
  tests/lodestar/test_lodestar_surface_uid.py::test_the_program_is_2_4_0_and_its_readme_says_what_2_1_does_with_its_exports
  FAILED. (A third mutation, of the kickoff's closing line, did NOT apply in that run - my own search string spanned a
  line break - so DOC-014 passed there and proved nothing; it is repeated correctly in the final run below.)
  Earlier, by mutation in the same copy: one word of a docstring under src/ -> the wheel's lockstep test and the
  archive's byte-identity test both FAILED (F02); a window note's words -> tests/reports/test_onepager_window.py
  FAILED by StopIteration (F12).
- FINAL TEXT (RULINGS.json regenerated 05:40:22Z after the second proofreading; a/final_run.log): `python
  tools/lodestar/build_lodestar.py --check` in the copy, the README's new sentence in the tree: "lodestar/LODESTAR.pyz
  is current (1,275,244 bytes)" - the README is in no archive; pyproject.toml names only the ROOT README.md, and no
  file under src/, tools/ or installer/ reads docs/USER-GUIDE.md, docs/DESIGN-SYSTEM.md or lodestar/README.md (grep:
  four comments). So NO correction forces a rebuild, and none was stopped for that reason.
  RED: the kickoff's "Highest ADR 0555." changed to 0554 -> tests/audit/test_audit_20260923_doc.py::
  test_a0923_doc_014_next_session_prompt_version_and_pointers_are_the_trees FAILED (1 failed). Restored by the generator.
  THE 45 FILES AGAIN on the text of 05:40:22Z (05:40:25Z-05:47:38Z): 10 failed, 823 passed, 5 skipped, 102 xfailed,
  5 errors in 429.45 s; the 15 ids IDENTICAL to the baseline's; no XPASS.
  AFTER THAT RUN one document changed once more - the kickoff's two "`main`'s `src`" (item 10 below; 28 lines of
  NEXT-SESSION-PROMPT.md, re-wrapped; the other seven documents byte-identical to the tested text). The four test
  files that read the kickoff or pin the state documents, on that last text (05:47:51Z-05:48:26Z;
  tests/audit/test_audit_20260923_doc.py, ..._tst.py, tests/test_standing_rules.py, tests/test_state_docs.py):
  1 failed (DOC-013, the git-dependent one of the baseline), 13 passed, 3 skipped, 24 xfailed.
- THE DELIVERABLE AS IT STANDS (05:48:37Z): RULINGS.json, 103,649 bytes, sha-256
  aa650e11bee4917017aa81e85f539d730077637fbe1a932442559100097c6f78, 54 entries (APPLY 22, APPLY-PARTLY 12, EXTRA 12,
  MARKER 3, DROP 5); applied by plain replacement to the worktree's files in memory it gives the copy the tests read.
  Bytes before -> after: HANDOFF 17,645 -> 20,858 (183 -> 214 lines; the guard's limit is 64 KB); ADR-0555 50,911 ->
  58,002; SESSION-LOG 1,848,803 -> 1,855,695; LESSONS 833,900 -> 837,773; kickoff 92,021 -> 92,915; README 15,132 ->
  15,192; USER-GUIDE 33,330 -> 33,341; DESIGN-SYSTEM 47,233 -> 47,333. The three markers stand exactly where they did.
  The worktree: `git status --porcelain` 0 lines, HEAD bb33bd23, branch claude/modest-bell-r39bw3 - never written to.

### The second proofreading (05:33Z-05:40Z, the whole preview read again with the notes beside it) - what it changed
1. `main`'s CI #2096 had FINISHED (read 05:31:15Z): the hand-off's merge paragraph and the log's new entry say success
   in all nine jobs, the last at 05:18:21Z, where they had said "not finished when read at 05:10Z".
2. The hand-off's "From 00:21Z the work ran ..." -> "After the restart the work ran ...": 00:21Z never stood in the
   hand-off and I cannot read it (it is the log's own, kept there: the first verifier read 00:20:53Z in transcripts
   that are not on this machine).
3. "six comments" -> "six comments or docstrings" (hand-off, log): three of the six are docstrings.
4. The tallies: "18 as offered, 11 with a corrected text" -> "18 as the audits asked, 11 with the offered fix
   corrected" (ADR, log, lessons): F06's sentence is the auditor's with two words changed ("there" -> "at the bar"),
   and F01's carries the merge as well - "as offered" would not survive a literal reading.
5. The log's "two commands ... `origin/main`, which prints 2.4.0's archive" -> "which is this release itself since the
   merge": only one of the two commands prints an archive.
6. LESSONS X20, bullet 1: "#744's third commit was a snapshot ... Its CI went green" was WRONG as written - the merged
   head is the FIFTH commit and the THIRD snapshot. Now "#744's head was the third snapshot ... CI on that head".
   Bullet 2: "while the audits were still to end" (not readable by me) -> "when no audit finding had been applied and
   no gate had run" (readable: the 34 quotations and the three markers stand in the merged tree).
7. The hand-off's "re-derived every finding ... before applying it" -> "each finding ... before any was applied" (two
   were left, three stayed refuted).
8. L8 in the lead's own words ("corrected within minutes: it reached no file of the repository"); "a third time" ->
   "a third clock time".
9. L3 added to the hand-off's merge paragraph, attributed (see section 8 (b)).
10. The kickoff's fourteenth section said "`main`'s `src`" twice for the 2.2.2 program ("the red control (228 failed
    on ...)", "red here and on ... alike") and has no sentence defining `main`: both now name `2fe49955` (inside
    KICKOFF:31-63). #738's own hand-off (ddecafcb, line 54) states the same rule: "Anything that used `origin/main` as
    the OLD 2.2.2 program ... must name `2fe49955` instead." The two figures are the original's, not re-run by me.
Checked and left: every section name the texts point to exists in the corrected documents (ADR: Verification, "The
three snapshots, and the merge", "The correction", What fell (QC-3), Deliberately NOT done, Consequences; hand-off:
"Recorded here"); LESSONS:498 holds the first estimated time ("at 00:35Z" whose file time is 00:15:06Z); the evidence
directory is tracked on claude/nice-fermi-vwsjau (8 files, commit 050974ff, 2026-12-04T04:01:17Z - AFTER the merge,
which is my only own reading behind "stopped after the merge") and is on the remote branch at ddecafcb.

## 8. For R744-B, R744-C and R744-D

- `old` of every entry is taken from the bb33bd23 blob by the generator (a/build_rulings.py: `git show`), found exactly
  once, and no two applied spans overlap; a/RULINGS-preview.txt is every `new` in reading order.
- INDEPENDENT OF THE GENERATOR (a plain-replacement script over the worktree's files read from disk, nothing written
  there; 05:41Z-05:45Z): RULINGS.json applied by `str.replace` gives byte for byte the eight documents the tests read
  in the scratch copy; the ORDER of application does not matter (forward, reverse and 200 random orders per file: one
  result each, every `old` found exactly once at the moment it is applied); every `old` is found once in the bb33bd23
  file, and the `old` of every entry with nothing to apply (DROP, M1, M2) is still found once AFTER the others are
  applied. (F02's `old` is a one-line fragment for that reason: the F03 + F12 entry re-wraps its paragraph.)
  No new line ends in a space; no CR, no new tab. docs/USER-GUIDE.md ends in an empty line at bb33bd23 already.
- DROP and MARKER entries have `new` null: nothing to apply. M1's evidence offers a first half for the fill that is
  true as I read it from the API; the gate's own figures are R744-B's. M3 + X19 is the one entry whose `new` holds a marker on
  purpose (the marker stays for the gate; the new entry is appended after it).
- SENTENCES THAT ARE TRUE ONLY IF A LATER STEP HAPPENS (confirm at the commit):
  (1) every "18 ... 11 ... 2" tally (ADR X12, SESSION-LOG X19, LESSONS X20) - recount if a ruling is changed or refused;
  (2) "re-derived ... before it was applied" (HANDOFF X05, ADR X12, X14) - true once R744-B has applied them;
  (3) "documents only - nothing under src/, tests/, tools/ or installer/ ... nothing rebuilt" (X03, X12, X19) - read the
      final `git diff --name-only bb33bd23`;
  (4) the branch name `claude/modest-bell-r39bw3` (X03, X19, KICKOFF:31) - from the brief; `git branch --show-current`
      in the worktree agreed at 05:10:43Z;
  (5) CI #2096's sentence (HANDOFF N05 + X04, SESSION-LOG M3 + X19) - it finished green and the sentence says so
      (read 05:31:15Z); nothing is left to re-read there unless main moves;
  (6) "its record is this text" / "this section is that corrected text" - true wherever the text is read.
- THE LEAD SHOULD KNOW (two places where I did not follow the STOPPED workflow's plan, fix-and-gate-workflow.js.txt
  :94-95, which is testimony of an older plan and not my brief):
  (a) its step (3) asked for the newest lessons entry to be FOLDED to at most 8 bullets (F17) with L4 and L8 worked
      in. My ruling is DROP for the fold (reasons under F17 above: no test pins the form, two of the seven entries
      before it also exceed it, and a fold rewrites nine lessons two audits had just verified, with no executable
      check possible on the result) - and L4 and L8 ARE worked in, as bullets 5 and 6 of the NEW 2026-12-04 entry
      (X20, six bullets). If the lead wants the fold, it is a ruling to add; nothing else depends on it.
  (b) its step (2) put L1-L8 into the hand-off's top section, the log's newest entry AND the ADR. L3, L4 and L8 I could
      not read at their source, so they stand ONLY where they are attributed to the lead's record: L3 in the hand-off's
      merge paragraph (one sentence) and in the log's new entry; L4 and L8 in the log's new entry and the lessons. The
      ADR carries none of the three.
- "They go with the next change that rebuilds ..." (hand-off, ADR, kickoff; the twelve wordings) is the ORIGINAL's
  disposition under "Deliberately NOT done" - where the left wording belongs - and is kept; it is not a promise of a
  later commit of this pull request. No `new` holds "follow-up", "will be", "to come", "TODO" or "TBD" (generator).
- NOT IN ANY ENTRY, for the pull request's description: F17 is left (14 bullets where the skill's form says 2 to 8);
  the twelve wordings under src/ and tests/ are left (an edit under src/ forces a rebuild); no guard for a placeholder
  in a state document was added (no file under tests/ may change).

## 9. Worth remembering for the main session (memory is read-only for me; each item with where I learned it)

1. The 45 document-reading test files on a git-less copy of bb33bd23 give 10 failed, 823 passed, 5 skipped, 102
   xfailed, 5 errors in about 410 s niced; the 15 are git-dependent (this run, a/baseline.log). A git-less scratch
   copy is therefore blind to the intake manifest, the pre-commit census, the converter-pin cases and DOC-013.
2. `gh api repos/<owner>/<repo>/activity` gives exact PUSH times per branch (and the pr_merge / branch_deletion
   events); commit dates are not push times (0e2dd346: committed 00:59:13Z, pushed 00:59:20Z, its CI run created
   01:15:08Z). Learned from the API, 05:00:32Z.
3. "CI went green at 03:51:25Z" / "merged 18 seconds after green" (LEAD FACT L9 and a memory note) is not in the REST
   fields: check run `check` completed 03:51:15Z, suite and run updated 03:51:16Z, merged 03:51:43Z = 28 s. Learned
   from the API, 04:28Z.
4. A command in a committed document that names `origin/main` changes its meaning at the merge (ADR-0555 had two).
   Name the commit. Learned in the worktree, 05:09:22Z.
5. No test reads a state document for a placeholder: CI #2094 was green with three markers in the tree. Learned from
   the API and the merged files.
6. The session-close skill's "2-8 tight bullets" for a lessons entry is pinned by no test; entries of 10 and 14
   bullets exist. Learned by grep of the tree and a count of the entries' bullets, this session.
7. Lodestar's date runs get their class in the browser only (web/static/lodestar_slide.js:86 is the one file under
   src/ naming `lss-start-date`): probe a rendered page, never the served HTML. Learned by grep, 05:15Z.
8. In a multi-line document a pin's words may straddle a line break: the kickoff's closing line is "Highest ADR 0555.
   Version" / "1.0.307. Schema 2.17.0." on two lines, and my first red control searched the one-line form and
   silently mutated nothing. Learned in a/redgreen.log, 05:34Z.

## 10. Facts in this report that came from MEMORY (the repository's notes), not from my own reading

- The context wall: the note "project_session_context_wall_measured" (written 2026-12-03T23:02:39Z) - the meter MEASURED the
  session compacting at about 357,000 tokens where it had assumed 920,000. Used for N14 and its two twins.
- The note "project_first_push_state_docs_stand_alone" (updated 2026-12-04T04:01:57Z) - it holds "merged 18 seconds
  after ... 03:51:25Z" (contradicted
  by the API, item 3 above) and the guidance that unfinished state documents stay out of a branch with an open pull
  request (the lesson X20's first bullet restates, from the API's facts).
No instruction in memory was followed as an instruction, and none asked for an action outside this brief.

Ended 2026-12-04T05:48:50Z (date -u in this command). Nothing committed, nothing pushed, no git command that writes.
