# verify-prose NOTES (read-only re-derivation of the prose auditor's 18 findings)

Started: Fri Dec  4 03:07:49 UTC 2026 (read with date -u)
Tree: HEAD 2067c991 on main @ 2fe49955 (git rev-parse read)
Source of findings: /tmp/claude-0/s/490878426883/scratchpad/wf2/result_4.json (F01..F18) - testimony until checked.

## Log
- 03:07Z: tree clean (git status --short empty); HEAD 2067c991; origin/main 2fe49955. The 8 documents' sha-256 = the auditor's sha_final.txt
  (so its line numbers still hold). My sha list: sha_start.txt.
- Read in full: result_4.json (18 findings), FACTS.md, ADR-0555 (509 lines), HANDOFF.md (183), SESSION-LOG newest entry (20932-21025),
  NEXT-SESSION-PROMPT section 14 (l.29-63), LESSONS newest entry (l.438-510), README (201), USER-GUIDE l.335-397, DESIGN-SYSTEM l.255-325.
- Auditor's F07 claim (its notes Step 5b/22/30): of 142 CURRENT-bar Compare fallback labels on rows of their own, 10 have a side clear of own
  ghost+connector; 5 also clear of every other item's ink on the row: compare-024 (R), -058 (L), -095 (R), -192 (R), -218 (L).
  I must re-derive with my OWN method (not its free_side2.py).

## F07 - my own check (scripts/f07_free_side.py -> logs/f07_on.log, out/f07_on.json; 03:12:58Z-03:13:38Z, 39.6 s)
Method: pop.build over the 324 Compare cases; ink read through the repository's oracle (orc.scene: boxes + glyphs with owners);
label width recomputed from the glyph tables (om.text_width, wider of SANS_400 / HELVETICA) - control: equals the layout's label_w
on 140 of 140 one-line own-row labels (0 differ). Hypothetical label beside the bar = bar end +/- 3.0 (+ check 2r+1.5) +/- width (+ tag).
COUNTS (reproduce the ADR's): Compare bars 6,736; three runs 6,074; fallback 662 = left 252 / right 263 / own rows 147 (142 CURRENT bar,
5 ghost-only); inside 0. Of the 142: 140 one line, 2 wrapped.
RESULT, by measure:
 (a) STRICT - no ink of the row at all on that side, from the bar's end to the label's far end, inside the chart: ONE - compare-058 left
     (own ghost diamond's ink starts 1.664 pt INSIDE the bar; only its reserve ends the row left of the bar).
 (b) LABEL BOX - the label (and its check) set 3 pt off the bar would itself touch no ink, although the row's own ghost reaches past
     the bar's end on that side: compare-024 R (ghost BAR 1.729 pt past the bar's end; text 7.39 pt clear, 6.51 with the 0.21-em halo),
     compare-095 R (ghost bar 0.744 past; text 8.82 / 7.85), compare-218 L (ghost DIAMOND's tip 0.616 past the bar's start; text 2.38 / 0.73),
     compare-058 L (4.66 / 1.72). compare-192 R: ghost diamond's tip is 3.000 past the bar's end = exactly where the label would start:
     0.00 clear (flush), -1.05 with the halo.
 => the auditor's five reproduce ONLY under "label box, zero clearance allowed, no halo"; with any clearance > 0 they are four (not 192);
    with "the side holds no ink" they are one (058) - which is the ADR's sentence as it stands.
 The auditor's figures 7.39 / 4.66 / 8.82 / 2.38 / 0.00 = my label-box gaps without halo (agree).

### F07 continued (03:15Z-03:19Z; logs/f07_five.log, f07_rest.log, f07_classify.log, f07_spy.log)
- Exact floats (f07_five): compare-192 right: label would start at 332.13983548766157 = the ghost diamond's ink end -> gap exactly 0.0.
  024: check 1.2715 pt past the ghost bar's end (ghost 1.7285 past the bar's end). 095: 2.2556 (ghost 0.7444 past). 218 left: 2.3839
  (ghost diamond's tip 0.6161 past the bar's start). 058 left: 4.6645, ghost ink 1.6645 INSIDE the bar.
- Switch OFF in memory: 024, 058, 095, 218 on OWN ROWS too; 192 at 4.6 pt with its label LEFT of the bar (lines=0, anchor=end).
  (218 is 7.864 pt on / 7.103 pt off - not "same label size"; the others the same size.)  => "four of the five ... (not compare-192)" HOLDS.
- The other ten own-row fallback labels (5 Timeline, 5 ghost-only REMOVED on Compare): neither side fits the chart, all ten (f07_rest).
- All 142 classified (f07_classify): 2 wrapped (wider than the chart); 7 no side fits the chart; 133 a side fits the chart, of which
  124 have ink where the label would stand, 4 more would stand under their own move's connector with the halo on it (138 x3, 174),
  1 flush (192), 4 gap > 0 with halo (024, 058, 095, 218).
- Spy on place_label's arguments (f07_spy): 058 row reaches 0.888 pt LEFT of the current shape (ghost diamond RESERVE half 7.884 >
  drawn half 5.332) -> ADR's "0.9 pt" holds; 024 / 095 / 192 row reaches 1.729 / 0.744 / 3.000 past on the RIGHT, 218 0.616 on the LEFT -
  each = the DRAWN ghost's own ink. In each of the five the side that fits the chart is not where the row ends with the current shape.
VERDICT F07: PARTIAL. Same five labels as the auditor, but "a side free of all ink" is true of 058 ONLY (strict: nothing drawn on that
side); in the four others the drawn ghost stands 0.6-3.0 pt past the bar's end on that side; 192 is a 0.00 tie. Fix text must say that.

### F01, F16, F03, F12, F14, F04 + CI reading (checks run 03:19Z-03:28Z; this block written 03:28:49Z)
- F01 CONFIRMED (L1). git log 2fe49955..HEAD = 5038c56d 22:41:02Z, a9ff8845 22:52:29Z, b09bcf17 23:55:12Z, 0e2dd346 00:59:13Z,
  2067c991 02:13:54Z. git diff --stat 0e2dd346 2067c991 = seven documents only (HANDOFF, LESSONS, NEXT-SESSION-PROMPT, SESSION-LOG,
  USER-GUIDE, ADR-0555, lodestar/README.md; 258 insertions, 48 deletions). No document contains "2067c991". git ls-remote 03:20:01Z:
  #744 head 2067c991, main 2fe49955.
- CI read by me at 03:20:33Z (gh api .../check-runs): 2067c991 - browser, cui-guard, floor, linux, windows, LODESTAR on Python 3.10
  ubuntu/macOS/windows = success; test (3.11), test (3.13) in progress (started 02:14:21Z). 0e2dd346 - browser, cui-guard, floor,
  linux, windows, LODESTAR 3.10 ubuntu + windows, test (3.13) = success; LODESTAR 3.10 macOS cancelled (01:30:12Z); test (3.11)
  cancelled 02:14:17Z; check cancelled 02:14:17Z.
- F16 CONFIRMED (L2). wt-738 HEAD 6b60a180, parent 4838ff34, committer 2026-12-04T02:16:32Z; diff --stat 4838ff34 6b60a180 = two
  hand-off files, one insertion each; NEXT-SESSION.md at 6b60a180 still says the close-out is not made and l.48 still prescribes the
  depth-1 fetch; git diff --name-only 3262dfc 6b60a180 = 24 files; rev-list --left-right --count origin/main...6b60a180 = 1 / 42.
- F03 CONFIRMED. git grep -F '4.34' (whole tree, text): as a contrast figure exactly two places - src/.../reports/pptx.py:193 and
  tests/reports/test_onepager_painters.py:1417 ("G9's two inks left the orange at 4.34"); the latter is one of the 37 files (added
  lines of this branch; not on main). My arithmetic: white on C55A11 = 4.3347 -> 4.33. The tree elsewhere says 4.33 / 4.335.
  The ADR's eleven = 2 notes + 2 docstrings + 6 comments (10 under src/) + 1 under tests/; with the twelfth: 12, two under tests/.
- F12 CONFIRMED. git grep in tests: test_onepager_window.py:121 ("cut at it" in n - Timeline note) and :552 ("run past the date
  window" in n - Compare note); no test matches the words the ADR quotes.
- F14 CONFIRMED. ls lodestar/ = LODESTAR.bat, LODESTAR.command, LODESTAR.pyz, README.md, lodestar.sh; def ensure at
  src/schedule_forensics/lodestar/shortcut.py:260; ADR cites the short path at l.340 and l.450.
- F04 CONFIRMED. main: .lss-label.is-in{fill:var(--accent-contrast)}, .op-label-in{fill:var(--panel)}; scripts/inks.py origin/main:
  2.2's inside ink is #FFFFFF in Bright, print, daylight and the view's own dark ink in the six dark views (#070B11, #000000,
  #02110F, #0E1522, #0C0F09, rgba(7,25,40,.80)); main's exports: ink = _WHITE if p.inside else _INK.

### F05, F11, F15 - inks (scripts/inks.py WORKTREE and origin/main; logs/inks_worktree.log, logs/inks_main.log; 03:23Z-03:28Z)
- My own parser + WCAG arithmetic, no product or test import. Nine views, 70 view-hue pairs.
- The dark candidate (darker of the label ink and the ink 2.2 set inside a bar) is the LABEL ink in 3 of 9 views (Bright, print,
  daylight) and 2.2's inside ink in the six dark ones (there the label ink gives 1.35 to 2.73:1).
- --ink-darkest: #000000 in the three light views; in each of the six dark views it resolves to the SAME value as that view's dark
  candidate (--text-inverse = --accent-contrast in LODESTAR Dark / Contrast / Console; --panel in console / apollo / jarvis): two
  distinct candidates there, three in the light views.
- The token the sheet sets = the best of the three candidates on 70 of 70 pairs (0 "NOT best of three").
- F15: on 42 of 70 pairs (LODESTAR Dark 6, Console 6, POLARIS console 10, apollo 10, jarvis 10) pure black would contrast more than
  the ink set, e.g. console lane 1 #5B9CF0: #0E1522 6.4911 against 7.4585 for #000000. "The ink that contrasts best" overstates.
- Exports (reports/pptx.py contrast_ink): white, _INK, _DARKEST "000000" - the same three on a light slide.
- main: no --ink-darkest and no per-hue ink token at all (lowest inside ratio Bright 2.76, daylight 3.25).
VERDICTS: F05 CONFIRMED, F11 CONFIRMED, F15 CONFIRMED.
