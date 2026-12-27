# CUI-v2b RETURN — second independent LAW 1 verifier, W @ 3d3536c7 (PR #756, ADR-0565) · FIX-NEEDED (1 TEETH, 2 TEXT; PRODUCT passes)
W NOT edited. Probes: /tmp/claude-0/s/307120090921/scratchpad/build/scratch/CUI-v2b/ (probe.py = own pdftotext -bbox per-sheet oracle;
sweep1/matrix/screen/screen2/adrtable/allcontent .py + .out; redcopy, mutB0, mut1pt = scratch copies). Notes: notes/cui/CUI-v2b.md.
## Diff 231cc3bf..HEAD: src = base.css +35 (one comment + one @media print block) and pyproject 1.0.317; tests = the new module (read whole);
docs = ADR-0565, HANDOFF (+archive rotation: ADR-0564's section verbatim, checked by diff), SESSION-LOG, NSP, LESSONS; nine installers. All R-56.
## LAW 1 — own oracle (expected = _cui_marking(st)[1] from the session; DOM bars asserted == it; per sheet the words OUTSIDE the 14 mm content
area, top AND bottom, == the marking; the OTHER marking on no sheet). Own population: mspdi jacked_up_schedule_1/2/2_with_deadline,
NEGFLOAT_SubDay_Probe, xer commercial_construction, pop compare-012 + timeline-014 (slide drawn) — none used by CUI-b/v1/v1-r1/v2.
- Sweep, console Letter CUI, 47 HTML pages incl. /card/* x5 and /wbs/* x5 (untested before), /mission /portfolio /margin /resources /groups
  /workbench: W every sheet of every page marked top+bottom; 231cc3bf's base.css (page.route) 0 bands marked (oracle has teeth); sheet counts equal.
- Matrix: 61 prints / 493 sheets / 0 faults — Letter/A4/Legal/Letter-landscape x 5 pages; daylight/apollo/jarvis (+backgrounds on);
  display_header_footer, explicit margin 0, scale 0.5, preferCSSPageSize, margin 25mm; UNCLASSIFIED (console/apollo x 3 papers, no CUI text);
  Spanish (lang=es; console/jarvis x Letter/Legal); es+UNCLASSIFIED /help A4.
- Nothing hidden: per-sheet content words old==new on 46/48 pages, the 2 others differ only by the first load's one-shot "Loaded … from"
  notice (re-run: identical). Raster 100 dpi /briefing s6: rows 39.7-90 pt ink 2594 == 2594 (top-edge line 39.2-53.3 pt intact).
- ADR Context table re-measured on 231cc3bf's css: /help 21 [1,0x19,1], /onepager empty 6 / A4 5, /analysis/TP5 11 [1,0x8,1,0] — TRUE.
## Screen (own: ONE page, base.css <link> swapped old->new->old->leak via page.route; every element (HUD excluded) + ::before/::after/::marker
computed style + box; animations paused): /help, /onepager (slide), /analysis/jacked_up_schedule_1 x 4 themes = 12 runs: old-new 0, old-old 0;
leak (block as @media all) 5-6 diffs each (bars, ::marker, jarvis BODY::after, root page auto->cui).
## Module: W 25 passed (default fonts, 86 s) and 25 passed under fonts-ci3.conf (83 s). redcopy (231cc3bf base.css): 25 failed + 1 error,
0 passed, by name, under default AND CI fonts (/help 22 sheets under CI's). Own mutant mutB0 (@page margin bottom 0): 6 red by name.
## Gate: ruff 0.16.9 check . 0 · format --check . 0 (1483) · bandit exit 0 · mypy/node n/a (no .py/.js under src changed) · airgap, csp_strict,
egress, sec_hardening, static_cache, state_docs, standing_rules, browser_resolver: 65 passed · tests/installer 72 passed + 3 skipped (env: pin
163d1942 not dereferenceable in this shallow clone; main carries the same pin) · lockstep 5 passed; the 6 sh/command installers embed one wheel,
2,185,081 B, base.css == W's · LODESTAR --check current · module in the browser census · CI on 3d3536c7: browser + cui-guard success.
## Defects
1. TEETH (LAW 1 guard survivor): the module never pins the marking's SIZE. Mutant mut1pt (R-56 block `font:700 8pt` -> `1pt`, both boxes): every
   contract test (every_sheet x4, unclassified, spanish, legibly x4) and the 3 paper twins stay GREEN, while the printed marking is a dotted line
   (ras/m1pt_top-04.png; glyph box 1.7 pt vs 13.64 pt). Fix (test only): _Paper records each run's glyph size (Tf size x text-matrix/CTM scale);
   _faults adds "sheet i of n: the <band> marking is <s> pt" when below the declared 8 pt (small tolerance); show it red on mut1pt by name.
2. TEXT: HANDOFF.md header — "The previous section (now the archive's top, verbatim) carries ADR-0563's open items": the archive's top is ADR-0564's
   (#755) section. Fix: name ADR-0564's section (ADR-0563's is the one after it).
3. TEXT: SESSION-LOG's ADR-0565 entry gives the wheel "after the last src/ edit" as 2,184,961 B — the scanline rule came later; the installers
   embed 2,185,081 B. HANDOFF says "Gate on the final tree: see SESSION-LOG", but that gate is the builder's pre-merge tree (format 1481 files;
   the final tree 1483). Fix: append the final-tree wheel size and gate line to the log; point HANDOFF at it.
## Nits / RECORD (not defects): "#748/#751/#753 claim 1.0.314-316" is the lead's merge-queue allocation (heads read: 1.0.313/314/315);
ADR/HANDOFF "42 sheet-bands", "sheets 2-21" are default-font counts (CI: 44, 2-22); "22 modules: 303 passed" lists no modules (not re-run);
exhibits/report_html.py (CLI exhibit pack) prints no marking at all — pre-existing, beyond R-56. UNVERIFIED (unchanged): Firefox/Safari print,
the real dialog's "Margins: None".
lead_ruling_needed: none
