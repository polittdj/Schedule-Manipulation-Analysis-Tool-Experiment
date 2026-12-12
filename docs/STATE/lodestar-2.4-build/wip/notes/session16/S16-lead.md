# S16-lead — session 16 (lead A182, Fable 5.2, Ultracode on), started 2026-12-10 23:52Z — the lead's running notes (WORKING FILE)

Times are UTC, each from `date -u` in the command that wrote it; ET in anything said to the operator. Testimony for the next lead:
the tree and the API are the truth.

## 23:52Z-00:06Z — start: the card's two actions, the merge of main, the lanes re-made, four chains launched
- THE CARD'S MEASUREMENT: `get_session` at 23:52Z, BEFORE the operator's `/autocompact 1m`: `context_usage.max_tokens` 1,000,000
  (no `autocompact_state` reported yet; the container's own `~/.claude/settings.json` did not exist). ADR-0567's repo entry WON.
  After the command (~23:53Z): threshold 901,600, effective_window 980,000, source "settings". The meter (token_audit.py, run from
  the scratchpad, never copied into a checkout): 164,793 of 920,000 = 17.9 % at the first reading (ceiling ASSUMED, not measured).
  `rate_limit_info`: `seven_day_overage_included` / `allowed_warning`, resets 2026-12-17 05:00Z — the percentage is the operator's
  to say (asked).
- THIS SESSION'S OWN BRANCH is `claude/gallant-carson-8qzjsc` (at main a6e81648, untouched): it is for the POLARIS hotfix
  (R-104). The build stays on `claude/nice-fermi-vwsjau` (#738), worktree `/home/user/wt/b738`; the main checkout is never built in.
- READ THROUGH THE API (~23:54Z): main a6e81648 CI #2231 success. #738: `mergeable_state` "dirty" since #758 merged — which is why
  NO pull_request run existed for any head after 1bd831ae. CI #2230 (1bd831ae): seven jobs green, "lodestar on Python 3.10
  (macos-latest)" cancelled by GitHub with no step and no runner, `check` skipped. Not re-run (the head has moved; the operator's
  standing OK covers one re-run of such a job on a CURRENT head).
- THE MERGE OF MAIN INTO #738: 0f800349 (committed 23:56Z, pushed right after). One conflict (LESSONS-LEARNED: main's 2026-12-10
  entry, then this branch's 2026-12-09 entries); state-docs tests 24 passed; ruff clean; the archive current (1,848,003 bytes).
  CORRECTION: the merge commit's message says main's run was read "23:58Z"; it was read about 23:54Z (a time written from memory —
  A181's lesson, repeated once by A182).
  CI #2232 on 0f800349: in progress at 00:05Z; installer-smoke #941: success.
- THIS MACHINE (a new container): S = `/tmp/claude-0/s/194192913051/scratchpad`, B = `$S/build` (notes, lanes, wt/SPL, wt/LS, wt/LX,
  wt/HOT, scratch). `/tmp/claude-0/s/563901153162/scratchpad` is a symlink to S, so paths inside A181's notes resolve. Set-up:
  `pip install -e '.[dev,browser]'` (from the main checkout), playwright 1.63.0, uv python 3.10.20; Java 21, LibreOffice, poppler,
  xvfb-run present; 4 cores, 15 GB.
- THE LANE TREES: each patch of `session15/wip/` applied clean with `git apply --index` at its own head (SPL e0a0c215: 11 files;
  LS 1bd831ae: 13; LX 2c32671f: 11). GONE: every A181 agent's scratch and the operator's own .mpp (R-101).
- READ BY THE LEAD: NEXT-LEAD-PROMPT, LEAD-RULINGS-A181 whole, S15-lead whole, both lane briefs, every lane RETURN (LS-FIX1,
  LS-RV1, LX-FIX1, LX-RV1 — the four A181 had not read: all "lead_ruling_needed: none", LS-RV1 PASS, LX-RV1 PASS), SPL-V1-RETURN,
  SPL-FIX1.md, LX-V2.md, DESIGN-P-v2 section 1. Rulings R-101 … R-104 written (`LEAD-RULINGS-A182.md`).
- LAUNCHED (one workflow per chain; each stops on a `lead_ruling_needed`; returns are terse):
  * C' — `lane-chain-s16` run wf_aaaabf01-7b6, lane SPL from FIX1 (a successor finishes the R-99 fix under R-102) -> RV1 (Opus;
    its own implementation of L1's words; V1's mutants re-created from their descriptions) -> V2 (Fable) -> FIX2 -> RV2.
  * lane S — the same script, run wf_debc2bb7-74c, from V2 (Fable; R-103's measurement in its lens) -> FIX2 -> RV2.
  * lane X — the same script, run wf_0ad4a70f-e4d, from V2 (Fable; a successor of the stopped one) -> FIX2 -> RV2.
  * POLARIS hotfix — `polaris-print-hotfix-design` run wf_5b7177ff-c17 (Opus designer measures the defect red on main in the
    real dialog and designs from measured candidates -> Opus attacker -> fold; nothing built; the lead rules before any build).
  The scripts and this session's common brief are in `session16/briefs/`; the C' lane brief (new) in `session16/lanes/SPL.md`.
- ASKED OF THE OPERATOR (00:06Z, in chat, numbered, each with its default): their weekly Fable percentage; their .mpp again (it
  died with the container); may a restored file ever LOWER the session's marking (default: never).

## 00:07Z-00:29Z — the operator's three answers (R-105, R-106); the lead moves to Opus 5.5 (R-107); a reminder set
- "1. Fable is at 86%  2. I will but I will have to do it from my computer tomorrow, so remind me then  3. Do whatever you recommend".
  (1) -> R-106: Fable only for the three second verifiers (LS-V2, LX-V2 running; SPL-V2 queued) and the lead until switched.
  (2) -> a reminder for 2026-12-11 08:45 ET (trig_01Ezj6sr7TP8esBbEKuQWwG7). (3) -> R-105: a restore may raise the marking, never
  lower it — lane S item 8, for its fixer after LS-V2 (lane brief amended).
- The lead recommended switching the lead to Opus; the operator typed `/model claude-opus-5-5` (~00:28Z) -> R-107.
- 00:29Z: LS-V2 has measured R-103 (no released or current writer omits the marking key: the premise stands) and read CPython's
  webbrowser / os.startfile for 3.10 and 3.13 (the win32 simulation is faithful at the Python level). LX-V2 and the hotfix
  designer are writing; SPL-FIX1 (the successor) is running. CI #2232 on 0f800349 still in progress.

## 00:55Z-01:25Z — rulings R-108 (lane X), R-109 (C'), R-110 (lane S); LANE X IS DONE (both loops closed)
- LX-V2 (Fable): 0 PRODUCT; T-W1 (38 of 41 POLARIS workbook routes untested), J1 / X2 to the carry-in JOIN (R-108: S and X are
  carried in TOGETHER). FIX2 (Opus) fixed T-W1, T-X1, X3 in tests; RV2 (Opus) PASS. Lane X waits for lane S.
- SPL-FIX1 (successor) finished R-99 and stopped on R-102 (b)'s survivor (an unread work week hides a stop strictly between)
  -> R-109: the withhold reaches every date of a pause; MF15 pinned. Its successor is running (wf_aaaabf01-7b6 resumed).
- LS-V2 (Fable): items 1-7 and fixer 1 HOLD; LS-V2-F1 (R-103 confirmed: absent marking keeps Unclassified), six LAW 1 survivors,
  X1 / X2 TEXT -> R-110 (X1: correct the words, not the rule; G1 fail closed; E1 fixed words; D1 / D2 / H1 / N3 to lane R;
  H2 / P1 backlog). FIX2 running (wf_debc2bb7-74c resumed).
- 01:22Z check-in: all chains alive; CI #2232 on 0f800349: every job green but test (3.11) / (3.13), running. Notes not pushed
  until it finishes (a push cancels it).

## 01:22Z-03:59Z — check-ins 1-3; R-111 … R-114; CI #2232 GREEN; notes pushed
- CI #2232 on 0f800349 (the merge of main): completed/SUCCESS, `check` success 02:53Z (test (3.11) took 2 h 56 min).
- R-111 (C' re-verify 1 REOPEN: calendars the reader cannot build -> withhold, the class), R-112 (the hotfix design NOT ruled:
  its first attack was cut off; a second attacker launched, wf_5cbfb3c6-903), R-113 (lane S re-verify 2 REOPEN on four unmoved
  interop pins + Nd on the form route; a successor fixer), R-114 (C' re-verify REOPENED a third time on hand-built calendar
  shapes -> an ALLOWLIST of calendar shapes, not a fourth list; the census decides its reach).
- LESSON for LESSONS-LEARNED (stage F): a fail-closed rule stated as a list of BAD inputs ("withhold when the calendar is X, Y or
  Z") was reopened three times by three re-verifiers, each with the next hand-built shape; the remedy is a list of GOOD inputs
  checked first. Enumerate what you read exactly, not what you misread.
- PATCHES: `wip/<L>-staged.patch` (the predecessors' work in the index) + `wip/<L>-unstaged.patch` (this session's edits); to
  re-make a lane: `git worktree add --detach <dir> <head> && git -C <dir> apply --index <L>-staged.patch && git -C <dir> apply <L>-unstaged.patch`
  (heads: SPL e0a0c215, LS 1bd831ae, LX 2c32671f). New files of this session are in the unstaged patch only if a fixer staged
  them with intent-to-add; the lead checks `ls-files --others` before relying on it.

## 04:00Z-05:22Z — lanes S and X DONE and CARRIED IN (c0ecd6b2); the hotfix design ruled (R-116) and building
- Lane S: RV2 PASS after R-113 (59 of 59 mutants). Lane X: RV2 PASS (26 of 26). The join (wt/JOIN at 2abbacab): 3-way equal on
  the five shared files; JOIN step built J1 (red on lane X alone) and X2 (the toast); the independent review CLEAN (0 asserts
  loosened in 6 changed test files; 167 files, 5,021 passed). The lead read the whole src diff (R-115), rebuilt LODESTAR.pyz
  (sha256 da5aeb8b…, = the reviewer's copy), built the wheel (pip-installed `build` into this container: it was missing) and
  regenerated the nine installers (SF_MPXJ_REF=163d1942…, fetched shallow): test_installers 75 passed.
- c0ecd6b2 = lanes S + X + join + archive + installers on #738 (fast-forward of 2abbacab).
- POLARIS hotfix: second attack complete (FINDING Z: Size 175 %); DESIGN-H-v3 ruled (R-116, Q1-Q9 YES); `polaris-hotfix-build`
  (wf_2450ee44-4a3) running: Opus builder in wt/HOT, then Fable V1 / V2 (Opus fallback), each with fix + re-verify.
- C': third re-verify of loop 1 (R-114 allowlist) running.
- The operator's workaround amended: Margins "Default" AND page Size 100 %.

## 05:15Z-14:31Z — C' and the hotfix through their loops; Fable spent; C' CARRIED IN; the TEST BUILD delivered; hand-off final
- Rulings R-117 … R-130 (see the rulings file). C' DONE (22614e19); the operator's file back (R-126) and probed through the BUILT
  archive: PASS. Test build at 2cd680cd, downloaded back and its sha256 checked. Fable's week spent at 13:01Z (R-128).
- The hotfix: HOT-FIX2 (R-128: Selection only, wiring and scroll survivors) running at the hand-off.
