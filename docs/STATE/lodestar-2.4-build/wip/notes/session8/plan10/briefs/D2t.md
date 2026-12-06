# Brief D2t — the tones (PLAN 10: plan9's D2t KEPT)

Your id: `D2t`. Group G1 with P1a and W (no shared file; REVISED by P10-revise: P1 is split); first group — it never needed D2a (its tests read the CSS tokens and compute
the tones; READ plan9's brief: nothing in it reads the layout). Read `$B/plan10/briefs/_COMMON-10.txt` WHOLE first, then plan9's
`_COMMON-D2.txt` and plan9's brief BELOW, which stands WHOLE: ruling 22 ("A") is plan9's O1-A — the lighter/darker shade AND the done
mark. Every tone value: NUMBERS — the lead's model checks this. Never end your turn on a run.

────────────────────────── plan9's brief D2t, as attacked and revised (TESTIMONY under the header above) ──────────────────────────
# Brief D2t — THE TONES: one completed-span token per hue and view, LODESTAR and Polaris², pinned by contrast (group G2)

Your id: `D2t`. Group G2 with D2b and D2c (no shared file); after D2a is carried in. Read `$B/plan9/briefs/_COMMON-D2.txt` (part of
this brief) — its "THE TONE RULE" is your specification. CONTRACT parts: D6 (progress), G9, G19 (grep it), DESIGN-SYSTEM's token rule.
Plan sections (b.7), (e) row 6, (d) CONTRAST. NUMBERS — the lead's model checks every value you write.

## You OWN
`src/schedule_forensics/web/static/lodestar_tokens.css`, `src/schedule_forensics/web/static/sf-themes.css`,
`tests/web/test_onepager_bar_ink.py`.

## IN (anchors by name: `PROGRAMS`, `_all_views`, `lodestar_views`, `polaris_views`, `_value`, `_colour`, `_luminance`, `ratio`,
## `candidates`, `verdicts`; the token blocks `:root`, `[data-theme="bright"|"contrast"|"console"]`, `@media print`,
## `html[data-theme=console|daylight|apollo|jarvis]`)
1. FIRST (QC-3) re-run the planner's probe on your worktree: `cd $B/wt/D2t && PYTHONPATH=$PWD/src python -u $B/scratch/D2-plan/probes/
   tone.py` — its summary rows for option C must read min inside-ink:tone ≥ 4.5 in every view (planner: min `6.56`, polaris:jarvis).
   Then `$B/scratch/D2-revise/probes/tone_round.py` (REVISED [D2B-04]) — `channels 240, disagreements 4`: the planner's probe used
   Python `round`; YOUR values are the INTEGER half-up of the common block, which gives `lodestar:dark` hue 1 blue 223,
   `lodestar:bright` and `lodestar:print` hue 3 blue 249, `polaris:apollo` hue 7 green 171 (the probe's table has 222 / 248 / 170).
2. LODESTAR: `--viz-N-done` for N 1..6 in EACH of the five blocks (dark `:root`, bright, contrast, console, print), LITERAL `#RRGGBB`,
   each equal to the rule applied to that block's resolved `--viz-N` and `--viz-N-contrast`. Beside them one comment that states the
   rule (and that D6's "toward the theme's ink" was replaced, with the reason: AA of the inside ink, 2.83:1 in Bright).
3. Polaris²: `--lane-K-done` for K 1..10 in each of its four themes, the same rule over `--lane-K` and `--lane-K-ink`.
4. NO other token moves; no `color-mix` (the sheets have none in LODESTAR's — keep it so).

## OUT
Every painter, `reports/pptx.py`'s print table (D2c), the oracle.

## Red first (`tests/web/test_onepager_bar_ink.py`)
- `test_the_sheets_carry_a_done_tone_for_every_hue_of_every_view` — RED before item 2/3 (no token).
- `test_each_done_tone_is_the_rule_applied_to_its_hue_and_ink` — the expected value COMPUTED IN THE TEST from the resolved hue and ink
  (typed rule: half-up rounding; the pole by `_luminance`). Red twin: one token set to D6's literal mix (toward `--text-primary`).
- `test_every_text_inside_a_bar_reaches_4_5_to_1_on_its_done_tone_too` — the hue's ink token on the tone, every hue × view.
- `test_the_done_tone_is_told_apart_from_its_bar` — separation hue:tone ≥ the minimum you MEASURE (report it; measured 1.07 in High
  contrast): pin `>= 1.05` and print the min. A 3:1 floor is NOT achievable with the inside ink kept at 4.5:1 (REVISED [D2T-02]:
  `$B/scratch/D2-revise/probes/r_feasible.py` → `rows 80 with a tone at sep>=3 AND inside ink>=4.5: 35`) — which is why the plan adds
  the done MARK (plan b.3).
- NEW (REVISED [D2T-02]) `test_the_done_mark_is_seen_against_its_bar_and_its_tone` — for every hue × view: the hue's inside-ink token
  against the hue AND against its done tone ≥ 3:1 (WCAG 1.4.11, a graphic); print the min per view (measured `4.78`: `r_feasible.py`
  → `MARK polaris:daylight … 4.78`). RED twin: a scratch rule setting one `--viz-N-done` equal to `--viz-N-contrast`.
- `test_each_done_tone_is_the_rule_applied_to_its_hue_and_ink` names, in its ids or a comment, the four tie channels above, so a
  `round()`-built token is red BY NAME on them (mutant: one of the four at the `round` value).
- Mutants (at most 3): a tone equal to its hue (separation red); a tone mixed TOWARD its inside ink (the 4.5 test red by name);
  `lodestar:dark` hue 1's tone at Python `round`'s blue 222 (the rule test red on that id) [D2B-04].
MUST HOLD: `tests/web/test_onepager_bar_ink.py`'s existing tests (G19 verdicts `[]`); `tests/lodestar/test_lodestar_studio_api.py`;
every test that reads `lodestar_tokens.css` or `sf-themes.css` (`grep -rln "lodestar_tokens\|sf-themes" tests` — the browser ones
are D2p's to run; list them).

## Gate
Common gate (no Python `src/` change: mypy/bandit for form); your file. `lodestar_tokens.css` is an archive member: "REBUILD NEEDED".
Return as the common block says, plus: the six LODESTAR tones per view and the ten Polaris² tones per theme as a table, the min
inside-ink:tone, the min separation and the min mark contrast per view.
