# D2t builder notes (A176 G1) — running
Tree: $B/wt/D2t detached at cc165f5 (checked). Import proof: `import schedule_forensics` -> $B/wt/D2t/src/schedule_forensics/__init__.py
Read: LEAD-RULINGS-A176 (L-14 settled: operator chose "Darker shade" = rule as written), _COMMON-R, D2t.md, PLAN-R 1.1/L-14/Q3, _COMMON-D2 TONE RULE, CONTRACT 22-28 + D6.
## QC-3 (in progress)
1. HELD: every anchor found by name (STATIC, AA, GROUND, _decls, _rules, _value, _colour, lodestar_views, polaris_views, _luminance,
   _over, ratio, PROGRAMS, DARKEST, is_light, candidates, verdicts, _all_views, 6 tests); `pytest tests/web/test_onepager_bar_ink.py -q -p no:cacheprovider` → "12 passed in 0.15s".
   Blocks: lodestar_tokens.css `:root` (several :root blocks merged by lodestar_views), `[data-theme="bright"]`, `"contrast"`, `"console"`,
   `@media print { :root, :root[data-theme] {…} }`; contrast/console override hues but inherit --viz-N-contrast from :root (var(--accent-contrast)).
2. HELD for HUES (all 70 opaque #hex, integer channels); PARTLY FELL for INKS: polaris:jarvis's 10 inks are rgba(7,25,40,.80) (translucent)
   — the rule's pole uses `_luminance(_over(ink, hue))`, so translucency is handled; the brief's STOP is only for a translucent HUE → no STOP.
3. HELD (probe $B/scratch/D2t/tone.py on the unchanged worktree): tones = planner's lists exactly (all 9 views); min ink:tone 6.57 polaris:jarvis;
   min sep 1.067 lodestar:contrast; min mark 4.78 polaris:daylight; darker = polaris:daylight [1,3,4,7,8,9,10], all others [].
   Ties: SIX exact .5 cases exist; Python round differs on exactly FOUR (dark-1 B 223/222, bright-3 B 249/248, print-3 B 249/248,
   apollo-7 G 171/170); the other two (contrast-3 G 210, daylight-10 B 46) round-half-even agrees with half-up.
4. HELD: only lodestar_tokens.css and sf-themes.css define --viz-1 / --lane-1 (grep over src + lodestar). No color-mix in either (0/0).
5. HELD: test_sf_themes_css_defines_all_four_views only checks block presence and counts >= 4 of header/grid tokens; adding lines keeps it.
Extra: D6 claim "2.83:1 in Bright" re-measured: float 35 % mix toward --text-primary → bright hue 5 (green) 2.827 (integer half-up 2.82).
   3:1 separation + 4.5 ink: probe $B/scratch/D2t/claims.py → only 24 of 70 pairs could hold both (1 % steps toward white/black) — plan9's
   "35 of 80" is a different population (testimony, not reused).
Tests reading the sheets: test_intake_manifest, test_lodestar_launch, test_lodestar_pyz, test_lodestar_server, test_axis_titles_visual (D2p's, browser),
   test_home_shell, test_hud_layer, test_onepager_bar_ink, test_static_cache, test_target_and_theme.
## BUILT (edits in the worktree only)
- tests/web/test_onepager_bar_ink.py: +DONE, SEPARATION, MARK, done_tone, done_rows, not_the_rule, short_inks, unseen_marks, darker_tones,
  _per_view, _replaced, _hex, PAIRS, DARKER_IN_DAYLIGHT; tests 1-6 + 4 in-memory twins (d6 mix → bright-5; tone==hue → polaris:console-4;
  tone==ink → lodestar:dark-2; daylight lane 1 toward white). PROGRAMS unchanged.
- lodestar_tokens.css: --viz-N-done literal in :root (+comment), bright, contrast, console, print (37 added lines, 0 removed).
- sf-themes.css: --lane-N-done literal in the 4 themes (+ header comment) (12 added lines, 0 removed).
## RED / GREEN
- RED (new tests, HEAD sheets, copy $B/scratch/D2t/head): `python -u -m pytest tests/web/test_onepager_bar_ink.py -q -p no:cacheprovider` → "79 failed, 12 passed in 1.32s" ($B/scratch/D2t/red-final-head.txt)
- GREEN (worktree): same command with PYTHONPATH → "91 passed in 0.50s"; ruff check + format --check on the test file clean.
- One fix on the way: D6 twin's ratio is 2.82 written as a literal (2.827 unrounded → the "2.83" of the comment); pin set to 2.82.
## MUTANTS ($B/scratch/D2t/m1..m3, copies of the three files; one line each)
- M1 contrast-3 tone = hue #86B9FF → "4 failed, 87 passed": test 4 {'lodestar:contrast-3': 1.0}; test 2 [lodestar:contrast-3]; d6 twin + test 6 (set equality picks it up).
- M2 bright-5 toward the ink (black) #125A33 → "5 failed, 86 passed": test 2 [lodestar:bright-5] first (collection order), test 3, test 5, ink twin, test 6.
- M3 dark-1 #7AEADE (round's blue 222) → "2 failed, 89 passed": test 2 only [lodestar:dark-1] among 70 params; + d6 twin (set equality).
## NEXT: must-hold files one at a time, then pyz (expect red → rebuild in tree → green → restore pyz from HEAD via git show), mypy, bandit, RETURN.
## MUST HOLD (worktree, one at a time) — all green
test_onepager_bar_ink 91 passed; test_target_and_theme 22 passed; test_static_cache 4; test_home_shell 10; test_hud_layer 16;
test_lodestar_launch 5; test_intake_manifest 12; test_lodestar_server 197 passed (34.9 s); extra: test_lodestar_page_hygiene 13, test_accessibility 12.
test_lodestar_pyz: before rebuild "2 failed, 34 passed" (test_committed_pyz_is_byte_identical_to_a_fresh_build,
test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim) → build_lodestar.py in tree (59 members, c52074dd…) → "36 passed" →
pyz RESTORED from HEAD via `git show HEAD:lodestar/LODESTAR.pyz >` (22e13190…, = HEAD). REBUILD NEEDED.
GATE: ruff check . "All checks passed!"; ruff format --check . "1814 files already formatted"; mypy src/ "Success: no issues found in 195 source files"; bandit exit 0.
Diff saved: $B/scratch/D2t/D2t.diff. DONE — RETURN written.
