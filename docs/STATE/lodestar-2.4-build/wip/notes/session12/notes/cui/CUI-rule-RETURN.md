# CUI-rule RETURN — FIXED (lead ruling 1: jarvis's scanline kept off the paper)
W = /tmp/claude-0/s/140378229121/scratchpad/build/wt/cui (a31525e3 + uncommitted). Notes: .../notes/CUI-rule.md.
## Changed
- src/schedule_forensics/web/static/base.css: inside the R-56 @media print block, + comment +
  `html[data-theme=jarvis] body::after{display:none}`.
- tests/web/test_cui_marking_every_sheet_browser.py (21 -> 25 tests): the _Paper reader keeps paint order, fill
  solidity (rg/g vs Pattern) and opacity (gs /ca), state inherited into forms; _shown(); _blank_faults();
  NEW test_a_jarvis_print_shows_its_content_on_every_sheet[/help, no-slide /onepager] (Letter, backgrounds off+on);
  twins test_mutation_the_scanline_blanks_every_jarvis_sheet_by_name, test_mutation_the_scanline_rule_on_screen_changes_the_screen;
  _SNAPSHOT now also hashes html/body ::before/::after; _TOGGLE/_screen_unchanged take an anchor.
- ADR-0565, HANDOFF STATUS, SESSION-LOG: one sentence each (the stale "not done" jarvis bullet replaced in ADR+HANDOFF;
  a bullet appended to the log). Wheel 1.0.317 (2,185,081 B) + nine installers (SF_MPXJ_REF=163d1942...).
## QC-3: the ruling's witness FELL
"Text present per sheet" cannot go red: on W the jarvis PDF holds the SAME text per sheet as with the rule. The overlay
prints (backgrounds off) as one opaque WHITE rect (`1 1 1 rg`, /BM /Screen) painted AFTER the content over the whole
content area; backgrounds on, it is a /Pattern gradient and the sheet shows. Witness used: per sheet, the content-area
glyph runs not covered by a LATER opaque solid fill; >= 50% must show. Measured: every theme/sheet >= 64.4% (/help),
>= 93.9% (/onepager); W jarvis bg-off <= 1.1% on every sheet; W jarvis bg-on 69% (agrees with pdftoppm raster).
## Verified
- RED on W without the rule: the new test FAILED for both pages, every sheet named ("sheet 3 of 21: shows 25 of 1838").
- GREEN with it: whole module 25 passed. Twins red by name in-suite: rule removed -> sheets 1..21 of 21 exactly (and
  none with backgrounds on); rule served outside print -> "the screen changes" (pseudo-element snapshot has teeth).
- Screen unchanged in all four themes (test_the_screen_is_untouched: R-56 block incl. the rule toggled in one page,
  every element + root/body pseudo-element computed style); jarvis body::after display stays `block` on screen.
- Independent raster (pdftoppm ink share): W jarvis sheets 2-20 0.004 (blank) -> 0.038-0.075 with the rule.
- ruff check . 0 · ruff format --check . 0 (1483) · state_docs+standing_rules+doc audit 13 passed 16 xfailed ·
  11 CSS-reading modules 109 passed 9 xfailed · tests/installer/test_installers.py 75 passed · LODESTAR --check current.
  mypy/bandit/node: no .py/.js under src changed. Full suite: NOT run.
## For the lead
- docs/STATE/NEXT-SESSION-PROMPT.md:45 still lists "jarvis prints near-blank pages" under Next (lead rulings) — stale,
  not edited (outside the three docs named). Earlier lines of ADR/HANDOFF/SESSION-LOG say "21 tests" (now 25).
- UNVERIFIED: the witness models opaque solid fills only — a future Chromium that rasterises the overlay into an IMAGE
  would not be seen by it (the raster check would).
