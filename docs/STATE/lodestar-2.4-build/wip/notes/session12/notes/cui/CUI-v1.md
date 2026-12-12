# CUI-v1 notes — independent verifier of R-56 (every printed sheet carries the marking)
W @ a31525e3 + uncommitted (CUI-rule). Probes: /tmp/claude-0/s/140378229121/scratchpad/build/scratch/CUI-v1/
(probe.py = own per-sheet check via pdftotext -bbox; cmp.py = old/new; raster.py = pdftoppm; screen.py = cross-load diff).
- Diff vs c04193ae under src: base.css only (+35). Other changes: test module, ADR/HANDOFF/LOG/LESSONS/NSP, pyproject, 9 installers
  — all belong to R-56 (or the lead's merge of #755).
- Sweep, Letter, every GET page (32) with pop list + 4 schedules: EVERY sheet top AND bottom band == marking, no exceptions.
- rA (old vs new, console, Letter/A4/Legal; /help /onepager?empty /analysis/TP5 /standards /performance /sra /mission
  /briefing /evm /scorecards): old = [1,0..,1(,0)] on all; new = every sheet top+bottom; sheet counts equal; per-sheet
  content word multiset identical (sysmon HUD % masked); 0 words in old bands. Checker teeth: swapped old/new -> BAD 60.
- Raster (50 dpi): middle sheets differ only 11-15 px at the content bottom (HUD live figures); first/last differ by the
  in-flow bar ground (print-color-adjust). /briefing sheets 3,4: old band ink 350/348 px (ascenders of a top-edge text line
  at 38.3pt) -> new = old + 756 exactly: disjoint from the marking (11.8-25.4pt). Text at the top edge readable.
- /activities does not exist as a route (TEXT in the brief); activity table = /analysis/{name}.
- rB (new, 4 themes x Letter/A4/Legal; /onepager?empty /briefing /sra): every sheet top+bottom. jarvis content ink per sheet
  ~ daylight's (raster) — the scanline rule holds.
- rC UNCLASSIFIED (console+jarvis x 3 sizes; /help /briefing /standards): every band == UNCLASSIFIED text; CUI text in no band.
- rD Spanish (es applied: 'ruta crítica' in content; console+apollo x 3 sizes; /onepager?empty /analysis/TP5 /mission):
  every band == the DOM bar text (English, data-no-i18n) top+bottom, every sheet.
- rE backgrounds ON, 4 themes: margin band raster ground 255 / ink 0 = 21:1 on sheets 2-3.
- Screen: cross-load diff = noise (custom-property enumeration order; lazily built tip shifts index keys; renderer died on a
  property-level dump of /analysis). Used screen2.py: c04193ae base.css served by route, W's R-56 block (W == c04193ae + that
  one region, verified textually) inserted by CSSOM in ONE page, 2 snapshots: 0 diffs, /help /onepager /analysis/TP5 x 4
  themes (incl. ::before/::after with content). Teeth: block as @media all -> 2 bars differ + page:cui; jarvis -> also
  BODY::after display:none.
- pytest module on W: 25 passed (76 s). Scratch copy with c04193ae base.css: 25 failed + 1 error, by name ("sheet N of 21: no
  marking at the top"...). Own mutants (scratch): mutA selectors swapped -> 8 red by name ("the top margin holds
  ['UNCLASSIFIED•NOCUICONTROLSASSERTED'], not CONTROLLED..."), mutB `@page cui:left` -> 6 red, odd sheets named.
- Top-edge text (/briefing sheet 3, 38.3-53.6 pt) reads intact; 2102 ink px in old, 0 lost in new (100 dpi).
- Gate: ruff 0, format 0 (1483), bandit 0, node --check all ok; mypy n/a (no src .py). airgap+csp+egress+state_docs+
  standing_rules+installers: 122 passed. LODESTAR --check current. Module in tools/browser_modules.py census.
- TEXT stale: ADR-0565 (21 tests / 21 failed 1 error; FIXED bullet under "NOT done"; Decision omits the scanline rule);
  HANDOFF (ADR-0564 "held by G6 Pe on its own branch" — it is #755 on main; 21 tests/21 passed; same heading);
  NEXT-SESSION-PROMPT:45 lists the fixed jarvis item under Next.
