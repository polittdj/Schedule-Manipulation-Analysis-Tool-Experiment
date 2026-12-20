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

## Item 11 — what was built (commits b0b25aad, then the test commits)

### QC-3 — the plan's load-bearing assumptions, attacked before/while building
| # | Assumption | Check | Result |
|---|---|---|---|
| A1 | A chosen colour can ride in the existing `Lane.color` / legend-chip `color` ints, so no layout field is needed | P11 laneF: a `Lane` field moves 9 pins; the override path (`lane_colour`) leaves default layouts key-for-key (p11_after run below) | SURVIVED |
| A2 | A session attribute with a default is invisible to every export | P11 sessK: 228/228 green | SURVIVED (scoped: `build_payload` must write nothing for it) |
| A3 | The exact export hues can't all be used in the dark views | recomputed (scratch `lane_shades.py`): dark 2E5C9A 3.02→ needs k=7, 7B3F9E k=8, A0334F k=8, 556B2F k=2; contrast k=3/3/3; console k=5,1(orange),6,6 | SURVIVED (P6 holds; the lead's 2.87/2.81/2.84 were vs #070B11; vs the slide ground #0E1520 they are lower) |
| A4 | Bright/print `-done` by THE TONE RULE equals `LANE_TONE` | recomputed: 10/10 equal in both | SURVIVED |
| A5 | Released 2.7.0 refuses a format-6 record by name on all three carriers | ran the released archive (sha256 3da39125…, `git show 027bfdc4:lodestar/LODESTAR.pyz`) under `python -I` on this tree's exports (scratch `derive270/`) | SURVIVED: "the record is format 6; this program reads formats 1, 2, 4 and 5." ×3, nothing restored |
| A6 | Polaris² restores records | grep: only LODESTAR wires `restore_export` | FELL (narrowed the Polaris² impact — see below) |
| A7 | Tests' minimal `Session` objects carry every protocol attribute | first pin run: 102 AttributeError (snapshot) | FELL → `OnePagerSnapshot.onepager_lane_colours` has a default and `snapshot()` reads defaulted fields with `getattr(…, default)` |

### Design (as built)
- **Names:** `reports/onepager.py` `LANE_COLOUR_NAMES` = Blue, Orange, Green, Purple, Gold, Teal, Rose, Olive, Steel,
  Brown (LANE_PALETTE order). Name fit: "Rose" for A0334F is more raspberry/crimson than rose; "Steel" (4A6FA5) and
  "Blue" (2E5C9A) are both blues (Steel lighter, greyer) — kept as decided.
- **Key:** `colour_key(name)` = `_lane_key` (whitespace removed, casefolded). Compare looks a lane up by the same key of
  its deck name (Compare's own merge key also folds punctuation; a choice matches the FIRST spelling's whitespace/case
  key).
- **Layout:** `build_layout` / `build_deck` / `deck_trial` / `_timeline` and the Compare four take
  `lane_colours: Mapping[str, int] | None`; `lane_colour(choices, key, default)` returns the choice when it is an int
  0-9, else `index % LANE_COLORS`. `_Scene.colours` carries each lane position's colour to `Lane.color` and the chips.
  NO new layout field.
- **Session:** `onepager_lane_colours: tuple[tuple[str, int], ...] = ()` (sorted by key) on the protocol, the snapshot
  (defaulted), `LodestarState`, Polaris²'s `SessionState`; in `lodestar_history.CONTENT`; in all four layout-cache keys.
- **Action `colours`** (`lodestar_actions._colours`): `action=default` clears every choice; `action=apply` (default)
  takes `lane1`/`colour1`… — colour "" removes that lane's choice. Every pair judged first; refusals (unknown lane on
  this page, unknown colour, unknown verb, no pair) end "Nothing changed." Log label "Swimlane colours changed" /
  "Swimlane colours back to default" (no lane name in the log).
- **Rail form** `form#lsColours` in "2 · Shape the slide" (`lodestar_studio._colours_form`): per swimlane drawn
  (`drawn_lanes(deck)`, first spelling, CONTINUED stripped) a hidden `laneN` (name whole) and a `colourN` select
  ("Default (<place colour>)" + the ten names, `data-ls-auto`), Apply (`data-ls-nojs`), Default colours. Routes
  `/onepager/colours`, `/onepager-compare/colours` → `colours`; landing `#lsColours`; JS `API.colours`.
- **Screen = export:** `lodestar_slide.js` paints colour c as `--lane-{c % 10 + 1}` (`-contrast`, `-done`; the progress
  legend glyph `--lane-1`). `lodestar_tokens.css` carries 10 lane tokens × 3 per view (dark `:root`, bright, contrast,
  console, `@media print`). Bright/print = LANE_PALETTE / LANE_TONE exactly. Dark views: METHOD = the hue mixed toward
  white by the least whole percent k that reaches ≥3:1 against `--bg-panel`, the 7 % band over it and `--bg-void`, with
  the best G19 ink ≥4.5:1; per channel `(c*(100-k)+255*k+50)//100` (a mix toward white keeps the HSV hue). `-contrast` =
  G19's best of three; `-done` = THE TONE RULE. `--viz-N` tokens unchanged. Generator scripts kept in the scratchpad
  (`gen_lane_tokens.py`, `write_lane_css.py`); the test recomputes everything.
- DISCLOSED: Bright's Gold (B8860B) is 2.50:1 and Teal 3.18 / Orange 3.32 against Bright's white ground — the
  export's own hues, used exactly as decided (the brief asks 3:1 of the dark views only).

### Record format 6 (reports/session_payload.py) — and how item 8 joins it
- `EXTENDED_FORMAT = 6`, `FORMATS = (1, 2, 4, 5, 6)`, `BASE_FORMATS = (1, 2, 4, 5)`.
- A format-6 record is its base record with `format: 6`, `base: <1|2|4|5>` and what only 6 carries. Today:
  `colours: [[swimlane name, colour name], …]` — only the EXPORTED page's swimlanes that have a choice, in the page's
  first-seen lane order (`page_lanes`). Written ONLY when that list is non-empty; else the base format, byte for byte.
- `base_format(rec)` is THE accessor for every lists rule (`check_format`, `export_refusal`, `restore_payload`'s
  format-5 branch, `onepager_actions` list-slot detection and `_record`'s parts branch).
- `extended(rec)` is THE ONE PLACE an extension joins: `check_format` refuses a format-6 record for which it is False
  ("carries nothing only format 6 carries"), and refuses `colours` on any other format.
- **FOR ITEM 8 (next builder):** add the hand items' slot (e.g. `lists["manual"]`) as a format-6-only slot:
  (1) `extended()` → `bool(rec.get("colours")) or bool(lists.get("manual"))`; (2) `parse_payload`'s slot check
  (`slot not in LIST_SHEETS`) must admit `manual` for format 6 only, and `check_format` must refuse it on any other
  format (mirror the `colours` elif); (3) `build_payload`: set `format 6` + `base` when colours OR hand items exist (the
  `rec.update` at the end); (4) XLSX: a settings series or a sheet of its own (≤13 columns); (5) the Title settings key
  beside `colours` in `onepager_actions._record` and its reader in `_payload_from_deck` (which already turns a
  `colours` key into format 6 — do the same for hand items). No new format number is needed.
- XLSX settings: `("base format", n)`, then `("swimlane colour N lane", name)` / `("swimlane colour N", colour)`;
  `payload_from_sheets` reads them back (series via `_labelled_series`; a broken series → `[None]` → refused by name).
- Title alt text (`_record` settings) carries `colours`; `_payload_from_deck` rebuilds a format-6 record from it, so a
  deck that lost its custom XML keeps its colours (no loss sentence needed). 2.7.0 reading such a deck (record lost)
  ignores the unknown Title key — DISCLOSED, unavoidable (2.7 is released).
- **Restore:** `colours_of(rec)` judged before the session is touched (the deck path does not pass `check_format`).
  After: every lane of the restored page takes the record's choice or none; a choice for a lane NOT on that page is
  kept. Sentence: " The file's swimlane colours were applied (N)." or, when a no-colour record reset choices,
  " This slide's swimlanes are back to the default colours: the file chose none for them." — nothing when nothing
  changed (a default session restores with today's sentence).

## Tests added, and how each was seen RED first (QC-1)
- `tests/lodestar/test_lodestar_lane_colours.py` (31): run with `PYTHONPATH=<scratch pristine src at ca810a01>` →
  **31 failed / 0 passed** (`b3s1-logs/red_lane_colours_pristine.txt`; no `colours` action, no format 6, no
  `colour_key`). One test (`test_the_same_choice_again_is_no_step`) first passed on pristine (both calls "Unknown
  action" → no step): strengthened to assert the first call IS a step, then red.
- `tests/lodestar/test_lodestar_lane_tokens.py` (12): run from a scratch copy of the tests beside the PRISTINE src and
  static files (the module reads the sheet by path) → **12 failed** (`red_lane_tokens_pristine.txt`). A 13th
  (a guard on the helper, green on pristine by nature) was removed rather than kept un-red.
- `tests/lodestar/test_lodestar_lane_colours_browser.py` (5): pristine tree → 5 failed (no `colour_key`); and this
  tree's layouts painted by the PRISTINE `lodestar_slide.js` + `lodestar_tokens.css` (scratch `oldpaint/`) → 4
  failed by assertion: no shape carries a `--lane-N` token (`red_lane_colours_browser_oldpaint.txt`); the fifth is the
  mutation twin.

## Mutants (scratch copies of src, one edit each; `scratch/mut/run_mutants.py`, log `b3s1-logs/mutants.log`)
| Mutant | Edit | Red by name |
|---|---|---|
| M1 format 6 written when nothing is used | `build_payload`: `if colours:` → `if True:` | lane_colours `test_format_6_is_written_exactly_when…`, `test_a_record_without_colours_puts…`; test_record_2_2 ×16 (every carrier + 2.4.0 export pins); several_schedules `test_one_file_writes_format_4_byte_for_byte` (19 in all) |
| M2 colour keyed by index (place) | layout keys `str(deck index)`, action stores the lane's place | 29 of lane_colours incl. `test_a_choice_follows_its_swimlane_by_name_onto_a_reordered_list_and_the_other_page` |
| M3 2.7 accepting format 6 | `check_format`: `got not in FORMATS` → `not in (*FORMATS, 6)` | `test_lodestar_2_7_refuses_a_format_6_record_by_name[pptx,pdf,xlsx]` |
| M4 the six-hue screen mapping | served `lodestar_slide.js` `laneNo` → `c % 6` (in-memory) | `test_mutation_the_six_hue_mapping_is_named` (browser) + tokens `test_the_painter_paints…` |
| M5 undo forgets colours | drop `onepager_lane_colours` from `CONTENT` | `test_undo_and_redo_cover_the_colours`, `…overrides_the_lane…`, `…default_restores…`, `…same_choice_again…` |
| M6 layout cache key forgets colours | drop it from web/onepager.py keys | `…overrides_the_lane…`, `…default_restores…`, `test_undo_and_redo_cover_the_colours` |
| M7 restore ignores colours | `colours = {}` | `test_format_6_round_trips_on_every_carrier[pptx,pdf,xlsx]`, `test_a_deck_that_lost_its_record_keeps…` |
| M8 Title alt text drops colours | `_record`: no `settings["colours"]` | `test_a_deck_that_lost_its_record_keeps_its_colours_from_the_title` |
| M9 xlsx reader drops colours | `payload_from_sheets`: `if lanes or named` → `if False` | `test_format_6_round_trips_on_every_carrier[xlsx]` |
| tokens (in memory) | Bright lane 1 = dark shade; Dark lane 1 = export hex; shade 1 % too light; ink/tone off the rule ×3 | the five `test_mutation_*` in test_lodestar_lane_tokens.py, each naming exactly its view-N |
Item 8's mutants (hand item dropped by remap; mark painted when off) are the next builder's.

## Re-pins (each a change BY DESIGN; class named)
| Pin | Old → new | Class |
|---|---|---|
| `test_session_payload_uid.py:154`, `test_lodestar_surface_uid.py:766` | `FORMATS == (1, 2, 4, 5)` → `(1, 2, 4, 5, 6)` | FORMAT-6 READ (format list) |
| `test_session_payload_uid.py` refused-format param | `[…, 6]` → `[…, 7]` | FORMAT-6 READ (6 is no longer "any other") |
| refusal sentences in `test_session_payload_uid.py` ×2, `test_lodestar_lane_s_fail_closed.py` ×2, `test_lodestar_restore_api.py`, `test_session_payload_schedule.py` | "reads formats 1, 2, 4 and 5" → "… 1, 2, 4, 5 and 6" | FORMAT-6 READ (sentence lists the formats) |
| `test_lodestar_several_schedules.py::_without_add_control` (BASE_ONE_FILE "state" ×8) and `test_lodestar_deck_studio.py::_as_2_6` (H_DIGESTS) | the colours form `id=lsColours` taken off BY NAME (exactly one per slide rail), digests UNCHANGED | RAIL CONTROL ADDED (item 11); every other byte still pinned. Without the strip, only `state` moved (pptx/pdf/xlsx/record digests identical — p11_after run) |
| `test_lodestar_progress_browser.py` (`_hue`, span/rest tokens, contrast inks 1-10, `_SPAN_HUES`, `_FIRST_LANE`, progress key `--lane-1`, mutation anchor `--lane-2-done: #D99464;`) | `--viz-PAL[c % 6]` → `--lane-{c % 10 + 1}` | SCREEN = EXPORT (painter mapping). Note: "11-lanes" no longer tells place from colour (both mod 10); deck-page-2 still does |
| `test_lodestar_page_space_browser.py` (`_tone`, `_INSIDE_INKS`, the bright switch-on ink set, the G20 mutant's recolour views) | black-only Bright inks → {black, white}; recolour in Bright/print only → every view | SCREEN = EXPORT (G19 per lane hue: black on Orange/Gold/Teal, white on the rest; dark views' darker lanes take white) |
| `test_lodestar_studio_api.py::OWNED` | + `onepager_lane_colours` | UNDO CONTENT grown by design |
Comments fixed (the maps' two wrong ones): `reports/pptx.py` LANE_PALETTE comment; `test_lodestar_page_space_browser.py`
`_PAL` comment (now `_LANES`, with the WAS).

## POLARIS² changes (shared code)
- `web/state.py` `SessionState.onepager_lane_colours = ()` (never set by Polaris²) and `OnePagerSnapshot` /
  `OnePagerSession` gain the field; Polaris²'s layout-cache keys carry it. No behaviour change: its layouts get
  `lane_colours={}`, i.e. today's colours.
- `reports/session_payload.py` reads format 6 and its sentences list "1, 2, 4, 5 and 6". Polaris² wires no restore
  door (grep: only LODESTAR calls `restore_export`), and its exports never write format 6 (no choice is ever set).
- `onepager_actions.load_list`'s "this workbook is a LODESTAR export" sentence decides a schedule's export by
  `base_format` — a 2.8 format-6 export of a schedule is told as a schedule's (the 2.7 code would have offered its
  `List (restore)` sheet as a list). Shared by design.
- `reports/onepager*.py` `build_*` gain the keyword `lane_colours` (default None = today).

## The chunked suite (≤2 in parallel; logs in /home/user/wt/b3s1-logs/)
| Chunk | Result | Failures |
|---|---|---|
| `tests/reports` (`suite_reports.log`) | 3696 passed, 2 failed, 2 skipped (27:42) | the two known `pdfdetach` env reds (`test_pdf_export.py::test_pdfdetach_lists_the_attachment…`, `…agrees_with_pdfdetach…`). Skips: `test_onepager_date_runs.py:1851` (LODESTAR_PRISTINE_SRC unset — a 2.2.1 comparison) and `:2062` (no Python 3.10) — not browser tests |
| `tests/lodestar` (`suite_lodestar.log`) | 3176 passed, 5 failed, 25 skipped (34:45) | all 5 were this build's moves, fixed and re-run green (`refix.log`: 98 passed): `test_lodestar_deck_browser::test_one_slide_has_no_pager_and_the_old_dom[×2]` (DOM census re-pinned, measured), `test_lodestar_progress_page::test_every_studio_call…` (the colours action now driven), the two API-table mutation anchors (`studio_browser`, `schedule_page_browser`). The 25 skips are all "no Python 3.10" (py310 / converter_pin / lane_s_dates) — none is a browser test |
| `tests/web/test_onepager*` (`suite_web_onepager.log`) | 584 passed, 2 failed (15:45) | the known `test_onepager_caption_browser[3, 40]` |
Earlier targeted runs on this tree: the five P11 pins (after the named strip), the FORMATS pins (`fmt_pins2.log` → fixed),
`test_monolith_split_contract.py` + `test_lodestar_pyz.py` (124 passed), progress/page-space browser files.

## Extra witness: default layouts unchanged (P11 for layouts)
`scratch/probe/layout_digests.py`: the 761 deck JSONs of `tests/reports/deck_population` (deck cases + schedule family)
digested under this tree and under the pristine src → every digest equal (combined sha256 68fc74c4…). Teeth: the same
script under P11's laneF src (one default `Lane` field) → all 761 digests differ (combined 1580ddab…).

## UNVERIFIED / left for others
- Python 3.10 runs (py310 tests skip here: no 3.10 in this container) — CI's `lodestar-py310` job is the witness.
- The four LODESTAR views rendered by eye (render-verify) — the tokens test recomputes every contrast and the browser
  test resolves Bright and print; dark/contrast/console were not looked at as pixels. Builder B's render-verify covers it.
- 2.7.0 reading a format-6 DECK WHOSE RECORD WAS STRIPPED: it would restore without the colours (2.7 ignores an unknown
  Title key). Not testable against a fixable program (2.7 is released) — disclosed.
- The command palette / tour do not mention colours (item 12's menus will).

## For item 8's builder (next)
See "Record format 6 … how item 8 joins it" above. The session/undo/snapshot/cache-key pattern for a new attribute is
the one `onepager_lane_colours` followed (protocol, defaulted snapshot field, LodestarState, Polaris² SessionState,
CONTENT, the four cache keys, `OWNED` in test_lodestar_studio_api). The rail form pattern is `_colours_form`. The
state-pin strip pattern is `_without_add_control` / `ITEM11_COLOURS` (a new rail control is taken off BY NAME).

---

# ITEM 8 — hand-added tasks and milestones (builder A8, successor of A11; started on 7eebe261)

## Design (decided before the first edit; QC-3 attacks below)
- **Storage = kept apart, merged at DRAW time.** `st.onepager` stays EXACTLY the derived document (every
  derivation — remap, parts, target/slack, `timeline_parts`, `holds_parts`, `_differs` — sees what it saw
  before). The hand items live in `st.onepager_manual: tuple[OnePagerItem, ...]` and the drawn Timeline is
  `onepager_common.timeline_doc(st)` = `onepager.with_hand(st.onepager, st.onepager_manual)`: the derived
  items, then the hand items (so a NEW swimlane lands LAST, first-seen order). Every reader that draws,
  tabulates, links or exports reads `timeline_doc`; every reader that DERIVES keeps `st.onepager`.
  Rejected: storing the hand items inside `st.onepager` and re-merging after each writer (every derivation
  would have to strip them first — `_with_state`'s `int(it.uid)`, `timeline_parts`' Part(1, doc),
  `_differs` — a trap per site). That rejected design is the survival test's red-first mutant.
- **A Timeline of hand items only**: `with_hand(None, hand)` is a document of its own, `derived = "hand"`
  (`HAND_DERIVED`), no rows, source "". Its record has NO list slot (format 6, base 1, `lists: {}`).
- **Item**: `OnePagerItem.manual: bool = False` (LAST field; the 2.4 repr rule hides it at its default).
  Key `m{n}` (n = 1 + the highest n held); uid ""; `file = "Added by hand"` (the Schedule column reads it
  through the existing `it.file or doc.source`); row 0 (never shown: the row/UID cells of a hand item are
  empty); shape "task"/"milestone".
- **Clearing**: the page's Clear; a list or schedule loaded into the Timeline's list slot that REPLACES a
  list (`st.onepager` not None before). Loading into an EMPTY slot (a Timeline of hand items only) keeps
  them — "replacing" read literally (decision recorded; the plan's "outlive a new upload" vs the brief's
  "a new file replacing the list counts as a new list": the brief is the later, more specific text).
  Re-map, add/remove part, target, slack, window, title, colours, links: kept (they never touch it).
- **Removing one** drops the logic links that name its key too (a removed hand item never comes back
  under its key; a link left behind could re-attach to a later `m{n}`).
- **The mark**: `Placed.manual` (a hand item, always) and `Placed.dashed` (drawn with the mark), both
  `False` by default and STRIPPED from `layout_json` at their default (`ADDED_2_8_ITEMS`), so a layout
  with no hand item is key-for-key today's. Legend kind `"manual"`, label "Added by hand (dashed outline)",
  only when the mark is on and a hand item is on the page. Session `onepager_manual_mark: bool = True`.
- **Record (format 6)**: root `"manual"` — `[{key, lane, name, shape, start, finish, manual: true}]` —
  and `"manual_mark"`, written ONLY when a hand item exists. A root key, not a `lists` slot: every
  rule over `lists` (`_check_parts`, payload_tables' list sheets, the restore's per-slot readers) then
  stays as it is. XLSX: a sheet of its own, `Hand items (restore)`, 7 columns (≤ 13), and the setting
  `added-by-hand mark`. Title alt text: `manual` + `manual_mark` in the settings; each hand shape's own
  alt text adds `"manual": true` (only on hand shapes) so the deck fallback never rebuilds it as a row.
