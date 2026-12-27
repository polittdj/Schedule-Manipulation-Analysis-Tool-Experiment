# B3 notes (builder 3 of 2.8.1: ruling R-A192-14, two panes named for what they colour)
- Code: `web/lodestar_studio.py` (`GROUNDS_WORDS` / `COLOURS_WORDS` hold every word of a pane; one `_lanes_form` draws both), `web/lodestar_actions.py` (`_colours` is
  2.8.0's again; `_grounds` is new; `_lane_picks` judges both), `lodestar/server.py` (routes, landing), the script (API map, four palette entries), the sheet (`.ls-lanes`),
  four restore sentences in `session_payload.py`. The archive is rebuilt.
- The rows need no element of their own: the swimlane's name IS the select's `<label for>`, laid beside it by the sheet. So the colours pane is 2.8.0's but for its words, one
  form class and one heading row, and the by-name strips take exactly those (and the whole new pane and entry) off: no pinned digest and no census line changed.
- A list column of 200 px: the longest choice, "Light tint of its bar colour", is 145 px of text; a proportional column cut it at 360 px. The rows take the 24 px the pane keeps for its
  close button, which stands beside the title only.
- `colours` does not read `ground{n}` and `grounds` does not read `colour{n}` (neither taken nor judged). A `ground` not sent still leaves its swimlane alone; a `colour` not sent is no choice, as in 2.8.0.
- Bytes: b1/bytes.py, stride 4, against a192-base: 236 cases, 1,180 pairs, 0 differ. And b3/bytes7.py (White / Grey / none in turn on every swimlane, Compare's push on), against
  eb6ffe96: 127 cases, 635 pairs, 0 differ (the same script sees every one of 66 shared cases differ from its no-background twin in all five files).
- Red first: the new tests on eb6ffe96's `src/`: 157 of 283 red in lane_grounds, lane_colours and menus. Browser file: 17 red before its time ran out.
- LEFT, by the brief ("four restore sentences and nothing else there"): the ten refusals of a BENT record in `session_payload.py` still say "swimlane colours" / "swimlane backgrounds"
  (a record no export writes); and, exports being held byte for byte, the workbook's settings rows still say "swimlane colour 1", "swimlane background 1". README, USER-GUIDE and DESIGN-SYSTEM still name the one old pane: the lead's.
- Mutants on a scratch copy (b3/mut.py): 17 of 17 red by name (each Default clearing the other, the other's field taken, a wrong landing, a missing route, a label or heading
  repeated, names or order swapped, an old name in the palette or the restore, the script without `grounds`), and three sheets with a broken row in the browser file itself.
- A NEW ACTION is pinned in four places by its absence: the hand items' walk, the progress page's walk (both compare to `ACTIONS`), and the API map's anchor in two mutation tests.
