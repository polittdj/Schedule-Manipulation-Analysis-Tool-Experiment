# LEAD RULINGS — session A179 (lead on Opus 5.5), 2026-12-08 from 20:20Z. WIN over the briefs; R-27 … R-60 (A178) stand except
# where this says otherwise.

## R-61 (20:55Z) — R-60 LANDED AS BUILT (test only). PjCI-r60 (Sonnet) FIXED → PjCI-r60-v (Sonnet, independent) PASS, 0 defects.
The rule: `_covered(content)` — no code point in `_UNCOVERED` = U+2E80–9FFF, U+F900–FAFF, U+FF00–FFEF; `_FIT_JS` returns the text's
content; `_held_to_its_cell` skips ONLY the two held sub-checks for an uncovered text; "length > 0", the count and "held to two cells"
stay for EVERY text. Evidence re-run by the lead: the verifier's `synth.py` — CI's own list RED on 33deb580's check ("held inside its
cell", 879.3155517578125 vs 930), GREEN on the new; eight controls RED by name. Agents' runs (both font sets): the latin and print ids
exempt nothing (6,842 rows); the full-width ids exempt exactly texts 0-3 (the name texts); M1 red 10/10 by name at both call sites;
M4 (held past 0.9 of a cell) red 10/10. RECORDS: (1) Hangul (U+AC00–D7AF) is outside the ranges — no test text uses it; widen
`_UNCOVERED` if a Korean name case is ever added. (2) R-60 (2)'s cosmetic stretch stays for stage F (UNVERIFIED on Edge / Windows).
(3) UNVERIFIED until CI runs: Chrome 159 itself (Chromium 158 here).

## R-62 (20:40Z) — THE OPERATOR'S YES ON #756 (typed "Yes" to: "Should I merge #756 once its CI checks are green and its second CUI
check passes?"). The lead squash-merges #756 when CI is green on its FINAL head (up to date with main), CUI-v2b's chain ends PASS
(any fix re-verified), its documents are true. Then #738 merges main and rebuilds its wheel + nine installers. The merge-ahead probe
(wt/m756: #738's tree + #756's base.css + its module) found no clash: the deck browser file "58 passed", #756's module "25 passed".

## R-63 (G6 / Pe launch, decided before the build) — Pe runs on H6 = the R-60 commit once #738's CI is green on it. Models per
ADR-0564 (builder Opus high; first verifier Opus — the strongest available until Fable resets 2026-12-10 05:00Z; second verifier
Opus in Fable's place; fixes Sonnet, tests only, anti-weakening; re-verifies Opus — Pe's tests are LAW 1 guards). ONE loop per
verifier. R-58 stands whole (option B for R-56; the studio's blank sheet "no data word" only; the lead runs the whole suite at the
join). #756 (ADR-0565) is named as the fix in flight; nothing in Pe may depend on it or turn red when it merges.

## R-64 (22:05Z) — #756: CUI-v2b-r1 FIX-NEEDED after the one loop (PRODUCT passes again: 43-page sweep + 40 prints / 433 sheets,
0 faults; screen 12 runs 0 diffs; module 27 passed both font sets, 27 failed + 1 error on 231cc3bf's css). It names a LAW 1 GUARD
SURVIVOR — the reader ignores the text's ALPHA: both margin boxes at `color:rgba(0,0,0,.06)` print an invisible marking (raster: 0
dark px) and the module passes 27/27 (the PDF sets `/ca .0588` by `gs`; `_faults` reads the ink as opaque black, 21:1) — and stale
counts (ADR-0565, HANDOFF, the module docstring say 25). ADR-0564: a LAW 1 guard survivor reopens the stage. RULED: ONE more round —
a Sonnet fixer (tests and text only, anti-weakening) then an Opus re-verify. The fix: the reader keeps the fill alpha (`/ca` through
`gs`, saved and restored by q / Q, inherited into forms) and records each text line's lowest alpha; `_faults` composites the ink over
its ground before the 4.5:1 check; a twin `test_mutation_the_marking_alpha_goes_red_by_name` (both boxes rgba(0,0,0,.06); Letter
and A4) red by name on every band; red first: the current `_faults` returns 0 faults on that PDF. Every count in ADR-0565, HANDOFF,
SESSION-LOG's final-tree bullet and the module docstring made true at the FINAL tree (tests collected, passed, the red copy's line).
THE BOUNDARY (R-53's rule): this round closes the legibility class the existing contract already claims — the words, the place,
the size, the ink, the alpha. The re-verify re-runs every mutant named so far (1 pt, 7 pt, alpha, #fff, page swap, text-indent,
max-height, margin 0). A survivor of a NEW kind found after this round is RECORDED and ruled by the lead, not fixed in a further
automatic round.
