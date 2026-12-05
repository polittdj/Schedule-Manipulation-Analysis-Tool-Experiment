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
