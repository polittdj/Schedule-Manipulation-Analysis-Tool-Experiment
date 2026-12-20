# Builder A notes — LODESTAR 2.8 build 3, stage 1 (this builder: Step 0 P11 + item 11 + record format 6)

Worktree `/home/user/wt/b3s1`, branch `b3-stage1` (local, never pushed). Base `ca810a01`.
Run everything with `PYTHONPATH=/home/user/wt/b3s1/src` from the worktree. Logs in `/home/user/wt/b3s1-logs/`.
Item 8 is NOT this builder's: the next builder adds it on top of these commits (see "Format 6 for item 8" below).

## Step 0 — P11 (before any edit)

### Pristine run (worktree at ca810a01, nothing edited)
Command: `pytest -q tests/reports/test_record_2_2.py tests/reports/test_onepager_deck_exports.py
tests/reports/test_onepager_painters.py tests/lodestar/test_lodestar_several_schedules.py
tests/lodestar/test_lodestar_deck_studio.py` → log `b3s1-logs/p11_pristine.log`.
RESULT: **228 passed, 0 failed** (253 s). All five pins green on the pristine tree.

### Scratch copies (never the worktree): `$SCRATCH/p11/laneF`, `$SCRATCH/p11/sessK`
- laneF: `Lane` gains a LAST field `p11_probe: int = 0` (reports/onepager.py).
- sessK: `LodestarState` gains `onepager_p11_probe: tuple[tuple[str, int], ...] = ()` (lodestar/server.py).

RESULT laneF (`p11_laneF.log`): **9 failed, 219 passed** — red BY NAME:
`test_lodestar_several_schedules.py::test_a_one_file_timeline_is_byte_for_byte_the_base_trees[*]` ×8 (only the
`state` digest differs; pptx/pdf/xlsx/record digests identical) and
`test_lodestar_deck_studio.py::test_a_fitting_list_is_the_old_studio_plus_three_keys`. The export byte pins
(test_record_2_2, test_onepager_deck_exports, test_onepager_painters) stay GREEN: no exporter serialises `Lane`; a
`Lane` field reaches only the layout JSON the studio state carries.
RESULT sessK (`p11_sessK.log`): **228 passed** — a default-valued session attribute moves none of these pins (the
session is never serialised whole; only `build_payload` reads it, key by key).

CONCLUSION (P11 now VERIFIED, scoped): (a) a new `Lane` field is NOT invisible — the studio-state and layout-JSON pins
catch it; (b) a new session attribute is invisible to every export as long as `build_payload` writes nothing for its
default. DESIGN THEREFORE: item 11 adds NO layout field — a chosen colour is carried in the EXISTING `Lane.color` and
legend `LegendEntry.color` ints (the override replaces the positional default), so default layouts are key-for-key
today's; the session gets `onepager_lane_colours: tuple[tuple[str, int], ...] = ()`; `build_payload` writes format 6,
`base` and `colours` ONLY when a chosen colour applies to a lane of the exported page. The "format 6 written when
nothing used" mutant below is the witness that the export pins catch a record change.

## Item 11 — design (QC-3: assumptions attacked below)
(pending)
