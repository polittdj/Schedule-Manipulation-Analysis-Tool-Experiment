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

## R-65 (2026-12-09 ~01:35Z) — G6 / Pe after the first loop: Pe-v1 FIX-NEEDED -> Pe-fix-v1 FIXED -> Pe-v1-r1 FIX-NEEDED. PRODUCT CLEAN
in every check (both programs, CUI and UNCLASSIFIED probes). The re-verify found a SECOND instance of Pe-v1's class: a marking guard
that runs a CUI session only (A2: POLARIS²'s pptx routes can hard-code the CUI text — mutant O3 — and every test stays green), plus
a TEETH gap on a LAW 1 pin (A2 never checks the swimlane's name whole: mutant O4 drops `<b>` from it, green). ADR-0564: LAW 1 guard
survivors reopen the stage. RULED: ONE more round, and it closes the CLASS, not the instance (the lesson of Ps): EVERY marking
assertion in Pe's three files runs under a CUI session AND an UNCLASSIFIED session, for BOTH programs and EVERY sink Pe judges —
each program's pptx slides, LODESTAR's pdf pages (annex included), each program's printed sheets (C1, done in fix-v1), the studio
over HTTP (B1's /marking) — with O3, its LODESTAR twin (the export route hard-codes the CUI text) and V1 red by name. A2 asserts
the shape named "Lane name: " + MARKS holds MARKS whole on each program's pptx (and LODESTAR's pdf lane block); O4 red by name.
TEXT: C2's docstrings say what C2 judges (the inside-bar texts) — the every-text POLARIS² sweep is BACKLOG for stage E (~1 h);
C1's "the same, byte for byte" becomes "equal as values; A1 holds the bytes". The re-verify re-runs EVERY mutant named so far
(builder MA1-MC4b, V1, V5, the dates mutant, O3 + its twin, O4). Then the chain goes on to the second independent verify (v2).
BOUNDARY (R-53 / R-64): a survivor of a NEW kind after this round is recorded for the lead, not fixed in another automatic round.

## R-66 (2026-12-09 ~02:25Z) — G6 / Pe: Pe-fix-v1-r2 FIXED (the class closed: every marking assertion runs CUI AND UNCLASSIFIED on
both programs and every sink; O3, O3L, O4, O4P, V1, V4, MK and every earlier mutant red by name); Pe-v1-r2 STOP for ONE lead ruling,
otherwise clean (0 product faults in 4 LENS A runs). THE NEW KIND (verified by the lead in the code): `reports/session_payload.py`
writes the record's `"marking"` from `getattr(st, "unclassified", False)` (:368, since 64643f37 / #732, 2026-10-01); POLARIS²'s
`SessionState` has no `unclassified` (web/state.py: 0 hits; its classification is `ai_config.classification`), so POLARIS²'s One-Pager
exports RECORD `cui` in an UNCLASSIFIED session beside correct UNCLASSIFIED strips, and a restore of such a file into LODESTAR re-marks
the session CUI. Over-marking — the safe direction — but the file's record contradicts its strips. RULED (a): RECORDED for the operator
as a POLARIS fix (src, shared file, POLARIS frozen: its own PR, beside the Firefox / Safari question); A1 stays a CUI-session test and
its docstring says why (no xfail, no typed divergence — no cross-PR wedge). The lead fixed Pe-v1-r2's two TEXT items in wt/Pe: A2's
"the last PDF page" -> "the last slide's PDF page — the annex follows it"; A1 and the module docstrings "byte for byte" -> "as canonical
JSON (types kept)" (the browser module's pointer to A1 too). ruff / format clean; the reports file "10 passed in 19.07s". RECORD
(over-marking, pre-existing, not Pe's): the workbook's print header / footer is the fixed CUI sentence in an UNCLASSIFIED session too
(reports/xlsx.py :69-78). The chain goes on to the SECOND independent verify (Pe-v2) with its one loop.

## R-67 (2026-12-09 ~03:00Z) — G6 / Pe: Pe-v2 (the SECOND independent verify) FIX-NEEDED with a lead question. PRODUCT CLEAN: its own
oracle, 8 sessions x both programs (Timeline / Compare, K2 / K1, CUI / UNCLASSIFIED), "CHECKS ok 1200 FAULTS 0", with teeth. D1: the
studio's K = 1 printed sheet (`.ls-print-zone`, the `if (!P)` branch of printPages) is held in NO test for an UNCLASSIFIED session —
mutant K1Z (the K = 1 branch writes the CUI sentence) survives Pe's module, test_lodestar_studio_browser.py whole and the deck /
progress files. RULED: NOT a new kind — it is R-65's CLASS at another K (the lesson of Ps: hold a line at K = 1 AND K >= 2; the
brief's LAW 1 line names "every printed sheet, both programs, K = 1 and K >= 2"). FIX in the one v2 loop: C1's UNCLASSIFIED twin
gains a K = 1 case for each page (Timeline and Compare) on BOTH programs — the studio's one sheet and POLARIS²'s one sheet: both
strips == UNCLASSIFIED_MARKING (never the CUI sentence), visible under print media, ONE source line == the typed route line,
page.pdf 1 sheet on Letter and A4 — K1Z red by name, every earlier mutant still red; plus Pe-v2's two TEXT items (the reports module
docstring's "uploaded the way a browser uploads it" is A1's only; the lodestar file names /onepager-compare/clear for Compare).
Sonnet fixer (tests only, anti-weakening), Opus re-verify. V3 (POLARIS²'s every-text contrast sweep) stays BACKLOG for stage E.

## R-68 (2026-12-09 ~03:40Z) — G6 / Pe ENDS. Pe-fix-v2 FIXED (R-67: the K = 1 print of both programs in CUI and UNCLASSIFIED; K1Z,
K1P, K1N red) -> Pe-v2-r1 FIX-NEEDED + a lead question. PRODUCT CLEAN: its own oracle "CHECKS 1428 FAULTS 0" (K3 / K1, CUI /
UNCLASSIFIED, both programs, every sink), with teeth; every mutant named in G6 (MA1-3, V1, V4, V5, O3, O3L, O4, O4P, R1-3, MB1, MB2,
MK, MC1-3, MC4b, T23, K1Z, K1P, K1N, the dates mutant) red by name on the final files. THE NEW KIND: no module holds that
LODESTAR's printed strips reach the PAPER legibly (print-color-adjust:exact, ink on ground >= 4.5:1) at any K — N6a / N6b / N6c
survive every test, the whole LODESTAR print files included; Polaris²'s strips are held by Pj (:204 / :1599 / _on_paper). The gap
dates from D2e (G5; STAGE-E-G5's L10 held the studio's strips by text only); today every sheet carries two legible strips on paper
(the verifier's raster probe ink.py: 16 sessions x 2 programs, 0 unmarked). RULED (b): RECORDED for STAGE E as an extension of
L10 — the fix the verifier wrote (C1, its twin and the K = 1 test read each LODESTAR strip's computed printColorAdjust == 'exact'
and its ink on ground >= 4.5:1, as Pj's _on_paper does; N6a red on the K = 1 ids, N6b on C1 and the twin, N6c on all), ~30 min.
The G6 chain stops here; the lead JOINS Pe. The verifier's TEXT item ("K = 1 is a code path of its own on each program" — true of
LODESTAR's `if (!P)` branch only; Polaris² builds its one sheet through the same sheets()) is fixed by the lead at the join. V3
(Polaris²'s every-text contrast sweep, ~1 h) stays in stage E's backlog.

## R-69 (2026-12-09 ~06:10Z) — THE OPERATOR'S ANSWERS (typed "1. Y 2. N"): (1) YES — a POLARIS fix so a print from a browser that
does not paint @page margin boxes (Firefox / Safari: the Codex P1 on #756; CUI ruling 8's LIMIT) gives ONE sheet that says to print
from Edge or Chrome instead of sheets with no marking: its own POLARIS PR from main 59ca3053, ADR-0566, v1.0.318 (#748 / #751 / #753
claim 1.0.314-316; #756 took 1.0.317), fail closed (a browser that is not shown to be Chromium-based prints the notice), built and
verified as #756 was (builder, two independent LAW 1 verifies, one loop each; Opus while Fable is spent). (2) NO — the Polaris²
export record's "cui" in an UNCLASSIFIED session (R-66) is NOT fixed: it stays a RECORD (over-marking, the safe direction); A1
stays a CUI-session test.
