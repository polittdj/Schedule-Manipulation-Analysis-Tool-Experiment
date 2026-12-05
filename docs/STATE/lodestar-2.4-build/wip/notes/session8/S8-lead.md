# Session 8 (A174) — the lead's spine (times read off `date -u`; testimony: check it against the API and the tree)

- 01:15Z session created. Meter: `get_session` said max_tokens 400,000; the operator typed `/autocompact 1m` (then 1,000,000,
  threshold 901,600, source "settings"). `rate_limit_info`: `seven_day_overage_included` / `allowed_warning`.
- 01:17Z-01:21Z READ THROUGH THE API / ls-remote: `main` = `c04193ae`. #754 `merged: true`, merged_at 2026-12-04T21:49:18Z,
  merge commit `c04193ae`, its head `6480a871`. `main`'s CI #2153 (run 47432304257, push, `c04193ae`): **success**, updated
  23:09:17Z. `main`'s installer-smoke #898 (run 47432304177): **success**, updated 21:54:30Z. Open PRs: #738 (this), #748,
  #750, #751, #752, #753 — POLARIS, frozen, untouched.
- Session 7 was still pushing while this session started: `dbf823d4` (the merge of `main`, 01:15:41Z), then `b6afaec6` and
  `0ffe6a52` (documents, 01:18Z). A174 fetched twice and fast-forwarded to `0ffe6a52`. Trap confirmed: expect a late push.
- STEP A, checked (not re-done): `c04193ae` is an ancestor of `0ffe6a52`; `pip install -e '.[dev,browser]'` -> fastapi 0.141.1,
  playwright 1.65.3, pytest 9.1.1; `uv python install 3.10` -> 3.10.20; `build_lodestar.py --check`: current, 1,649,073 bytes.
- BASELINE regression set on `0ffe6a52` (`tests/reports tests/lodestar tests/web/test_monolith_split_contract.py -k "not
  pdfdetach"`, `LODESTAR_PYTHON310` set): "3324 passed, 1 skipped, 2 deselected in 1151.93s (0:19:11)", exit 0,
  01:20:09Z -> 01:39:24Z. The same counts as session 7's on `9c7c25f4`: the merge of `main` moved nothing in the set.
- 01:21Z the briefs made current: session 7's build folder died with its container, so `COMMON-S8.md` and `briefs/Ccore.md`,
  `briefs/Ccore-verify.md` (this folder) are session 7's with that path replaced, the checkout named `0ffe6a52`, the web
  stack's line made true (fastapi 0.141.1) and two bullets added (where the old `$B` files live now; work in a straight line).
  The cut itself is unchanged: B11's V1 / V3 are NOT folded in (after the reset, with the rest of stage C).
- 01:23Z THE OPERATOR, asked for the usage percentage and a go: "80-90 % - builder only" — start the builder; STOP and ask
  again before the verifier.
- 01:24Z C-CORE BUILDER started (one agent, effort high, the session's model): worktree detached at `0ffe6a52` in this
  session's scratchpad; its notes are kept there and copied here when it returns.
- Not subscribed to #738's events (a pair of notices costs about 40,000 tokens): CI is read through the API when needed.
- 01:57Z THE BUILDER RETURNED, DONE for the cut (33 minutes; the harness reported 411,960 subagent tokens, 93 tool uses).
  Its notes: `Ccore.md` (this folder). The LEAD'S OWN CHECKS, each run, on the MAIN tree:
  * red, then green: its new test file alone on the unchanged source: "48 failed, 1 passed in 4.07s"; after `git apply` of
    its diff (every file byte-equal to its worktree's): "49 passed in 6.37s". The archive rebuilt here is byte-identical
    to the one it built: 1,688,064 bytes, 59 members, SHA-256 `9fd8b48f…51ee4934`.
  * every changed source line READ (the diff of the nine `src` files). Whole-tree ruff / ruff format / mypy `src/` clean;
    bandit exit 0.
  * a BLACK-BOX run of the ARCHIVE as its own process under the real Python 3.10.20, HTTP only (`lead-probe-archive.py.txt`
    beside this file — a `.txt` because no `.py` is written under `docs/`): `Large Test File.mpp` and `Large Test File2.mpp`
    through the Java bridge; the Timeline's fields by form, an extra added, the Excel export; both Compare slots mapped;
    a target typed (landing `#lsSlack`), an EMPTY target does not clear, show on / off, pptx + pdf + xlsx 200, clear;
    a switch OFF and a clear with NOTHING loaded answer 303; every page `Cache-Control: no-store`; `/quit` stops it.
    "RESULT: ALL OK". (The probe's first run was the PROBE's defect: it took fields that select no task, and the pptx
    and pdf rightly answered 422.)
  * ONE mutant of the lead's, in a scratch copy: a left-out task's name written into the document's notes (so into
    what leaves) -> `::test_the_counts_line_says_flagged_selected_and_left_out_and_the_page_names_who` and
    `::test_a_typed_target_is_named_on_the_page_and_a_name_that_is_not_drawn_never_leaves` both FAIL (control: 2 passed).
  * two of its renders LOOKED AT (the unmapped pair in Dark; the mapped pair's driving-slack section in Dark).
  * THE REGRESSION SET with the work in: "3373 passed, 1 skipped, 2 deselected in 1141.09s (0:19:01)", exit 0
    (02:01:02Z -> 02:20:06Z) = the baseline's 3324 + the 49 new. And the product's eleven non-browser One-Pager page
    files of `tests/web` with the state-document guards: "230 passed in 44.24s" (three modules are shared with POLARIS²).
- 02:03Z THE OPERATOR, asked about the verifier: "Test build now (Recommended)" — NO verifier before the reset; it runs
  after 2026-12-10, before anything merges. The test build is "builder + lead checked, not independently verified".
- 02:04Z committed locally as `ced1bfd1` (the stop hook asked for a commit); PUSHED only after the regression set, as
  the operator's kickoff says. The test build's steps: `TEST-BUILD.md` (this folder).
- NOT RUN here: the browser files of `tests/web`, the whole suite (CI runs both on the push), anything on Windows.
