# CUI-v2b notes — second independent LAW 1 verifier, W @ 3d3536c7 (PR #756, ADR-0565)
Scratch: /tmp/claude-0/s/307120090921/scratchpad/build/scratch/CUI-v2b/
- Read: lead ruling (whole), all CUI-*.md / RETURN testimony (other scratchpad 140378229121 = older tree).
- Diff 231cc3bf..HEAD: src = base.css +35 (one comment + one @media print block) + pyproject 1.0.317; read every line. Test module read whole (918 lines).
- Only @page in POLARIS css: base.css:237 @page{margin:14mm} (+ lodestar_studio.css, LODESTAR program, out of scope).
- RECORD: exhibits/report_html.py (CLI static exhibit pack, not a web page) carries no marking at all — pre-existing, outside R-56.
- Statics on W: ruff 0.16.9 check . exit 0; format --check . 1483 ok; bandit exit 0. browser census lists the module. LODESTAR --check current 1,275,244.
- Installers: 6 sh/command embed the same wheel, 2,185,081 B, base.css == W's. SESSION-LOG says wheel 2,184,961 B (pre-scanline) -> TEXT stale.
- HANDOFF header: "the previous section (now the archive's top) carries ADR-0563's open items" — archive top is ADR-0564's (verbatim, checked) -> TEXT.
- sweep1 (own population: jacked_up 1/2/2_with_deadline, NEGFLOAT, commercial_construction.xer; compare-012 + timeline-014) running.
- sweep1 (W vs 231cc3bf base.css served by route), console Letter CUI, 47 HTML pages incl /card/* /wbs/* x5 (untested by others), /mission /portfolio /margin /resources /groups /workbench:
  NEW: every sheet of every page has top band == bottom band == _cui_marking(st)[1] (pdftotext -bbox; band = outside 14mm). OLD: 0 bands marked (2 x sheets faults) on every page — oracle has teeth.
  Sheet counts equal old/new on all 47. (/nosuchpage = FastAPI JSON 404, not an HTML page.)
- Nothing hidden: per-sheet content multiset old==new (/help, /onepager-compare after a 2nd load — the first load carries a one-time "Loaded as current" notice: nondeterminism, not the change).
  Raster 100dpi /briefing s6: rows 39.7-90pt ink new 2594 == old 2594 (top-edge line 'cost SPI, and unless' at 39.2-53.3pt intact); diffs only in the band (marking, 15-22pt), the in-flow bar's now-printed ground, the HUD.
- base.css identical at c04193ae and 231cc3bf (no src diff) — ADR's "c04193ae" references are equivalent.
- Version claim: PR heads read via REST: #751 1.0.314, #753 1.0.315, #748 1.0.313 — "claim 1.0.314-316" is the lead's merge-queue allocation (session7 notes: #748->314, #751->315, #753->316), not the heads. Nit (wording), not a defect.
- matrix (W): 61 prints / 493 sheets / 0 faults. CUI console x {Letter,A4,Legal,Letter-landscape} x /mission /scorecards /wbs/jacked_up_schedule_1 /analysis/commercial_construction /onepager-compare;
  daylight/apollo/jarvis x A4/Legal x /mission /analysis/cc + backgrounds-on Letter; options on /scorecards: display_header_footer, margin 0 (explicit), scale 0.5, preferCSSPageSize, margin 25mm;
  UNCLASSIFIED console/apollo x 3 papers x /scorecards /wbs (no CUI text on any sheet); Spanish (lang=es) console/jarvis x Letter/Legal x /mission /onepager-compare; es+UNCLASSIFIED /help A4 daylight.
  Oracle: expected = _cui_marking(st)[1] (session), DOM bars asserted == it; band text == it top AND bottom; the OTHER marking on no sheet.
- Screen (own screen.py: ONE page, base.css <link> swapped old->new->old->leak via page.route; every element (HUD excluded) + ::before/::after/::marker computed style + box; animations paused at 0; reduced motion):
  /help x4 themes, /onepager (slide drawn) x4: old-new 0, old-old 0; leak (block as @media all) 5-6 diffs (bars, ::marker; jarvis + BODY::after; root page auto->cui) = teeth. /analysis/jacked_up_schedule_1 console 0/0, leak 5 (other themes running).
  /analysis/jacked_up_schedule_1 x 4 themes (5510-5570 nodes): old-new 0, old-old 0, leak 5/6. => screen unchanged, 12 runs, teeth shown.
- Module on W: 25 passed (86 s) default fonts; 25 passed (83 s) under fonts-ci3.conf. Import from W's src (printed).
- Module on redcopy (W src+tests, base.css = 231cc3bf's, cmp-identical): 25 failed + 1 error (scanline twin teardown), 0 passed; by name ("sheet 1 of 21: no marking at the top" ..., "shows 31 of 252 runs", "no @page cui", "the rule block is not ONE rule").
- redcopy under fonts-ci3.conf: 25 failed + 1 error, 0 passed (/help 22 sheets).
- OWN MUTANT mutB0 (base.css:237 @page{margin:14mm} -> 14mm 14mm 0): 6 red by name ("sheet 1 of 21: the bottom margin holds ['DISK…%', '◉TELEMETRY'], not CONTROLLED…").
- OWN MUTANT mut1pt (R-56 block font 8pt -> 1pt, both margin boxes): SURVIVES — every_sheet x4, unclassified, spanish, legibly x4, paper twins x3: all green. Printed marking is a dotted line (raster ras/m1pt_top-04.png; pdftotext glyph box 1.7 pt vs 13.64 pt). => TEETH on a LAW 1 guard: the module never pins the marking's SIZE.
- ADR Context table re-measured (old base.css, marking text ANYWHERE on a sheet): /help 21 [1,0x19,1] Letter+A4; no-slide /onepager 6 [1,0,0,0,0,1] / A4 5 [1,0,0,0,1]; /analysis/TP5 11 [1,0x8,1,0] both sizes — all TRUE. `/` printed 2 [1,1] in my session (ADR's 4 [1,0,1,0] was another session; session-dependent, not checked further). New: every sheet 2 (3 on first/last = over-mark, ruling 3).
- Content under the band, all 48 sweep pairs: 46 identical per-sheet word multisets; 2 differ only by the one-shot "Loaded … from" notice of the first load (new2==old2 on re-run).
- Non-browser: airgap + csp_strict_scripts + egress + sec_hardening + static_cache + state_docs + standing_rules + browser_resolver: 65 passed. tests/installer: 72 passed, 3 skipped (pin 163d1942 not dereferenceable in this shallow clone — env; main's installers carry the same pin); lockstep/byte-exact/same-wheel 5 passed.
- CI on 3d3536c7 (REST check-runs): browser success, cui-guard success, lodestar x3, floor, windows, linux success; test 3.11/3.13 in progress at the time.
- mypy / node --check: n/a (only base.css + the test module changed under src/tests).
