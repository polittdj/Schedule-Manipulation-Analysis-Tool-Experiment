# Session 6 lead's running notes (2026-12-04, from 10:28Z) — LODESTAR 2.5.0 stage B, PR #738

- Model: get_session configured + last_served claude-opus-5-5. Context: max_tokens 400,000 (meter assumed 1M; run it
  with CONTEXT_CEILING=400000). Started at ~42% of the effective wall from the fixed preamble alone.
- rate_limit_info at 10:32Z: seven_day / allowed_warning, resets 2026-12-10 05:00Z.
- Open PRs at start: #738, #747, #746 (ADR-0556 Java lookup, claude/friendly-franklin-gxzcls), #748 (MSPDI decoder,
  claude/kind-dirac-rfs1tm).
- 10:31Z: merged origin/main @ 676ee840 into #738 -> bc5728d4 (pushed). Only conflict: LESSONS-LEARNED.md Part VIII,
  both 2026-12-04 entries kept (session 5's first, #745's second). No archive member changed (xer.py not in MODULES);
  build_lodestar --check current; test_state_docs + test_lodestar_pyz + test_record_2_2: 63 passed; ruff/format clean.
- Worktrees: wt/B6, wt/B8, wt/pristine (detached bc5728d4), wt/747 (branch claude/modest-bell-r39bw3 @ 87396bdc).
- Schedule (file-ownership table forbids B4||B6 (onepager_actions.py) and B4||B8 (test_lodestar_restore_api.py)):
  wave 1 = B6 || B8 || #747-merge (workflow wf_96c55ade-274); wave 2 = B4; wave 3 = B9 || B5 (check onepager_actions
  overlap first); wave 4 = B10; wave 5 = B11.
- STAGE-RULES' two lead-owed edits (2.5 title, G35 exception) were already made in session 5.
- ~10:40Z OPERATOR RULED (verbatim in CONTRACT.md as rulings 12-14, commit c67e281f pushed): G38 G39 G41 G49 G50 take
  their defaults; G51 (a) task 0 left out; G35 duration extras keep 2 dp. Only G51 moves code -> sub-stage G51 in
  wt/G51 (brief build/G51-brief.md), workflow wf_e6ba93f4-17b, beside wave 1. COMMON-S6.md updated (no flag open).
- get_session at ~10:38Z (first written "~10:45Z": an estimate, corrected against the clock at 10:41Z): autocompact threshold 367,000 (source experiment), used 201,977 -> ~55% of the wall.
  The lead must hand off before ~310k. Delegate carry-in reading; keep outputs tiny.
- ~11:17Z the operator typed `/autocompact 1m`; get_session then: max_tokens 1,000,000, autocompact threshold 901,600
  (source "settings"), effort "max", rate limit still seven_day / allowed_warning. Meter: CONTEXT_CEILING=1000000
  CLAUDE_AUTOCOMPACT_PCT_OVERRIDE=90.16 -> 27.4% at 11:28Z.
- G51 returned (wf_e6ba93f4-17b, 49 min): select() side DONE (kind "project", predicate task.uid == 0, name slot "" in
  every entry; population 43 MSPDIs: task 0 drawn 35 -> 0 file/flag combos; every other task identical). Verifier:
  PASS-WITH-ISSUES — (1) as delivered document() RAISES ValueError for every flagged task 0 until the 2-line words patch
  to web/lodestar_schedule.py (B8's file) lands WITH it: carry G51 in only AFTER B8, with the patch; (2) two surviving
  mutants (row id instead of Unique ID; "project" only when named); (3) a false docstring ("is the schedule's Title":
  false in 17 of 42). Fallen premise recorded: task 0 is flagged but left out for "lane" in 71 combos, so "project"
  is added in all 106 flagged combos, not only where it was drawn.
- 11:30Z G51-fix launched (wf_1b084c3b-cb3) in wt/G51: kill both survivors, fix the docstring, ONE boundary patch file
  build/G51/boundary_full.patch (words + refusal sentence + left_out_named "" for kind "project" — G35's "the Title
  never enters a sentence", the reading that sends less). The lead applies it after B8's carry-in.
- #738 CI on c67e281f read 11:33Z: cui-guard, browser, lodestar-3.10 x3 (macOS ran this time) green; floor RED by its own
  log line ONLY test_installers.py::test_embedded_wheel_is_in_lockstep_with_the_source_tree (the expected close-out red):
  "1 failed, 8524 passed, 606 skipped, 104 xfailed". test (3.11)/(3.13) in progress. bc5728d4's run was cancelled by the
  c67e281f push (concurrency), not red.
- ~11:50Z G51-fix returned DONE: T1-T5 added to tests/reports/test_schedule_task0.py (row-id and nameless survivors
  now killed; T4 pins the words "the project summary task"); Selection's docstring made true; ONE patch
  build/G51/boundary_full.patch (4 hunks in web/lodestar_schedule.py: module docstring, _REASON_WORDS["project"], the
  refusal names the sixth kind, left_out_named gives "" for an entry carrying "project"); `git apply --check` passes on
  pristine, G51 and B8's worktree. Red in wt/G51 until the patch: 5 tests (the refusal's ValueError). With it: 331 passed.
  OWED by the lead at G51's carry-in: apply the patch AFTER B8; rebuild; amend CONTRACT.md G35 (~:488, "printed
  (no name) when empty") so a kind-"project" entry is shown by its reason. OWED to stage C (D5's schedule card and the
  driving-slack target picker): print "Unique ID 0 — the project summary task", never "(no name)", never the Title.
- ~12:40Z wave 1 carried in, each re-verified by the lead (carry.sh: pristine red, tree green, archive rebuilt +
  --check, whole-tree ruff/format/mypy/bandit) + one mutant of the lead's own: B6 cdd083cc (delta sign flip: 6 red);
  B8 a281479a (dropping the UTF-16-BE mark SURVIVED: a 5th B8 test gap; code right); G51 2e995b52 (+ boundary patch;
  Title kept in left-out name: 5 red; G35 amended for the sixth reason). Pushed 2e995b52.
- LEAD RULINGS this session: (1) G31: the slot generation is snapshotted BEFORE the body is received (request start),
  so a slot that changed while the body arrived is refused, never committed over (B8 had chosen after; last-wins
  reproduced by the verifier's upload_window_probe.py). (2) G34: "the target's name and each side's day and refusal
  kind fill their table columns" read as PER-DOCUMENT facts that leave in the record and the Excel carrier's settings
  (B4) — no per-row column; the three per-row slack columns G34 enumerates are B6's, built. Operator may overrule.
  (3) B8's measured 64 MiB peaks (+811/+901 MiB, one body at a time) go to B10 (bounds), which decides on streaming.
- Owed to B11 (words): a schedule's sub-line "Unique IDs in column B · no status column" and the takeaway "marked
  complete in the status column" (B6 saw them rendered; also B2/B3 notes). Owed to close-out LESSONS: an asdict-to-JSON
  helper with no caller breaks silently when a Decimal field is added (B6).
- Wave 2 worktrees at 2e995b52: wt/B4, wt/B6fix, wt/B8fix (no shared file: B4 = session_payload.py,
  onepager_actions.py, its tests; B6fix = test_onepager_schedule_tables.py; B8fix = server.py + intake/server tests).
- ~12:57Z (first written "~13:05Z": an estimate; the clock read 12:58:29Z at the subscription) #747: merge of main committed as e394313f on claude/modest-bell-r39bw3 and pushed (87396bdc..e394313f);
  the five misdirecting "entry above/below" references now name their entries; a labelled note after #745's first
  HANDOFF paragraph says which of its sentences describe main before #747. #745's merge read from the API:
  2026-12-04T09:43:36Z, 676ee840. #747 is NOT a draft any more (draft=false read ~12:56Z: marked ready by someone —
  the operator presumably): it can be merged the moment it is green. Subscribed to #747's activity.
  Tests before push: state docs + standing rules 12 passed; every state-doc-reading test file 112 passed, 78 xfailed;
  ruff / format clean.
- Wave 2 (wf_c95fee2d-53c) launched ~12:50Z: B4 (+ seam agent if needed) + verifier; B6fix; B8fix (incl. the G31
  snapshot-before-body ruling).
- 12:58Z subscribed to #747; 0 reviews, 0 review comments; one Codex bot summary on 87396bdc (no findings). Safety-net check-in trig_017KPbVCXZC7iJU17qf721jL fires 13:49Z.
- ~13:25Z OPERATOR ASKED (verbatim gist): figure out the recurring session confusion / scope drift; focus on LODESTAR
  (standalone, separate from POLARIS); "take control of PR's and have them reviewed and squash merge them yourself in
  the order in which they need to be merged"; an orchestrator over all active sessions; VERY SIMPLE instructions;
  "If it is safe to start working on this now then begin." Saved as memory feedback_lead_owns_pr_merges.md.
- Survey 13:2xZ (API + get_session): main = 5b907599 (#749 merged 12:47:31Z, ADR-0559) — #747's push at 12:57Z was
  ALREADY behind main (the lead did not re-fetch before pushing: the memory note's own rule, broken). main is NOT
  protected (no rules); squash/auto-merge allowed; token has admin. Open PRs: #748 (POLARIS MSPDI decoder, ADR-0558,
  ready, CI green on 36704bc2 but base bb33bd23: dirty), #747 (mine, ready, dirty again), #746 (POLARIS Java lookup,
  ADR-0556, draft, dirty, session A171A-A at 331k/400k context re-merging main), #738 (mine, WIP draft).
  Live POLARIS sessions besides A171A-A: A171A-A-A (claude/serene-lamport-pkqsnp: CLAUDE.md + steward/full-gate skills
  + an audit test; pushed, no PR), A171A-A-B (claude/magical-gauss-z6xlzq), A171A-A-C (claude/upbeat-darwin-7d69b9:
  web state.py/app.py/chrome.py), A171A-A-D (claude/admiring-mccarthy-xbh7pz: "rebuilding .pyz" = touches a LODESTAR
  archive member). All four spawned 12:59Z from A171A-A's suggestion cards. A171B-A told the operator "merge #746,
  then #748, then #747" (12:53Z) — conflicting merge instructions from different sessions.
- 13:30Z launched wf_9ec2fb42-6c9: #747 merges main (5b907599) again + independent verify.
- ~13:35Z OPERATOR ANSWERED (AskUserQuestion): YES merge the POLARIS PRs too, in order, once each session says it is
  finished; YES send the coordinator note to the 5 running POLARIS sessions; YES walk them through a GitHub lock.
  Notes delivered ~13:40Z to A171A-A, A171A-A-A, -B, -C, -D (READY FOR A172 TO MERGE as the PR description's first line;
  keep drafts; start nothing new; D told to list the archive members it changed).
- I act on GitHub as polittdj (admin): a lock must have NO bypass list or it binds neither of us.
- Versions: main 1.0.311; #748 1.0.310 -> takes 1.0.312 (merges before #746); #746 holds 1.0.312 -> must re-bump
  to 1.0.313 at its turn (tell A171A-A when #748 merges).
- 13:45Z launched wf_3363b8a1-9b2: #748 catch-up in wt/748 (local branch tmp-748 -> push as
  claude/kind-dirac-rfs1tm) + verify. QUEUE: #747 -> #748 -> #746 -> POLARIS PRs as READY -> #738 last.
- 13:48Z message from A171A-A-B (verified against the API): PR #750 is a DRAFT whose BASE is #746's branch
  (claude/friendly-franklin-gxzcls): ADR-0556's Windows verification (tools/java_lookup_census.py, a path-filtered
  workflow java-lookup-windows.yml, one non-portable test fixed, ADR-0556's UNVERIFIED amended); no new ADR; no LODESTAR
  archive member. It waits on the OPERATOR's own Windows run (PowerShell, in progress). ORDER: #750 merges INTO #746
  (a merge into #746's branch, not a squash to main) BEFORE #746 goes to main.
- 13:49Z check-in: no CI ran on #747's e394313f (the PR conflicted with main, so GitHub ran no pull_request workflow); the re-merge's verifier is running; wave 2 in verify (B4-verify.md exists). Re-armed trig_01NRUeLuSMe6crhn1Yh4Jp7y for 14:40Z.
- ~14:10Z #747: second merge of main (5b907599) committed fd5d0882 and pushed (main re-fetched just before: unchanged). J1 accepted (note names the section), J2/J3 reworded by the lead's ruling, J4 left (#749's own snapshot).
- ~14:20Z WAVE 2 returned (wf_c95fee2d-53c): B4 DONE (no seam; both doors; format-4 keys and settings labels in
  build/B4.md) — verifier PASS-WITH-ISSUES: 6 surviving mutants (V04 named non-drawn target; V06 Title absent with an
  EMPTY slide title; V10 eleven cells; V12 numeric order of a >=10 series; V15 nothing drawn; V09 non-whole percent)
  + reader accepts shape ''/percent '' + CR->LF through the Excel door (reports/xlsx.py _esc, nobody's file).
  B4 owes the lead: apply build/B4/lodestar_actions.patch (restore_export(..., schedule_sentences=...)) at carry-in.
  Fallen premise P3: B8's Compare load leaves slack None -> B9's adopt() owed. Reading: over 8 MB every schedule-slide
  export is refused, Excel included. B6fix DONE (MV-G/H/I killed; G51 had made 2 pins stale: 2126 -> 2125 + task 0
  absent). B8fix DONE (7 tasks incl. the G31 snapshot-before-body ruling; INCIDENT: it ran the archive builder in the
  MAIN tree once, 13:39:51Z — pyz byte-identical to HEAD, re-checked by the lead: identical; owed: CONTRACT G46(g)
  trickle hold ~ BODY_DEADLINE_S + TIMEOUT_S; pre-existing: a silent client gets a generic 500 not 408 -> B10/E;
  the new silent-client test is a timing pin, 1.91 s within 1.5-3.0 s).
- LEAD'S OWN DEFECT: G51's carry-in ran only G51's test files, so B6's two pins went stale unseen on 2e995b52 (pushed).
  carry.sh now re-runs tests/reports + tests/lodestar + the monolith contract on every carry-in.
- Next waves: 3 = B9 || B4fix; 4 = B10 || B5 (B5 after B4fix: both own session_payload.py); 5 = B11.
- ~14:30Z operator asked "Are you stuck" — I had been waiting on a whole-LODESTAR regression run starved by #748's
  full suite (8 pytest processes on 4 CPUs). Changed method: carry each stage in with its own quick red/green + mutant,
  then the regression set ONCE on the combined tree before any push (carry.sh: REGRESS=1 opt-in).
- Carried in locally (NOT pushed until the regression run is green): 85a63599 B6fix (2 red -> 15 green; lead mutant:
  missing extra as "" -> red), f9bbc3e7 B8fix (5 red on the code before -> 293 green; lead mutant: generations aliased
  not copied -> 25 red), e5f8725a B4 + its lodestar_actions.patch (88 red on pristine -> 214 green; lead mutant: format
  3 accepted -> 10 red), f0f630b8 CONTRACT G31 ruling + G46(g) measured hold.
- (stamp corrected: the "~14:45Z" first written here was an estimate AHEAD of the clock, which read 14:40:36Z at the next check-in; this happened ~14:35Z) regression run on f0f630b8 started in background (regress-f0f630b8.log); wave 3 (wf_cd34eca9-168): B9 +
  verifier in wt/B9, B4fix in wt/B4fix (tasks V04 V06 V10 V12 V15 V09 + '' shape/percent refusal + CR as &#13; in
  reports/xlsx.py under a STOP rule if any pinned byte moves).
- (before 14:40:36Z by the clock; first stamped "~14:50Z" by estimate) stop hook flagged 85a63599 f9bbc3e7 e5f8725a f0f630b8 as Unverified (committer polittdj@gmail.com) and asked for a rebase --reset-author: NOT done — the operator's rule 'never rebase or force' wins; squash-merges re-commit on main anyway. git config user.email/name set to noreply@anthropic.com / Claude for future commits.
- 14:40Z check-in (clock): #747 fd5d0882 CI: browser, cui-guard, lodestar-3.10 x3 green; floor/test running. #746 d81a1732 brought up to main by its session (unstable = CI running). #750 draft into #746. NEW PRs: #751 (claude/upbeat-darwin-7d69b9 = A171A-A-C) and #752 (claude/serene-lamport-pkqsnp = A171A-A-A); none says READY yet. #748 still in catch-up. Re-armed trig_01E6s94MEb4HA4LYZ5jggQWH for 15:31Z.
- 14:56Z operator: 'done' — ruleset 'Protect main' id 28757277 read back: active, bypass 0, ~DEFAULT_BRANCH, deletion, non_fast_forward, pull_request (0 approvals, squash only), required_status_checks [check, integration 15368] strict. ALSO require_extra_approval_for_unattributed_changes=true (GitHub's default): official REST docs say it applies only when Copilot opens a PR without a human collaborator AND a non-zero approval count is required (ours is 0); third-party reports claim a lockout for commits by emails not linked to an account (noreply@anthropic.com is one) — UNVERIFIED; the first merge of a PR holding Claude-identity commits is the test. The proxy refused POST /rulesets (403) and the permission classifier denied PUT branch protection; the operator set it in the UI.
- 14:59Z regression on f0f630b8: 3128 passed, 1 skipped, 2 deselected (pdfdetach) in 24:42; pushed 2e995b52..f0f630b8 (B6fix, B8fix, B4, CONTRACT).
- 15:31Z check-in: #747 fd5d0882 — 6 checks green, test (3.11)/(3.13) still running; mergeable_state 'blocked' (the ruleset holding it until check passes — the lock works); up to date with main 5b907599; no review besides Codex's on 87396bdc. Re-armed trig_011hMhTADXzEZHhJzuqgjCT4 for 15:57Z.
- 15:37Z QUEUE as given to the operator (rule: dependencies first, then first-ready-first-merged):
  1 #747 (docs; tests finishing) -> 2 #746 (READY, 11/11 green on d81a1732; keeps v1.0.312) -> 3 #748 (catch-up;
  becomes v1.0.313: redo its version + installers after #746, and resolve importers/mpp_mpxj.py which both touch)
  -> 4 #750 (waits on the operator's Windows run; retargeted to main after #746, NOT holding #746) -> 5 #751, #752,
  #753 as each says READY (#751 and #752 BOTH claim ADR-0560 — the later one renumbers; #753 = A171A-A-D, ADR-0561,
  changes LODESTAR archive members: program_lookup.py, lodestar/shortcut.py, build_lodestar.py MODULES,
  test_lodestar_pyz.py MEMBERS, LODESTAR.pyz — #738 rebuilds after it) -> 6 #738 LAST (when finished).
  Told A171A-A (#746) and A171A-A-B (#750) of the swap. Context 53.7% at 15:37Z.
- 15:39Z #746 gates read from the API: 11/11 green on d81a1732, base = main 5b907599 (clean), draft, 4 commits all polittdj-attributed, NO review (no Codex comment, 0 reviews). Launched independent pre-merge review wf_dc0575dc-e34 (rv746). Rule: first ready first merged — #746 or #747, whichever clears its gates first.
- 15:44Z MERGED #747 (squash a4ac3e56, parent 5b907599, tree 730340b6 == head fd5d0882's tree; branch deleted; unsubscribed). Subscribed #746; told A171A-A to push nothing (A172 does #746's catch-up in wt/746, branch tmp-746 -> claude/friendly-franklin-gxzcls).
- 15:46Z #746 catch-up: merged main a4ac3e56 -> 748d5cbd (pushed): SESSION-LOG #747 then #746's two; LESSONS #746's two above #747's; #746's 'the OPERATOR merges' made true (coordinator merges). Doc tests 192 passed 16 xfailed; ruff clean. Commit came out authored polittdj despite git config user.email=noreply (env vars override?). CI running; review wf_dc0575dc-e34 running.
- ~15:55-16:05Z WAVE 3 returned (wf_cd34eca9-168) and carried in locally: dee654ae B4fix (103 red on pristine -> 193
  green; lead mutant: CR written as &#10; -> 2 red; 0 of 125,416 non-CR xlsx strings moved) and 24e70cb3 B9 (87 red
  -> 303 green; lead mutant: mixed pair allowed to set a target -> 2 red). B9 verifier: PASS-WITH-ISSUES, D1 test gap
  (V02: a re-keying mapping logged as two undo steps survives). B9 open items for stage C / the operator: a schedule
  dropped on a slot that held a schedule doc doesn't take its fields/target (not ruled); mixed pair refuses the
  switches (reading of D5); the action accepts Unique ID/Name/Start/Finish as extras (C's picker should not offer);
  a Unique ID past 10 digits can't be targeted; the G51 target picker is C's AND waits on the lead's OPEN Law-1
  ruling on the GET routes (/api/state and /export/* carry no per-session secret; D5's picker would list every task
  name) — CONTRACT ~:724, STAGE-B-PLAN :418.
- ~16:05Z regression run on 24e70cb3 started (regress-24e70cb3.log); WAVE 4 launched (wf_bf8be608-cae): B10 + verify,
  B5 + verify, B9fix (D1). Check-in trig_01RuSqzWA88HiPUUhMgUPy6a at 16:46Z (#746 merge when green + reviewed).
- 16:02Z (the 15:57Z check-in, delivered late): main a4ac3e56's own CI: cui-guard + lodestar-3.10 x3 green, browser/floor/test running. #746 748d5cbd: cui-guard, linux, windows, lodestar-3.10 x3 green; browser/floor/test running. Only #746 says READY. Next check-in trig_01RuSqzWA88HiPUUhMgUPy6a 16:46Z already armed.
- 16:06Z operator: '#753 failed' — it did not: its macOS lodestar-3.10 job was CANCELLED by GitHub ('The job was not acquired by Runner of type hosted even after multiple attempts'; macOS arm64 capacity), no step ran; test 3.11/3.13 still running. OPERATOR GAVE A STANDING OK: re-run, once per job, any job GitHub cancelled before a step ran; tell them after. A job that ran and failed still goes to them first.
- TODO at the 16:46Z check-in: #753's run 47362006110 (head 2849d03c) still in_progress at 16:06Z; when it completes, POST actions/runs/47362006110/rerun-failed-jobs ONCE (standing OK: the macOS job was never acquired), then tell the operator in one line.
- ~16:40Z #746 REVIEW (wf_dc0575dc-e34, build/rv746.md): MERGE-WITH-NOTES, nothing blocking. Law 1: base RAN a
  planted working-folder java in 14/14 relative cases, head in 0/14 (strace 15 -> 0 relative-name calls); six mutants
  killed; docs/version consistent; d81a1732 -> 748d5cbd differs only in docs (+ lodestar/README.md from main).
  Merge only on 748d5cbd's own green. NOTES -> owed:
  * LODESTAR (#738), lead's decision: BUILD "B7b" — lodestar/mpp_bridge.py still RUNS a working-folder java for
    PATH='.', an empty PATH entry, PATH='bin', JAVA_HOME='jdk' (reviewer's bridge/run_bridge.py) although ebb37133
    says "never looks in or runs from the working folder": gate JAVA_HOME with _full, walk only PATH's absolute
    folders on POSIX, refuse a non-absolute answer on Windows, name the passed-over settings, keep G22's twin tests
    green. Schedule: wave 5 beside B11 (no shared file). ADR-0556's paragraph on the bridge and the kickoff say the
    bridge reads a relative LOCALAPPDATA as written — stale since ebb37133.
  * #738 after merging main: nothing to port for G22 (_links_on_the_way, roots, globs unchanged); version must go
    above 1.0.312 (and #748's 1.0.313, #751's...).
  * POLARIS, for the operator later: SF_JAVA=java (bare) is read as <cwd>/java and RUN (by design, ADR-0553/0556 d4)
    — ruling: refuse a pin with no folder part?; /proc/self/cwd residual; installers' local MPXJ copy deployed
    without the SHA-256 manifest check (reproduced); lodestar/shortcut.py runs gio/py/powershell via bare
    shutil.which (reproduced) — #753 (ADR-0561) probably covers it: check at #753's turn.
  * Docs at 748d5cbd: HANDOFF.md:30 lists #747 open (line 193 says merged); NEXT-SESSION-PROMPT.md:45 still "the
    OPERATOR merges" — fix in #748's catch-up (it rotates and touches the kickoff).
- 16:24Z regression on 24e70cb3: 3169 passed, 1 skipped, 2 deselected (22:56); pushed f0f630b8..24e70cb3 (B4fix, B9).
- ~16:50Z #748 catch-up returned (wf_3363b8a1-9b2): merge of 5b907599 committed LOCALLY in wt/748 as 7a9f62ee (parents
  36704bc2 + 5b907599; NOT pushed). Full suite 9389 passed / 5 env fails (pdfdetach x2, 3 browser cases, same on
  main); parity 280 passed; CUI guard emulated OK. Verifier PASS-WITH-ISSUES: D1 the docs (HANDOFF 63-66, SESSION-LOG
  (c), ADR-0558 amendment) say main's 5b907599 code gives 427/162/8 on #748's three test files — wrong: 419/170/8
  (the scratch copy lacked tools/mpxj); N1 the 8-bit-MSPDI-under-.mpp garbling depends on the file (fuller
  declared ones are refused by MPXJ); N2 1,670 files + canary; N3 commit with explicit -m (done); N4 #748 now merges
  AFTER #746 -> v1.0.313 + rebuild installers again; N5 retitle #748 (says v1.0.310). FOUND (pre-existing, POLARIS,
  own PR later): an 8-bit MSPDI named .mpp/.mpt loads garbled via MPXJ while the same bytes named .xml are refused.
  PLAN: when #746 merges -> second catch-up in wt/748 (merge main = #747 + #746; resolve docs by build/748 rules;
  importers/mpp_mpxj.py changed on both sides -> targeted importer tests; v1.0.313; installers; fix D1/N1/N2 + the
  kickoff's "the OPERATOR merges"; gate) -> push once -> CI -> retitle -> merge.
- 16:46Z check-in: #746 748d5cbd floor + test(3.11) still running (blocked by the ruleset until check passes). #753's head moved to 0b684845 (its session pushed), so the cancelled run 47362006110 on 2849d03c is stale: NOT re-run.
- 17:01Z OPERATOR: 'taking forever' -> speed-ups: (1) overlap waves (carry a builder in before its verifier ends; next stage starts at once; verifier defects fixed after), (2) builders run <=3 mutants, verifiers the campaign; later PR: shard CI's test job. OPERATOR RULED: wind down POLARIS until LODESTAR 2.5.0 ships (weekly budget) — notes sent to A171A-A, -A-A, -A-B, -A-C, -A-D: finish the current PR, READY line, stop; #750 waits.
- 17:03Z B5 carried in EARLY (before its verifier): 0e... commit b7a2c58e; 122 red pristine -> 196 green; lead mutant prior_percent ignored -> 2 red. D1 (2 lines in restore_export) and D2 (prior_shape/prior_percent in alt text) ACCEPTED by the lead. F1 patch build/B5/lodestar_schedule_fields_lost.patch -> apply after B10 (B10 owns lodestar_schedule.py now).
- 17:03Z #751's session (A171A-A-C): #751 cannot go green before #746 is on main (7 tests need ADR-0556's 'Passed over:' naming; operator chose this dependency). After #746 merges, it merges main into #751, rebuilds wheel + installers, CI, then READY. Queue: #746 -> #748 -> #751 (dependency) -> #752/#753 as READY -> #750 (Windows run) -> #738.
- ~17:20-17:45Z OPERATOR: "Go" (after reviewing their A172 prompt — the lead's review: 14 corrections; recommended
  finishing stage B here and handing C-F to A173, 2.6 for drag + hand-added tasks). Committed: f508df14 B10 (16 red
  pristine -> 401 green; lead mutant MAX_HELD 5 -> 5 red), 9f0a4564 F1 (B5's "Nothing is drawn yet" fix: 2 red ->
  53 green), 1b59ed73 B9fix (V02 -> 1 red; 77 green), e5b3037d RULINGS 15-18 (operator, via the lead's 4 questions:
  hide + one line; MS Project Finish Variance in working days in 2.5.0; driving slack as defined; drag + hand-added
  tasks = LODESTAR 2.6). Wave 5 launched (wf_0557462b-230): B11 + B7b (+ verifiers; builders <=3 mutants).
  Java: the operator says POLARIS loads .mpp on their machine; candidates Git Bash / Miniforge / node-v24.14.1 /
  OpenJDK21U-jdk_x64_windows_hotspot_21.0.10_7; their PowerShell output did NOT reach us. Research wf_9fd02e12-bf1
  -> build/java/REPORT.md. Hand-off draft wf_4ee0d1cd-6c9 -> build/handoff/. Regression on 1b59ed73 running
  (regress-wave4.log) — push when green. Context 75.6% at 17:45Z.
- 17:38Z MERGED #746 (squash 34fdf5a4, parent a4ac3e56, tree 3ecd3b9c == head 748d5cbd's; marked ready via ccr endpoint; 11/11 green; review MERGE-WITH-NOTES). Numbers assigned by the coordinator: #748 v1.0.313 ADR-0558; #751 v1.0.314 ADR-0562; #752 ADR-0560 (no version); #753 v1.0.315 ADR-0561.
- 17:39Z LEAD SLIP: marking #746 ready triggered Codex's review (running 17:37:57Z); merged 17:38Z without waiting for it. Owed: read Codex's result on #746 (comment 7419227397) and report real findings; PROCESS FIX: mark a PR ready while its CI runs so Codex finishes before the merge.
- 17:44Z main 34fdf5a4's installer-smoke 'linux' FAILED (run 47389112603, job 145237361997): installed v1.0.312 answered HTTP 500 for /static/app.js ('static asset: HTTP 500', exit 22); no server traceback in the log; the SAME tree (3ecd3b9c) passed it on the PR at 15:49Z. A job that RAN and failed -> asked the operator before any re-run. ALSO (drafter): #738 has had NO CI since c67e281f — it conflicts with main (LESSONS-LEARNED.md) since #749, and GitHub runs no PR CI on a conflicting PR.
- 17:46Z OPERATOR: 'rerun' -> POST rerun-failed-jobs on main's installer-smoke run 47389112603 (once).
- 17:48Z pushed e5b3037d (B5, B10, F1, B9fix, rulings 15-18; regression 3212 passed) then merged main 34fdf5a4 into #738 -> a3552ba3 pushed (LESSONS conflict only; 316 passed incl. bridge twins with #746's code). #738 CI runs again.
