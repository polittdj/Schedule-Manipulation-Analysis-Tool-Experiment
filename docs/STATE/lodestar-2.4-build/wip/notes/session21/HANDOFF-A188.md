# Lead A188 → next lead: LODESTAR 2.7.0 build 2, mid-build hand-off (2026-12-20, ~06:20Z)

This session stopped because the token guardian tripped (93.7 % of the measured compaction point). It is NOT the repo's
docs/STATE/HANDOFF.md rotation: that and the session-close ritual happen at build 2's close.

## Read first
- The approved plan, with the operator's rulings, the plan attack and the QC-3 premise results: copied beside this file
  as `PLAN-A188.md`.
- PR [#764](https://github.com/polittdj/Schedule-Manipulation-Analysis-Tool-Experiment/pull/764): draft, the
  long-running build PR (merge commits only). Branch `claude/lodestar-2-7-build2-1797735945`, head `b829f99` at
  hand-off.
- The PR comment of 05:4xZ explains the two red CI cells.

## Done (all on the build branch)
- **Stage 1 merged:**
  - B1 (item 2, `b1-item2`): `reports/schedule_push.py`; `link_free`/`Rulers` lifted with output unchanged;
    LevelingDelay as an attribute; "Pushed by (Unique ID)" and "Why" appended in Excel, the change log and the DATA
    drawer; not on the slide or PDF (negative check held).
  - B2 (item 10 + debts A/B, `b2-item10-debts`).
- **Lead ruling `bf26ebe`:** FS/SS links are history only for a task started in BOTH files. A task that started between
  the files, or whose Actual Start vanished in CURRENT, is judged on all its links.
  - Checked by hand on TP4 (v3→v4 17 pushed by 15; 22 and 23 by 17; v2→v3 18 by 14).
  - Populations: LTF→LTF2 619 pushed / 94 own; Hard_File→_updated 9 / constraint 1 / leveling 4 / own 1 / none 1
    (UID 187, no links in); _updated→_updated2 83 / 1 / 1 / sequence 1 / own 2.
  - Mutants red: literal rule (7 red), no started rule (4), started-since branch removed (3).
- **`22d6bc2`:** the six-field messages say "Excel columns".
  - `ffdc0a2`: deck-studio census ITEM10_WORDS.
  - `66f712b`: the sheet-word census types `_SIX_SHOWN`.
- **TEST BUILD 1 handed over (`b829f99`):** `session21/test-build/` holds the zip, SHA256 and TEST-BUILD.md (checklist,
  known issues, PowerShell steps).
  - The pyz is `ffdc0a2`'s tree with only its VERSION line changed ("2.7.0 TEST1 2026-12-20 ffdc0a2"), sha256 227996f6….
  - Smoke-tested on py3.10.
  - Its .mpp intake reproduces the 16-row Hard_File table.
  - The GitHub download hashes identical.

## CI on ffdc0a2 (run 50585812757)
- All test shards, the floor and the browser job are green except two known causes:
  1. the sheet-word census, fixed in `66f712b`;
  2. `test_embedded_wheel_is_in_lockstep_with_the_source_tree`, red BY DESIGN until close-out rebuilds the wheel and
     nine installers with the version bump (build 1 precedent, steward skill).
- The browser job took 39 min against a ~25-min budget. Record this; it is not a failure.
- CI on `b829f99` was running at hand-off. Read its result first.

## In flight (NOT finished)
- **Stage 2, B3 (item 9), was still running at hand-off** (workflow wf_366cd179-317, worktree `/home/user/wt-b3` in the
  OLD container, which the new session will not have).
  - Its first 3 commits (`36f482f`, `f0e1a97`, `061263c`) are pushed as `claude/lodestar-2-7-b3-item9-wip`. Anything it
    committed after 06:15Z is LOST.
  - Brief: `session21/B3-BRIEF.md`.
  - Lead ruling in it: MAX_HELD 4 → 8 (6 Timeline parts + Compare's prior and current); the 7th file is refused by
    name; a live slot is never let go.
  - Next lead: read the WIP commits, then relaunch one Opus-high builder from that branch to finish the brief. Its
    return carries lead_ruling_needed.
- **The operator is running test1.** Their first try failed on a PowerShell typo (a trailing comma), and they were sent
  the corrected command. Await PASS/FAIL. A FAIL is fixed on the build branch before test2.
- **Still asked of the operator:**
  - Fable 5.2's weekly % (`get_session` shows no rate_limit_info);
  - the MS Project Task Path "Driving Predecessors" check on ~5 of the 16 Hard_File tasks. Item 2's RULE stays
    UNVERIFIED without it; only its per-link arithmetic is SSI-checked (99/99).

## Next, in order
1. Finish item 9 (above) and integrate. Then:
   - the negative check: a one-file Timeline must be byte-identical;
   - re-pin once;
   - CI.
2. ONE verifier on the frozen stage-2 tree:
   - Fable if the operator reports headroom, else Opus as a recorded deviation;
   - it attacks item 2's numbers first;
   - one loop of verify, fix, re-verify.
3. TEST BUILD 2 (`mk_test_build.sh`: recipe in `session15/briefs/mk_test_build.sh.txt`; zip flat with the pyz,
   LODESTAR.bat and the 28 `tools/mpxj` files, like session20/21). The operator's PASS on test2 is the merge gate.
4. Close-out:
   - ADR-0578, with the amendment block for ADR-0577 §11 recording build 1's PASS and merge `da131f94`, and a
     "POLARIS² behaviour changes" section (the debt-B pivot: '3/1/75' → 1975);
   - version 2.7.0 / v1.0.323;
   - rebuild the wheel and installers LAST;
   - session-close: HANDOFF rotation, SESSION-LOG, LESSONS, README "What changed in 2.7.0";
   - CI green;
   - the lead squash-merges.

## Known, recorded
- Two POLARIS² caption browser tests (`test_onepager_caption_browser.py::…clears_the_last_band…[3,40]`) fail in the
  build container on pristine `abc21c3` too (font metrics, 0.5 px). They are not build 2's.
- Two `test_pdf_export` pdfdetach tests fail in the container on main too (an environment shim).
- The local full-suite chunks time out in the container under a builder's load: CI is the witness.

## Lessons to write into LESSONS-LEARNED at close
- "Started" judged on CURRENT alone misreads every task that started between the files. The builder flagged it; the
  recon's own cites caught it.
- A lead rewording of one UI sentence moved two censuses (deck-studio digests, sheet-word TABLE). Grep the census
  modules for a reworded constant before pushing.

## Addendum (06:45Z): B3 finished after the hand-off
- B3 (item 9) completed with 5 commits, HEAD `2183ec6`, pushed as `claude/lodestar-2-7-b3-item9-a188-final`.
  - CORRECTION: `claude/lodestar-2-7-b3-item9-wip` was NOT updated. Another session (most likely the next lead) had
    already pushed 3 commits there at 06:31Z (`235a3bf`, `292569f`, `44dcaf9`), and A188 did not overwrite them.
  - The two lines of work overlap only after `061263c`: B3's `3137b88` and `2183ec6` against that session's census
    fixes. Whoever integrates compares the two and takes one, or merges them.
- Its full structured return is in `session21/B3-RETURN.json`. A188 did NOT verify any of it. The next lead reads it
  whole and re-verifies every claim before integrating (QC-1/QC-2): the one-file byte-identical negative check, the G36
  bound at 8, format 5, and 2.6.0's refusal.
- So the next lead VERIFIES and INTEGRATES B3's branch rather than relaunching a builder.
