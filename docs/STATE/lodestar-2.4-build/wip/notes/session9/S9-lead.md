# Session 9 (A175) — the lead's spine (times read off `date -u`; testimony: check it against the tree and the API)

- 23:40Z session created on branch `claude/nice-fermi-vwsjau`. `get_session`: `session_context.model` and
  `user_switched_model` = `claude-opus-5-5`; `configured_model` = `claude-fable-5-2`. **THIS LEAD RUNS ON OPUS 5.5, NOT
  FABLE** — so the prompt's "re-checked by you on Fable" cannot happen in this session: every NUMBERS / LAW 1 item stays
  marked for a Fable turn (stage E, after the reset 2026-12-10 05:00Z) — told to the operator at once.
  Meter (CONTEXT_CEILING=400000, `max_tokens` 400,000): 42.7 % at the first turn (the fixed preamble).
- 23:41Z `git fetch origin`; ls-remote: branch `1807d003`, `main` `c04193ae` (#754's squash); merge-base = `c04193ae`, 0
  commits behind. `pip install -e '.[dev,browser]'` exit 0; `uv python install 3.10` → 3.10.20 at
  `/root/.local/share/uv/python/cpython-3.10-linux-x86_64-gnu/bin/python3.10` (also `/root/.local/bin/python3.10`).
- Read: NEXT-SESSION.md "Session 8 (A174)" whole; S8-lead.md 08:54Z → end; STAGE-RULES.md whole; plan9's REVISION-D2.md,
  D2-PLAN.md, `_COMMON-D2.txt`, `briefs/D2a.md` whole. NOT yet read whole: CONTRACT.md (111 KB — read by part when a
  ruling needs it), briefs D2b, D2t, D2c, D2p, D2e (read at their group's cut). The six questions re-asked ~23:45Z (chat).
- D2a's anchors re-run on `1807d003` (grep): `ADDED_2_5` 0 hits; `build_layout(` at `web/onepager.py:247` and `:256` only;
  `ADDED_2_4_ITEMS` `onepager.py:1617`; `LEGEND_SIZES = (6.5, 5.75, 5.0)` `:1668`; `size_notes` `:1901`; `legend_zone`
  `:2772`; `Placed` `:2915`; `when_drawn` `:3172`; `item_done` `:3189`; `CompareRow` `onepager_compare.py:228`;
  `PlacedCompare` `:1292`; `slack_day_note` `:415`; `format_days` / `MINUS` / `format_signed_days`
  `schedule_slack.py:141/149/152`; `_SLACK_WHERE` `web/lodestar_studio.py:2100` ("…does not draw driving slack yet.").
- **L6 CHECKED ON REAL FILES** (`lead-probe-l6-stop.py.txt`; the vendored MPXJ `MpxjToMspdi`, then the probe reads the
  MSPDI's `<Stop>`): every in-progress task carries a Stop — `Large Test File` 108 of 108, `Large Test File2` 92 of 92,
  `Hard_File_updated4 24 hour calendar` 4 of 4; every 100 % task has Stop == Finish (609, 634, 70, 32 of 32 in
  `Hard_File_updated3`); no 0 % task has one. The plan's percent x calendar-length point against Stop: `Large Test File`
  median 1.54 d, max 514.12 d (74 of 108 off by > 1 d); `Large Test File2` median 25.55 d, max 1021.57 d (92 of 92 > 1 d).
  E.g. UID 4136 at 80 %: start Tue 09/05, finish Mon 05/11, Stop Fri 05/31, the calendar point Mon 10/27. So the plan's
  "the reader holds no Stop/Resume" is FALSE (`schedule_read.py:355` `_Standard("Stop", "Stop", "date")`; `SchedTask.values`
  carries every stored field) and its calendar guess is far off on the operator's kind of file. UNVERIFIED: that MS
  Project's Gantt progress bar ends exactly at Stop (a look at UID 4136 in MS Project settles it); an odd row: the 24-hour
  file's UID 267 at 99 % has Stop == its start.
- ~00:05Z (12-06) WORKFLOW `wf_3ab87b51-a56` launched (plan only, four agents on Opus at high effort): L6-plan (revise D2a
  for Stop: the item's stored Stop, NO STOP → NO SPAN, the record carries Stop, L5 folded in as a refusal by name) and
  recheck (every load-bearing line of the plan and the six briefs on `1807d003`), then an attacker and a folder.
  Outputs: `$B/plan9/REVISION-D2a-L6.md`, `$B/plan9/briefs/D2a-r2.md`, `$B/plan9/RECHECK-1807d003.md`, notes `$B/notes/`.
- THE LEAD'S RULINGS on the D2 plan: L2 (the done mark) YES; L3 (a target name too long for one legend row at 5.0 pt reads
  "Unique ID N") YES; L4 (`Placed.progress` = the clamped percent) YES; L5 FOLDED INTO D2a (D2a now owns
  `reports/session_payload.py` for Stop): a record's percent outside 0..100 is REFUSED BY NAME; L6 YES — the finished part
  ends at the STORED Stop, reduced by the Finish rule; no Stop stored → no span (Law 2: never a guess). Q1-Q8: the defaults.
- ~00:10Z THE OPERATOR ANSWERED (question box): O3 "At the Stop date (Recommended)"; O1 "Shade + thin line (Recommended)";
  the marking question "A Flag field"; O2 in their own words: "Figure out a way to show all request fields on all tasks
  even if you have to go to two pages or more.  The goal is to keep it all on one-page." — NEITHER A nor B: nothing gives
  way; one page first, more pages only when it cannot fit. That is PAGINATION, the feature of the SHELVED 2.3 unit
  (CONTRACT ruling 9: `claude/lodestar-app-updates-q4xos3`, still on the remote at `580e652e`; "If its features
  (pagination, a 7-pt floor, 11 x 17) return, they are rebuilt on top"). D2a does not depend on it (its fields are per
  item; b.8's "left off by name" stays until pagination replaces it). Still open: the second start's port; Edge's bar.
- ~00:15Z THE OPERATOR, asked when pagination is built ("Right after 2.5.0 (Recommended)" / "Inside 2.5.0"): **"Inside
  2.5.0"**. So 2.5.0 gains a stage the contract did not have: PAGINATION (call it stage P) — nothing left off for space,
  every selected field on every task, one page first, more pages only when it cannot fit; rebuilt on top of the shelved
  2.3 work (ruling 9). Its PLAN is launched now (plan only, beside the L6 revision): `$B/planP/`. D2 keeps its order
  (D2a → {D2b, D2t, D2c} → D2p → D2e); where P lands in that order is the plan's to propose and the lead's to rule.
