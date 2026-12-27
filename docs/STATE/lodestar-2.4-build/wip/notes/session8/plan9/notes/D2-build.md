# D2-build notes (lens build)

started 12:35Z

## done

## in progress
- reading plan
- scratch copy: $S/t = git archive 254ea1f9 (src tests tools pyproject.toml lodestar docs/STATE/lodestar-2.4-build); import proven -> .../scratch/D2-build/t/src/schedule_forensics/__init__.py
## done
- HELD: F's current onepager.py (wt/F, sha256 d3b05b28…, 12:36Z) does not move Z1/Z2/Z3: sched_same.py in $S/t and $S/tF both print
  `Z1 timeline zero% layout 90be6245e62167d5 pptx 185b2e2232e2821a pdf 8a78a73886e1fe42` (Z2/Z3 4ad91f24…/3f23b7ec…/e03a2c4b…)
- D2B-span-bbox: Chromium ignores clip-path in getBBox AND getBoundingClientRect: `cd $S/t && python -u $S/probes/clipbox.py $S/t` →
  `bar getBBox [10, 100] gBCR [18, 100]` / `span getBBox [10, 100] gBCR [18, 100]` (span clipped to width 40) / `unclipped … [18, 100]`.
  => D2p's "box inside its bar" test + its "span not clipped" mutant cannot go red; D2b's dom_scene glyph box = whole bar.
- tone.py re-run in $S/t reproduces the planner's table (C: bright 8.50, print 8.50, polaris:jarvis 6.56; sep lodestar:contrast 1.07..1.38).
- D2B-round: `cd $S/t && PYTHONPATH=$PWD/src python -u $S/probes/tone_round.py` → 4 channels where python round (the probe's hx) != half-up:
  lodestar:dark hue1 ch2 205→222 vs 223; lodestar:bright & print hue3 ch2 245→248 vs 249; polaris:apollo hue7 ch1 125→170 vs 171.
  `channels 240, disagreements 4`. export:print: none (LANE_TONE values unaffected).
- D2B-unplaced: `cd $S/t && PYTHONPATH=$PWD/src python -u $S/probes/unplaced.py` → `unplaced on a painter that drew nothing: []`;
  `dom_scene problems: 24 ["in the model, never painted: ('caption', 0) …"]` — plan (d) "unplaced already reports a model text no painter drew" is FALSE; dom_scene.problems does.
- READ page_space_painters.py::SVG_TEXTS: enumerates `svg.querySelectorAll('text')`, cls = the <text>'s class; a tspan's class (lss-delta today) is never a role; label box text = text + " " + extra (oracle `_Builder.text`). => a `lss-slack`→`slack` role is inert; the run is judged inside the label text.
- archive static allowlist (build_lodestar.static_assets()): lodestar_slide.js, lodestar_studio.css, lodestar_tokens.css yes; onepager.js, onepager_compare.js, sf-themes.css, app.css NOT members.
- long target name (proto, `cd $B/scratch/D2-plan/proto && PYTHONPATH=$PWD/src python -u $S/probes/longname.py`):
  `name 200: … legend_pt 5.75 … faults []`; `name 255: … legend_pt 5.0 … faults []`; `name 400: … legend_pt 3.94 … legend_y0 498.83 … faults []`;
  `name 600: … legend_pt 2.69…`; baseline `name 0: … legend_pt 6.5`. The whole legend shrinks with the target's name; oracle silent.
- proto slack_legend has a bare `assert` in src (bandit B101) — builder copying it trips bandit.
- D2B-slack-alone: `cd $S/t && PYTHONPATH=$PWD/src python -u $S/probes/slack_alone.py` (pair _chain(3) vs _chain(3, target_day=9), target 4) →
  `row 1 unchanged … slack 1.00 -> 2.00` … `row 4 slipped finish 2026-03-06 -> 2026-03-09 slack 0.00 -> 0.00`. D2a's test "equal but for the
  target's day: every row unchanged" is false for the target row; and it passes on pristine (no new name) → needs a mutant.
- exports embed no layout/CompareRow JSON (grep session_payload/pptx/pdf: none); pptx_read ignores shapes without ITEM/SETTINGS descr (READ pptx_read.py loop).
- HELD: build_layout callers = web/onepager.py:247, :256 only; CSP style-src 'self' 'unsafe-inline' (security.py), fill="var(--viz-N)" attribute precedent in lodestar_slide.js;
  D2a/D2c anchors all found by name (grep loops); no other test pins layout item keys (grep start_w/finish_w/len(items[0])); Excel OnePagerItem.percent default None.
- NOTE: `.lss.is-reveal .lss-glyph{animation:ls-grow …}` (lodestar_studio.css) + bar's `style: origin` (lodestar_slide.js) — span must share class+origin or skip the reveal.
- NOTE: pdf.py::_Page._mark writes `% <shape name>` before each shape → PDF done spans countable by `% Done:`; `_Page.shape` has no clip: D2c adds one (or reuses freeform + done_span_points).
## status: DONE 12:44Z — findings returned (D2B-01..08). Not reached: _sweep background, renders, released archives, whole regression.
