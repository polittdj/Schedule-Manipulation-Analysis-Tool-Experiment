# CUI-v2 notes — second independent LAW 1 verifier of R-56 / ADR-0565 (W @ a31525e3 + uncommitted)
Scratch: /tmp/claude-0/s/140378229121/scratchpad/build/scratch/CUI-v2/ (probe.py = own pdftotext -bbox oracle; screen.py = own screen diff)
- Diff vs c04193ae under src: base.css +35 (one comment + one @media print block); pyproject 1.0.317. Read every line of base.css diff,
  the test module (918 lines), ADR-0565, HANDOFF/NSP/SESSION-LOG diffs vs HEAD.
- All HTML pages go through chrome._page (_LAYOUT) or launch._launch_html; both put both bars as direct children of body and link base.css.
- W module run: 25 passed (72.6 s), import from W's src.
- Own population (not the builder's / v1's / v1-r1's): golden Project2 + Project5 mspdi + TP4_DataCenter_v3.
- Sweep W, console, Letter, CUI, 36 GET pages + /analysis/Project2,/Project5 + 404: every sheet top+bottom == CUI_MARKING (oracle = htmlkit
  constant chosen by the classification I set, == _cui_marking(st)). /help 21, /sra 20, /analysis/Project5 15, /standards 14, /performance 13.
- old (c04193ae base.css served by route) vs new on 13 multi-sheet pages, Letter: old margin bands empty on every sheet (oracle has teeth);
  sheet counts equal except / (3 vs 4) — / is NONDETERMINISTIC (old printed 4 then 3 in two runs; new-noNamed/noBar variants 3):
  not the change. Per-sheet content word multisets (HUD masked) identical on all 12 other pages.
- Matrix W: CUI 4 themes x Letter/A4/Legal x /sra /analysis/Project5 /risks = 36 prints 459 sheets; UNCLASSIFIED console+jarvis x 3 x
  /standards /analysis/Project2 = 12 prints 158 sheets; Spanish (lang=es applied, /help 24 sheets) console+daylight x 3 x /performance
  /analysis/Project5 /help = 18 prints 274 sheets: 0 faults (every sheet top+bottom band == oracle; no other marking text in a band).
  'straddle' hits = pre-existing top-edge lines (yMin 38.5 < 39.7) present identically in old.
- Raster 100 dpi old vs new (/risks s6, /briefing s3, /sra s3): diffs only in 10 rows inside the margin band; rows 39.7-90pt identical
  (ink 2105/2105, 4909/4909, 2381/2381); top-edge line at 38.5-52.5pt intact; marking 11.8-25.4pt. jarvis ink share ~ console's.
- Static gate: ruff check 0 (0.16.9), format 1483 ok, bandit 0, node --check all ok. mypy n/a (no .py under src changed).
- i18n catalog holds an ES entry for the marking ("Información Clasificada Controlada • CUI" — 'Clasificada' = classified: a
  mistranslation) — UNREACHED by the bars (data-no-i18n); pre-existing, RECORD.
- Screen (own screen.py: ONE page, its base.css <link> swapped old->new->old via page.route; every element + every element's
  ::before/::after/::marker computed style + box; animations paused at 0; HUD skipped): /help /onepager /analysis/Project2 x 4 themes x
  reduced-motion reduce/no-preference = 24 runs, old-vs-new 0, old-vs-old 0; computed `page` on root = auto on screen.
  Teeth: W's block served as @media all -> 4 diffs (console: both bars + ::marker) / 5 (jarvis: + BODY::after display), root page: cui.
