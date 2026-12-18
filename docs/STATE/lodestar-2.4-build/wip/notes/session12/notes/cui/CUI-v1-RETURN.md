# CUI-v1 RETURN — independent verifier of R-56 / ADR-0565 · FIX-NEEDED (TEXT only; the PRODUCT passes)
W = /tmp/claude-0/s/140378229121/scratchpad/build/wt/cui @ a31525e3 + uncommitted (CUI-rule). W was NOT edited.
Probes: /tmp/claude-0/s/140378229121/scratchpad/build/scratch/CUI-v1/ (probe.py = pdftotext -bbox per sheet; cmp.py;
raster.py; screen2.py). Notes: /tmp/claude-0/s/140378229121/scratchpad/build/notes/CUI-v1.md.

## Scope of the diff
Under src/, the only change since c04193ae is base.css: one region (comment + one @media print block). W's base.css minus
that region is byte-equal to c04193ae's. Every other changed file belongs to R-56 or to the lead's merge of #755.
I read every changed line of base.css, the test module (905 lines) and the R-56 docs.

## LAW 1 — every sheet (Chromium 158, page.pdf; session = pop list + TP4 v1/v3/v5 + TP5)
- All 32 GET pages, Letter: every sheet has the marking in its top band AND its bottom band. No exceptions.
- c04193ae vs W, console, Letter/A4/Legal. Pages: /help, /onepager (empty window), /analysis/TP5, plus /standards,
  /performance, /sra, /mission, /briefing, /evm, /scorecards (the builder tested none of these 7).
  - c04193ae marks the first and last sheet only ([1,0,..,1], some ending 0).
  - W marks every sheet, top and bottom. Sheet counts are the same.
  - Each sheet's content words (outside the bands) are the same multiset. Only the sysmon HUD's live % figures differ.
  - c04193ae's bands hold 0 words.
  - My checker has teeth: with old and new swapped it reports BAD 60.
- Four themes x three paper sizes (/onepager empty window, /briefing, /sra): every sheet is marked.
  - jarvis sheets show their content: raster ink is about the same as daylight's.
- Backgrounds ON, four themes: the margin marking rasters at 21:1 (ink 0 on ground 255).
- UNCLASSIFIED session (/help, /briefing, /standards; console and jarvis; three sizes): every band holds the UNCLASSIFIED text,
  and no band holds CUI text.
- Spanish session (es applied, e.g. "ruta crítica"): every band equals the bar's own DOM text on every sheet. That text stays
  English because the bar is data-no-i18n.
- Nothing hidden under the marking. On /briefing sheet 3, a text line sits at the sheet's top edge (38.3-53.6 pt), below the
  marking (11.8-25.4 pt). It reads intact: 2102 ink px in c04193ae's print, 0 lost in W's (100 dpi). Band ink: W = c04193ae + 756.

## Screen unchanged
- Cross-load diffs were all noise: custom-property order and a lazily built tip.
- So I tested inside one page. I served c04193ae's base.css by page.route, inserted W's block through CSSOM and snapshotted
  before and after: every element plus its ::before/::after, box and all computed properties.
- Result: 0 differences on /help, /onepager and /analysis/TP5 in all four themes. ("/activities" is not a route. Its activity
  table is /analysis/{name}.)
- Teeth: the block served as @media all goes red. Both bars change, page becomes cui, and in jarvis BODY::after changes.

## Teeth of the new test
- W: 25 passed (76 s).
- Scratch copy with c04193ae's base.css: 25 failed + 1 error, by name ("sheet 2 of 21: no marking at the top" ...).
- My own mutants, in scratch copies:
  - (A) the two :has selectors swapped: 8 red by name ("the top margin holds ['UNCLASSIFIED•NOCUICONTROLSASSERTED'], not
    CONTROLLED…").
  - (B) `@page cui:left`: 6 red, each naming the odd sheets. The UNCLASSIFIED test correctly stays green.

## Gate
- ruff check 0; ruff format --check 0 (1483); bandit exit 0; node --check clean. mypy n/a: no .py under src changed.
- airgap + csp_strict_scripts + egress + state_docs + standing_rules + tests/installer (lockstep and byte-exact static):
  122 passed.
- LODESTAR --check is current. The module is in tools/browser_modules.py's census.

## Defects (TEXT)
1. ADR-0565 is stale in several places:
   - Verification says "21 tests" and "21 failed, 1 error". Now 25 tests; 25 failed + 1 error on c04193ae.
   - The FIXED jarvis bullet sits under "Deliberately NOT done".
   - Decision lists 3 rules but omits the 4th (scanline display:none).
2. HANDOFF.md is stale:
   - It says "ADR-0564 is held by the G6 Pe work on its own branch". ADR-0564 is #755's, on main.
   - It says "21 tests" and "21 passed / 21 failed, 1 error".
   - The FIXED bullet sits under "Deliberately NOT fixed".
3. NEXT-SESSION-PROMPT.md:45 still lists "jarvis prints near-blank pages" under "Next (lead rulings)". It is fixed, and the
   other two items were ruled separate tasks.

UNVERIFIED (no Firefox or Safari here, no real print dialog): Firefox/Safari, and the dialog's "Margins: None".
