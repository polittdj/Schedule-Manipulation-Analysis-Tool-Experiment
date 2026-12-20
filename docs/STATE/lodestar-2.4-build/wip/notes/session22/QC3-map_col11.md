# Item 11 (swimlane colours): read-only map of where lane colours come from and where they are used in LODESTAR 2.7.0 (main @ 290c518)

**Headline finding:** the on-screen preview and the PowerPoint/PDF exports do not paint lanes the same colours today. Only lane colour 0 is in the same family (both blue, different shades). From lane 1 on they differ: for example, lane 1 is orange `C55A11` in the export but cyan/teal (`--viz-1`) on screen.

I did not edit, build or commit anything. I ran only:
- greps;
- in-memory Python probes on `src`, writing nothing to the tree;
- a brute-force contrast calculation.

## 1. Where a swimlane's colour comes from

**A. The colour index (one number per lane, computed in the layout).**
- A lane's colour is its first-seen position over the whole list, modulo 10. In code: `Lane.color = sc.index[li] % LANE_COLORS`.
  - Timeline: `reports/onepager.py:4472-4484` (`Lane(...)`); the field is declared at `onepager.py:3190-3199`.
  - `LANE_COLORS = 10` at `onepager.py:1636`.
- First-seen order covers the items, then the risk register. Lane names that differ only by case or spacing are merged (`_lane_key`) at `onepager.py:4155-4172`. A deck page uses the deck index at `onepager.py:4211-4213`; a single slide uses its own order at `onepager.py:4249-4250`.
- Compare does the same: `reports/onepager_compare.py:2244-2253`, index at `:1896-1898` and `:1935`.
- Legend lane chips use the same number: `("lane", name, index[li] % LANE_COLORS)` at `onepager.py:4293-4297` and `onepager_compare.py:1971-1975`. The legend entry's field is `color: int` at `onepager.py:2898`.
- The layout reaches the browser whole, through `layout_json` → `asdict` (`onepager.py:4839-4841`, `onepager_compare.py:2808-2809`, served at `web/lodestar_studio.py:1292-1293`).
- Probe (12 lanes, run in memory): indices 0–11 gave colours 0,1,…,9,0,1.
- No hex value is stored anywhere in the layout. The colour depends only on where a lane sits.

**B. Export palette (PPTX and PDF): `reports/pptx.py:132-143`**
- `LANE_PALETTE` = `2E5C9A, C55A11, 3A7D44, 7B3F9E, B8860B, 1F8A8A, A0334F, 556B2F, 4A6FA5, 8C6D46`.
- `LANE_TONE` (the finished part of a bar) at `pptx.py:152-163` = `1E3C64, D99464, 26512C, 502967, D1B060, 6DB3B3, 682133, 37461F, 30486B, 5B472E`. Each tone follows the rule `(13*hue + 7*pole + 10)//20` (`pptx.py:145-151`). That rule exists in `src` only as this table; it is written as code only in a test (`tests/reports/test_onepager_progress_exports.py:467-469`).
- Lane band = `tint(hue, 0.07)` and name block = `tint(hue, 0.16)` (`tint` at `pptx.py:222-225`). Edge strip = the hue itself.
- Inside-bar text ink = `contrast_ink(fill)`: the best of white, `1C2330` and black (`pptx.py:246-259`). It applies only when `lay.date_runs` is on (`inside_ink` at `pptx.py:262-270`).
- The PDF imports the same `LANE_PALETTE` and `LANE_TONE` (`reports/pdf.py:91-92`).

**C. Browser palette (preview, full-screen slide, print): `web/static/lodestar_slide.js:51,69-78`**
- `PAL = [3, 1, 2, 5, 4, 6]` and `laneHue = PAL[color mod 6]`, painted as `var(--viz-N)`. Inside ink is `var(--viz-N-contrast)`; the finished part is `var(--viz-N-done)` (`:152`).
- So the browser has only 6 hues, applied to a 0–9 index. Its hue is `PAL[(index mod 10) mod 6]`.
- The `--viz-N` values in `web/static/lodestar_tokens.css`:
  - **Dark** (the `:root` base): `140-145`, ramp values at `36-79`. `--viz-1` cyan-400 `#33DECD`, `-2` gold-400 `#FFCB5C`, `-3` blue-400 `#6BA1FF`, `-4` violet-400 `#A98BFF`, `-5` green-400 `#43D585`, `-6` red-400 `#FF6B6B`. Contrast inks = `--accent-contrast` (`158-163`); done tones at `171-176`.
  - **Bright** (the default view): `254-259`. Cyan-600 `#0E9E93`, gold-600 `#D18E1E`, blue-500 `#4784F5`, violet-500 `#8A66F0`, green-600 `#1B8B4F`, red-500 `#EE4343`. Ink is black (`264-270`); done tones at `271-276`.
  - **Contrast**: `339-350` (literal hex values).
  - **Console**: `414-425`.
  - **Print**: `@media print` at `641-713` forces Bright's values in every view.
- Band opacity comes from `web/static/lodestar_studio.css`: `.lss-band{fill-opacity:.07}` (`:379`), `.lss-namebg{.16}` (`:380`), `.lss-sum-bg{.12}` (`:383`). Lane name text uses `--text-primary` (`:382`).

**D. The mismatch, worked out (bright screen and print versus export):**

| Lane colour | Screen / print | Export |
|---|---|---|
| 0 | blue `#4784F5` | blue `2E5C9A` |
| 1 | cyan `#0E9E93` | orange `C55A11` |
| 2 | gold `#D18E1E` | green `3A7D44` |
| 3 | green `#1B8B4F` | purple `7B3F9E` |
| 4 | violet `#8A66F0` | amber `B8860B` |
| 5 | red `#EE4343` | teal `1F8A8A` |
| 6–9 | repeat blue, cyan, gold, green | 6 more distinct hues |

- Two comments claim the browser matches, and both are wrong for LODESTAR. `pptx.py:131` ("browser paints the SAME index through the `--lane-N` theme tokens") is true only for POLARIS²: `onepager.js:30` with `sf-themes.css:56`, whose daylight `--lane-1..10` equal `LANE_PALETTE`. `tests/lodestar/test_lodestar_page_space_browser.py:353` also claims the six-hue order is the export palette's. LODESTAR serves neither `onepager.js` nor `sf-themes.css`: they are absent from `STATIC_ASSETS` (`lodestar/server.py:213-235`).
- Smaller differences between screen and export: the summary box is 0.12 opaque on screen but `tint(…, 0.10)` in exports (`pptx.py:1956-1964`, `pdf.py:1288-1296`). Screen bands are translucent; export bands are opaque tints (ADR-0577 §disclosed 3, `docs/adr/0577-…md:240-242`).

## 2. Every place that uses a lane colour

**Preview / full-screen / print (`lodestar_slide.js`):**
- lane band, name block and 3-pt edge: `:298-304`
- Compare summary box: `:314`
- bar and diamond fill: `:336`, `:350-358`
- ghost outline (stroke): `:344-346`
- `--bar-ink` on the item group: `:340`
- finished part `--viz-N-done`: `:152`, `:360`
- legend chip: `:240`
- legend "progress" glyph, always hue `PAL[0]`: `:229-230`
- year shading (item 7): `:279-285`

**PPTX (`reports/pptx.py`):**
- Timeline lanes: `1675-1691`
- items: `1694-1741`
- labels and inside ink: `1446-1471`
- finished part: `1474-1503`
- legend chip: `1795-1797`
- progress legend: `1505-1508`
- Compare lanes: `1938-1953`
- summaries: `1955-1964`
- items and ghosts: `1978`, `2016`, `2030`
- legend chip: `2194-2196`

**PDF (`reports/pdf.py`):**
- `_lanes`: `870-892`
- items: `1182`, `1311`
- ghosts: `1324`, `1337`
- inside ink: `961`, `1003`, `1400`
- finished part: `970-990`
- legend: `1048-1050`, `1077-1079`
- summaries: `1288-1296`

**XLSX:** not coloured. The workbook writes one empty fill (`reports/xlsx.py:63`), and no lane hue reaches it.

**Readers:** `pptx_read`, `pdf_read` and `xlsx_read` read no colour back; there is no `srgb` or colour match in them.

**Item 7 fix (build 1, ADR-0577, `docs/adr/0577-…md:114-121`):**
- On screen, a year's shading rectangle now ends at `lanes_y0`, so it no longer runs under the lanes (`lodestar_slide.js:279-284`). Year and month lines still run to `lanes_y1` (`:285`, `:292`).
- PPTX and PDF still draw the year band at full height (`pptx.py:1630-1639`, `pdf.py:822-831`; `_YEAR_SHADE` = `F5F7FA` / `EAEEF3` at `pptx.py:180`). Their opaque lane tints cover it, and it shows only in the 2-pt gaps between lanes.
- The band rule itself is unchanged: lane colour at 7% opacity.

## 3. Is the colour in the saved record? No; it would need a new field

- `build_payload` (`reports/session_payload.py:520-596`) writes format, program, page, title, window, today, marking, lists, links and risks. There is no lane or colour key, because colour is recomputed from position.
- Formats: `FORMAT=2`, `SCHEDULE_FORMAT=4`, `PARTS_FORMAT=5`, `FORMATS=(1,2,4,5)` (`:96-99`). `check_format` refuses unknown formats by name (`:313-359`).
- `parse_payload` validates only the keys it names (`:640-675`). **INFERRED:** an older LODESTAR would silently ignore an extra root key rather than refuse it. That is the trade-off between a format bump (refused by name, as format 5 is refused by 2.6, `:91-95`) and an optional key (silently lost).
- The record travels in three carriers, and each would need the new field:
  1. PPTX custom XML part, plus the Title alt-text settings (`pptx.py:1048-1051`, built by `web/onepager_actions.py:1039-1048`; pinned by `tests/reports/test_record_2_2.py`).
  2. PDF embedded file.
  3. XLSX settings sheet. `payload_tables` (`session_payload.py:1110-1134`) and `payload_from_sheets` (`:1240-1315`) rebuild only the keys they name. A new key is lost in an XLSX round-trip unless it is added to both.
- Session state:
  - `LodestarState` has no colour field (`lodestar/server.py:339-373`).
  - Undo/redo restores only `CONTENT` (`web/lodestar_history.py:37-50`), so a colour field must be added there.
  - The layout cache key must change when colours change (`web/onepager_common.py:256-271`).
- Precedent for layout fields: new fields go LAST, with a default that draws nothing, and are listed in `ADDED_2_x` tuples so digests can strip them (`onepager.py:1690-1720`). There is no precedent for a field on `Lane`.

## 4. Contrast and legibility constraints

- **`docs/DESIGN-SYSTEM.md` §0 (`:12-15`) and the LODESTAR section (`:338-346`):** "a hex lives once, as a token on `:root`, never at a call site." The only exception is the marking pair. A free user-chosen hex painted as `fill="#…"` would break this rule. Choosing from a fixed token palette would not.
- **Inside-bar text (G19) must reach 4.5:1** (`DESIGN-SYSTEM.md:304-313`). It is enforced per hue and per view by `tests/web/test_onepager_bar_ink.py` and by `tests/reports/test_onepager_painters.py:1410-1452`. The lowest current print value is 4.783 (white on `8C6D46`).
- **Computed for any colour (brute force, step 3):**
  - Exporters, choosing from white / black / `1C2330`: never below **4.58:1** (worst `5D60FF`).
  - On screen in a dark view, the ink candidates reduce to white / `#070B11` (`lodestar_tokens.css:150-163`). Some colours then fall to **4.44:1** (worst `248A1E`), below the floor. **INFERRED:** a free picker would need a per-lane computed screen ink, or a restricted palette. I did not compute contrast or console separately.
- **Finished-part tone and 1-pt mark:** the tone must keep the ink at 4.5:1 and the mark at 3:1 against bar and tone (`test_onepager_bar_ink.py:386-435`, `:567`; `test_onepager_progress_exports.py:491-498`). For a custom hue the tone would have to be computed by the rule; today it is a fixed table and a set of fixed tokens.
- **Lane name and summary text in exports are safe for any hue:** `1C2330` on `tint(h, .16)` is at least 10.84:1, and on `tint(h, .10)` at least 12.63:1 (computed).
- **No guard checks a bar against the slide background.** **INFERRED:** a near-white lane colour would leave bars hard to see, since they are outlined in white (`pptx.py:1731-1739`).
- **CUI marking is separate from lane code:**
  - Screen bars: `_MARKING_COLOURS` `#502b85` / `#007a33` with white text (`web/lodestar_shell.py:80`), guarded by `tests/lodestar/test_lodestar_frame_browser.py:711-779`.
  - Export strips: `_CUI = "4B2E83"` (`pptx.py:165`, used at `:1605` and `pdf.py:797`).
  - No lane-palette code touches these. Note that the export purple `4B2E83` is not the screen's `#502b85`; this predates the build and is outside this scope.
- **Existing collisions a picker should consider:**
  - The medium-risk triangle colour is `B8860B` (`pptx.py:199-204`), the same as `LANE_PALETTE[4]`.
  - The data-date line is `C00000` (`pptx.py:165`).
  - On screen, risks use `--status-*` tokens (`lodestar_studio.css:425-428`).

## 5. Tests that pin colours or exported bytes

**Colour pins:**
- `tests/reports/test_onepager.py:526`: lane 0's PPTX fill equals `tint(LANE_PALETTE[0], .07)`.
- `test_onepager_painters.py:1292` and `:1419-1452`: the palette has 10 entries, plus the ink set and ratios.
- `test_onepager_progress_exports.py:442-498`: `LANE_TONE` follows the rule and equals POLARIS² daylight `--lane-K-done`. The PDF uses the same object.
- `tests/reports/test_onepager_deck_layout.py:366-381` and `tests/reports/deck_oracle.py:627-631`: `ln.color == index % LANE_COLORS`, and the chip colour matches.
- `tests/reports/test_onepager_deck_render.py:599`: done-part fill equals `LANE_TONE`.
- `tests/lodestar/test_lodestar_deck_page.py:379-402`: uses `LANE_PALETTE.index(bar)`, so it breaks if a fill is outside the palette.
- `test_lodestar_page_space_browser.py:353-362` and `tests/lodestar/test_lodestar_progress_browser.py:263-529`: the `_PAL=(3,1,2,5,4,6)` mapping and the `var(--viz-N)` fill shape.
- `test_onepager_bar_ink.py` (165, 298-304, 374-584): `--viz-N-contrast` and `-done` per view.
- `tests/lodestar/test_lodestar_lane_bands_browser.py` (item 7; 19 cases): the oracle reads computed hue and background from the DOM, so it follows a colour change. It mutation-tests the old painter.
- `tests/web/test_onepager_deck_render.py:642`.

**Byte pins (sha256 hashes of exports or layouts, not golden files):**
- `test_onepager_painters.py:1573-1626` (`_MAIN_BYTES`, 8 subjects × PPTX + PDF).
- `tests/reports/test_onepager_deck_exports.py:354-545` (F3 "a fitting deck exports the old bytes": PPTX, PDF, XLSX).
- `test_record_2_2.py` (six whole exports, plus the carrier and Title alt text).
- `tests/reports/test_onepager_date_runs.py:1733-1750` (layout-JSON population digests, with `ADDED_2_4` stripped).
- `tests/reports/test_onepager_progress_layout.py:290`.

**INFERRED consequence:** the default (no colour chosen) must reproduce today's PPTX/PDF bytes and today's layout JSON exactly. Any new `Lane` or record key must be omitted when it holds the default, or stripped like the `ADDED_2_x` tuples, or every pin must be re-pinned with the change proven by class.

## Not determined
- I did not render the four views in a browser (no Playwright run). Screen colours come from reading the tokens, not from pixels.
- I did not compute the inside-ink floor for arbitrary colours in the contrast and console views.
- The full test suite was not run. The environment has no `fastapi`, so `tests/reports/deck_population` would not import; I probed `reports.onepager` and `reports.pptx` directly.

## Lead rulings needed
1. Whether build 3 first makes the preview match the exports (ten print hues against six `--viz` tokens), since "change colours" presupposes one colour per lane.
2. Free hex picker or a choice from a token palette, given §0 and the 4.44:1 dark-view shortfall.
3. A format bump or an optional record key, and how colours are keyed: by lane name through `_lane_key`, or by index.
4. Whether colours apply on screen and print as well as in exports, and whether user colours carry into dark views.

No user memory bore on this task, and none was used.