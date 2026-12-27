# H-D1 RETURN (designer, POLARIS LAW-1 hotfix) — 2026-12-11
STATUS: design done, measured; nothing built in the tree. Detail: `hot/DESIGN-H.md`.
RED on main (real Chromium 158 dialog, my re-created driver): 48 runs — every None / Minimum / Custom-4pt run leaves
sheets 2..n-1 unmarked (/help Letter 2..22 of 23; /analysis Letter 2..9 AND 11 of 11), CUI and UNCLASSIFIED; Default
marks all. Minimum fails like None on my route.
CHEAP WITNESS: no plain CI route shows it (page.pdf any margin/preferCSS, CDP printToPDF 0, CLI, headless=new); page.pdf
with an injected `@page{margin:0!important}` reproduces the dialog's None sheet for sheet (6/6 pairs).
DESIGN: base.css only — inside ADR-0565's block, the bars become fixed (repeat on every sheet), 2vw black-on-white,
inset 2.6vw, body padding 7vw cloned (`box-decoration-break:clone`), scoped `body:not(.op-paged)`; HUD hidden in print.
Every sheet marked at Default/None/Minimum/Custom, Letter/A4/A5, 50-200 %, landscape, 4 themes, CUI/UNC; guard 1 sheet
(simulated, scripting off). Pins moved: none (30/30, 113/113, 23 readers). Witness scratch: main 14 failed, F2 14 passed;
twins red by name (fixed, padding, px size); inset twin needs a refined check.
MERGE-AHEAD: unscoped padding breaks #738's deck (sheets 2,4 unmarked); scoped = identical to #738.
RULINGS: Q1 keep margin boxes; Q2 hide HUD; Q3 scope on main; Q4 browser job not in check's needs; Q5 sizes; Q6 sim witness.
UNVERIFIED: physical printer, other browsers/Windows, Chromium <158, Headers-and-footers ON (unavailable), A6/B5.
