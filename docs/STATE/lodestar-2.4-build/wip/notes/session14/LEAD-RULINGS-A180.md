# Lead rulings — A180 (2026-12-09, Opus 5.5, effort max; LODESTAR lead after A179)

These continue A179's R-61 … R-69 (`session13/LEAD-RULINGS-A179.md`) and override every brief, as those do.
Times UTC (ET = UTC-5).

## R-70 (~20:42Z) — #757's guard FORCES what it relies on; fixed at the source, before the merge

A verifier (Pj-guard-v, run `wf_6f461174-b73`) printed #738's One-Pager deck on a LOCAL trial merge of #738 (373495cb)
with #757 (d54ec39e) under the not-Chromium simulation: ONE sheet holding only the notice — both in-flow marking bars
`display:none`, hidden by #738's `app.css` print rule `body.op-paged>:not(.op-print-pages){display:none!important}`.
#757's guard only EXEMPTED the bars from its own hide rule. In a real Firefox / Safari (no `@page` margin boxes) that
sheet carries NO marking. Without #757 the deck printed K sheets, each with Pj's in-flow strips. Latent on `main`
(the lead's census: no shipped stylesheet or inline `<style>` on `main` hides the bars in print), live with #738.
RULING: fix the CLASS in #757 before merging — the guard forces its two bars and the notice in guard mode. Within
R-69's yes ("ONE marked sheet") and its approved process (Opus builder + independent verify while Fable is spent).
A real fix push also gave #757 a fresh CI run (the macOS job's standing-OK re-run was already spent on d54ec39e).
Built (R70-fix, run `wf_5115f2ec-0c3`): an id-boosted unlayered force rule (1,2,2) + the same rule inside
`@layer sf-print-guard`.

## R-71 (~21:00Z) — the converse, and a test re-aim

The R-70 fixer measured the converse (STOP, not RECORD): a page print rule FORCING a body child shown above the hide
rule's specificity beats the guard — `/help` printed 21 sheets under the simulation. RULING: (a) the fixer's re-aim of
the twin `_bars_hidden_too` (it now also removes the force rules; its assert unchanged) is ACCEPTED — its old mutant
became equivalent once the force rule existed; (b) close the converse in #757 NOW with the same mechanism (an
id-boosted unlayered copy of the hide rule + the hide rule in the layer). OUT of the class, disclosed, not fixed: a page
hiding the bars by `visibility` / `opacity` / an inline `!important` style / an earlier-declared page `@layer`.
Built (R71-fix, run `wf_560cf83e-7b5`); the hide rule's real specificity is 0,3,2 (the docs had said 0,2,2).

## R-72 (~21:56Z) — the R-70/71 re-verify's findings

R70-71-verify: product PASS (the #738 deck: 32/32 ONE clean sheet fixed, 32/32 red unfixed; Chromium 32/32 identical;
screen unchanged in four themes) but FAIL on tests/docs: (1) TEETH, LAW 1 — the id in the unlayered force rule had no
product assert (the no-layer twin's shapes sit below 0,2,2); (2) TEXT — ADR-0566's QC-3 row called it SURVIVED on
evidence that could not refute it; (3) TEETH — the class tests' `/onepager` depended on test order (a module-scoped
window); (4) TEETH noise — a locator failing inside a playwright route handler surfaces as timeouts and cascades.
RULING: fix 1-3 now (tests and docs only: a Sonnet fixer under ADR-0564's anti-weakening rule, an Opus re-verify over
ALL the verifier's mutants); 4 to the backlog, disclosed in #757's HANDOFF "Deliberately NOT done". R72-verify: PASS
(all 16 mutants red, no product-fault red lost; determinism proven). The lead corrected the two TEXT slips it found
("8 mutants / three tests" -> 8 of 16 / FIVE) and disclosed its coverage note (the empty-window One-Pager is no longer
hostile-tested). Committed 210f999f, pushed 23:02Z.

## R-73 (~23:35Z) — #738's merge-ahead tests: fold the verifier's two notes in now

The #738 pre-build (run `wf_fd5f51a6-fdc`: M738-b builder + M738-v verifier on trial `wt738t2` = 373495cb + 210f999f)
PASSED. Its notes: TEETH — the new deck guard test went red only with BOTH force copies removed; TEXT — the census
comment could name the `sf-print-marks` class on `<html>`. RULING: add both to the #738 tests commit now (cheaper than
a backlog item; the evidence was in hand): `test_without_the_layer_the_unlayered_force_alone_holds_on_the_deck`
(`css=_no_layer`): GREEN on the trial (5 deck-guard tests passed), RED by name on a copy of the verifier's
`m_uforce` tree (both bar faults). Trial tests commit 55f15979, final tree c7b6ab3c.
