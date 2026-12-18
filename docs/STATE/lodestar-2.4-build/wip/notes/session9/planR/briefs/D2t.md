# Brief D2t — THE DONE TONES: one finished-part token per hue and view, LODESTAR and POLARIS², pinned by contrast (group G1)

Your id: `D2t`. Group G1 with D2a and P0 — no shared file; your start head is the one the lead names (HEAD, no predecessor).
Read `$B/planR/briefs/_COMMON-R.txt` WHOLE (part of this brief: checkout, import trap, notes, gate, return, the names it fixes).
Then `$B/planR/PLAN-R.md` section 1.1 (the finished part's look), L-14 and question 3 (section 4, 6; [RA-02]) and `$B/plan9/briefs/_COMMON-D2.txt` "THE TONE RULE" (restated
below; where they differ, THIS brief wins). CONTRACT: rulings 22-28 verbatim, "### D6" (its "35 % toward the theme's ink" is
REPLACED by the rule below — the reason is item 2's comment), `docs/DESIGN-SYSTEM.md`'s token rule (colour only from tokens).
Ruling 22 (the operator): the finished part is "a lighter shade of the bar's colour plus a thin line where done ends". You build the
SHADE only, as tokens; the line (the done MARK) is painted by D2b/D2c/D2p with the bar's existing inside-ink token — you only pin
that it is seen (test 5). NUMBERS — the lead's model checks every value you write (stage E).

## You OWN
`src/schedule_forensics/web/static/lodestar_tokens.css`, `src/schedule_forensics/web/static/sf-themes.css`,
`tests/web/test_onepager_bar_ink.py`. Nothing else (no painter, no `reports/pptx.py` `LANE_TONE` — that is D2c's, built FROM your
tokens; no oracle).

## THE RULE (NUMBERS — the lead's model checks this)
For each hue of each view: `hue` = the view's resolved hue token (`--viz-N` in LODESTAR, `--lane-K` in POLARIS²), `ink` = its
resolved inside-ink token (`--viz-N-contrast`, `--lane-K-ink`), as `PROGRAMS` names them. `pole` = white `#FFFFFF` when the ink AS
SEEN ON THE BAR is darker than the hue (`_luminance(_over(ink, hue)) < _luminance(hue)`), else black `#000000`. Per channel, in
integers, half-up: `tone_c = (13 * hue_c + 7 * pole_c + 10) // 20` (35 % toward the pole). Python `round` differs on exactly four
`.5` ties — the half-up values are `lodestar:dark` hue 1 blue 223, `lodestar:bright` and `lodestar:print` hue 3 blue 249,
`polaris:apollo` hue 7 green 171 (round gives 222 / 248 / 248 / 170). The token is a LITERAL `#RRGGBB` (uppercase hex; no
`color-mix`, no `var()` — `lodestar_tokens.css` and `sf-themes.css` carry no `color-mix` on HEAD: keep it so).

## IN (anchors BY NAME, re-found on HEAD 1425f526 by the planner — find them again in your worktree)
- `tests/web/test_onepager_bar_ink.py`: `STATIC`, `AA`, `GROUND`, `_decls`, `_rules` (print blocks come back as `print|<selector>`),
  `_value`, `_colour`, `lodestar_views` (five views: `lodestar:dark` = `:root`, `bright`, `contrast`, `console`, `print` = the
  `@media print` block that carries `--viz-1`), `polaris_views` (`html[data-theme=console|daylight|apollo|jarvis]`), `_luminance`,
  `_over`, `ratio`, `PROGRAMS`, `DARKEST`, `is_light`, `candidates`, `verdicts`, `_all_views`; its six tests (`test_the_sheets_carry_
  an_ink_for_every_hue_of_every_view`, `test_every_text_inside_a_bar_takes_the_highest_contrast_ink`, `test_the_inks_are_what_this_
  module_says_they_are`, three `test_mutation_*`) — "12 passed" at HEAD (planner, `-q -p no:cacheprovider`).
- `lodestar_tokens.css`: the blocks `:root`, `[data-theme="bright"]`, `[data-theme="contrast"]`, `[data-theme="console"]`, and
  `@media print { … }` (the one with `--viz-1`). `sf-themes.css`: `html[data-theme=console]`, `…daylight]`, `…apollo]`, `…jarvis]`.

## QC-3 FIRST (before any edit; record each in `$B/notes/D2t.md` as held / fell)
1. Every anchor above exists by name; `test_onepager_bar_ink.py` is 12 passed on your unchanged worktree.
2. Every hue and ink of the 9 views resolves to an opaque `#RRGGBB` or `rgb()` through `_value`/`_colour` (a translucent hue would
   make "a literal tone" meaningless — STOP if one is).
3. The planner's measurements (testimony: `$B/scratch/R-merge/probes/tone.py`, run as `cd $T && PYTHONPATH=$PWD/src:$PWD/tests
   python -u <probe> $T/tests/web` on HEAD — re-run it on YOUR worktree, it reads only the sheets): ties = exactly the four channels
   above; min inside-ink:tone per view ≥ 4.5 (planner: lowest 6.57, `polaris:jarvis`); min separation hue:tone (planner: 1.067,
   `lodestar:contrast`); min mark contrast = min(ink:hue, ink:tone) (planner: 4.78, `polaris:daylight`). A number that differs:
   say so, use YOURS, and tell the lead.
4. Only these two sheets define `--viz-N`/`--lane-K` (`grep -rn -- "--viz-1\b\|--lane-1\b" src/schedule_forensics/web/static`). A
   third definer: STOP and say so.
5. `tests/web/test_target_and_theme.py`'s "complete token set for every view" test: read it; adding the ten `--lane-K-done` to ALL
   FOUR themes must keep it green (if it demands a fixed list, STOP — that pin is not yours).

## BUILD
1. LODESTAR: `--viz-N-done` for N 1..6 in EACH of the five blocks, beside that block's `--viz-N-contrast`, each = THE RULE over that
   block's resolved `--viz-N` and `--viz-N-contrast`. A block that inherits a hue from `:root` (resolve through the chain, as
   `lodestar_views` does) still gets its own literal tone only if it overrides the hue or the ink; otherwise the `:root` token serves
   it — the test (item 2 below) decides by the resolved chain, so either placement passes iff the VALUE is right. One comment above
   the `:root` group: the rule in one line, and "D6's 35 % toward the theme's ink was replaced: it left the inside ink under 4.5:1
   (2.83:1 in Bright)".
2. POLARIS²: `--lane-K-done` for K 1..10 in each of the four `html[data-theme=…]` blocks, the same rule over `--lane-K`,
   `--lane-K-ink`; the same one-line comment once.
3. NO other token changes (diff the two sheets: only added lines). Planner's expected values (testimony — your test computes them;
   a mismatch is a finding, not an edit to force): LODESTAR dark `#7AEADF #FFDD95 #9FC2FF #C7B4FF #85E4B0 #FF9F9F`; bright = print
   `#62C0B9 #E1B66D #87AFF9 #B39CF5 #6BB48D #F48585`; contrast `#8DF3EB #FFE28B #B0D2FF #DCD0FF #94FFC0 #FFA9A9`; console `#82F0E4
   #FFDD95 #A1CCFF #DCD0FF #8BF0BD #FFA1A1`. POLARIS² console `#94BFF5 #F5B789 #97D7A9 #CEB1F0 #EFD889 #88D9D9 #EC9DB3 #BFD194 #ACC5EB
   #DCC1A2`; daylight `#1E3C64 #D99464 #26512C #502967 #D1B060 #6DB3B3 #682133 #37461F #30486B #5B472E`; apollo `#9EC6FF #FFC194
   #A1E0B3 #D8BFFF #FFE295 #94E3E3 #FFABBF #CCDE9E #B9D0F5 #E6CCAF`; jarvis `#8DE1FF #FFCE94 #97EDC2 #DBB4FF #FFEB9C #94EDED #FFB6CC
   #D1EB9E #B4DBFF #EBD6B6`. [RA-02] POLARIS² DAYLIGHT: on 7 of its 10 hues (1, 3, 4, 7, 8, 9, 10 — the hues whose inside ink is
   white) the rule's tone is DARKER than the bar, against ruling 22's "a lighter shade"; the other 3 and every LODESTAR view come
   out lighter (R-attack `lighter.py`, re-run by R-fold: `polaris:daylight darker tone on hues [1, 3, 4, 7, 8, 9, 10] | if forced
   LIGHTER: min inside-ink ratio 2.52`; every other view `[]`). This is PLAN-R's L-14 and operator question 3: BUILD THE RULE AS
   WRITTEN (the default — the inside ink keeps 4.5:1 everywhere) and pin the census (test 6) so a later decision moves ONE named
   pin. The alternatives (R-fold `probes/ra02.py`): (b) 35 % toward white with BLACK ink over the done part (6.44..8.32:1; the
   painters would split a label's ink at the done point — D2b/D2c/D2p, not yours); (c) per hue the largest whitening that keeps the
   white ink at 4.5:1 (hue 1 17 %, 3 5 %, 4 18 %, 7 19 %, 8 12 %, 9 6 %, 10 3 % — separation as low as 1.055). Do NOT build either.

## RED FIRST (in `tests/web/test_onepager_bar_ink.py`; each observed RED on the unchanged sheets, then green; command + summary line
## in notes). Add a typed helper `done_tone(hue, ink) -> Colour` (THE RULE; the pole by `_luminance(_over(ink, hue))`) and
## `PROGRAMS`' done-token name per program (`"--viz-{n}-done"`, `"--lane-{n}-done"`) in a NEW mapping — do not change `PROGRAMS`'
## tuple shape (the existing tests unpack it).
1. `test_the_sheets_carry_a_done_tone_for_every_hue_of_every_view` — RED on HEAD (no token): every view × hue resolves its done
   token to a colour.
2. `test_each_done_tone_is_the_rule_applied_to_its_hue_and_ink` — expected value COMPUTED in the test from the resolved hue and ink;
   parametrised by `view:hue` ids. A comment names the four tie channels, so a `round`-built sheet is red BY NAME on
   `lodestar:dark-1`, `lodestar:bright-3`, `lodestar:print-3`, `polaris:apollo-7`. Red twin (in-memory: the sheet text with one token
   replaced, fed through `lodestar_views`): D6's mix (35 % toward `--text-primary`) for one hue → red on that id.
3. `test_every_text_inside_a_bar_reaches_4_5_to_1_on_its_done_tone_too` — `ratio(ink, tone) >= AA` for every view × hue; prints the
   min per view.
4. `test_the_done_tone_is_told_apart_from_its_bar` — `ratio(hue, tone) >= 1.05` for every view × hue; prints the min (planner 1.067).
   A 3:1 floor is NOT reachable with the inside ink kept at 4.5:1 (plan9 [D2T-02]: 35 of 80 rows could do both) — which is why the
   operator's thin line exists; say so in the docstring.
5. `test_the_done_mark_is_seen_against_its_bar_and_its_tone` — the mark is drawn in the hue's inside-ink token:
   `min(ratio(ink, hue), ratio(ink, tone)) >= 3.0` (WCAG 1.4.11, a graphic) for every view × hue; prints the min per view (planner
   4.78, `polaris:daylight`). Red twin (in-memory): one `--viz-N-done` set equal to `--viz-N-contrast` → red on that id.
6. `test_which_done_tones_are_lighter_than_their_bar` [RA-02] — a PIN of L-14's default: for every view × hue, `lighter =
   _luminance(tone) > _luminance(hue)`; assert the set of DARKER ids is exactly `{polaris:daylight-1, -3, -4, -7, -8, -9, -10}`
   (every LODESTAR view: none); prints the census per view; the docstring names ruling 22, L-14 and operator question 3, and
   says the pin moves BY NAME if the lead or the operator chooses (b) or (c). RED on HEAD (no token); red twin (in-memory):
   `polaris:daylight` hue 1's tone recomputed with pole white → red on that id.
Each new test reads `_all_views()` (the real sheets) and, for its twin, a string-replaced copy — never a mutant file on disk.

## MUTANTS (at most 3; on a `cp -r` of your worktree under `$B/scratch/D2t/`, never in the worktree; each red BY NAME, then dropped)
- M1 one tone equal to its hue → test 4 red on that id.
- M2 one tone mixed TOWARD its inside ink (pole = the ink's side) → test 3 red on that id (or test 2 — say which went red first).
- M3 `lodestar:dark` hue 1's tone at Python `round`'s blue 222 (`#7AEADE`) → test 2 red on `lodestar:dark-1` only.

## MUST HOLD (one pytest at a time)
`tests/web/test_onepager_bar_ink.py` (the 12 old + yours; G19 `verdicts` still `[]`); `tests/web/test_target_and_theme.py`;
`tests/web/test_static_cache.py`; `tests/web/test_home_shell.py`; `tests/web/test_hud_layer.py`; `tests/lodestar/test_lodestar_server.py`;
`tests/lodestar/test_lodestar_launch.py`; `tests/guards/test_intake_manifest.py`. `tests/lodestar/test_lodestar_pyz.py` WILL be red
(the archive carries `lodestar_tokens.css`): that is "REBUILD NEEDED", not yours to fix — the lead rebuilds at the carry-in.
The browser readers of these sheets (`tests/web/test_axis_titles_visual.py`, `tests/lodestar/test_lodestar_frame_browser.py`) are
D2p's to run in G3: list them in your return, do not run them.

## GATE
`_COMMON-R.txt` "THE GATE" with your three files (`ruff check .` and `ruff format --check` on the test file; mypy/bandit unchanged —
no `src/` Python). Return as `_COMMON-R.txt` says, plus: the six LODESTAR tones per view and the ten POLARIS² tones per theme as a
table (YOURS, from the sheet), per view the min inside-ink:tone, min separation, min mark contrast; the four tie channels as built;
"REBUILD NEEDED" (yes: `lodestar_tokens.css`); NUMBERS lines: every tone, the 1.05 and 3.0 floors; the lighter/darker census
line per view (test 6) [RA-02].
