# The byte check of 2.10.0 (rules: COMMON.md; plan step 0 and 5, R-A195-10)
Write ONE script, `docs/STATE/lodestar-2.4-build/wip/notes/session26/lead-byte-check.py.txt` in the main checkout (the only file you write there), run as `python bc.py TREE OUT SHARD N [plant]` and
`python bc.py diff OLD NEW N`. Start from session24's script. S = /tmp/claude-0/s/136670852619/scratchpad; work in `S/bytes/`; `S/base` = clean `bee6f306`, never edit it. 
- The claim it must be able to refute: with no timescale chosen, a later tree equals 2.9.0 byte for byte under ONE fixed program name. No put-back helper.
- Legs: (1) all 761 deck cases: PowerPoint, PDF, Excel, record, layout JSON, and session24's "chosen" variants (colours, backgrounds, a hand item); (2) what those lack: date windows on list cases, a Timeline of several schedules, split tasks
  (Large Test File pair, Hard_File), risks with windows, "Pushed by" on; (3) a real `LodestarState` leg: the page state that `/api/state` answers and the whole page's HTML for both pages, for at least 40 of the cases and for the
  schedule cases, volatile parts (port, token, time) removed by name; (4) the painted slide: `lodestar_slide.js` of the TREE paints at least 12 layouts in Chromium and the SVG's outerHTML is hashed.
- The date is fixed. Two runs on `S/base` must be equal. Then plant faults in a COPY and see each one named: a month label moved 0.05 pt; an empty `tiers` key in the layout; an empty key in the record; a changed foot sentence; a changed
  headline on the page; a changed menu entry; one coordinate changed in `lodestar_slide.js`. A leg that misses its fault is not done.
- All shards together finish in under 4 minutes on 4 processes; say the time. Keep base's result in `S/bytes/base/`.
