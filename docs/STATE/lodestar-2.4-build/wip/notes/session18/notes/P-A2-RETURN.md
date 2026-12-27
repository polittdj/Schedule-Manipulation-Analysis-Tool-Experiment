# P-A2 RETURN — lane P round 2, STEP 1 (attacker), Opus 5.5 — DONE

Document: `$B/lanep/ATTACK-P2.md` (complete). Notes: `$B/notes/P-A2.md`. Patch: `$B/lanep/P-v2-on-ba09ff5.patch`
(v2 §4 re-created from its words; applies on T; rebuild the pyz after). Harness: `$B/lanep/dlg2/` (+ `batteries/`).

- Harness PROVEN RED first: a static page's fixed bottom bar lost on 13/13 sheets scrolled 1400 px (None), whole at 0.
- Re-anchor: no print / STATIC_ASSETS / MODULES hunk since c664873d; every v2 seam exists (server :209, studio :2061,
  README :106 moved).
- RED on T: E-04-F1 for a list deck AND (new) the twin's schedule deck through #lsFile (K=2: 5 sheets on A5);
  launch/empty one unmarked sheet; non-Chromium K sheets; E-02-F1 (a 2.3:1 strip mutant passes 15 print tests).
- N1: LODESTAR's document cannot scroll; 72 real-dialog runs whole; forced-scroll mutants whole too -> no clip.
  N2 moot; N3 no effect; N6 confirmed (no base.css/app.css requested).
- N4 (NEW, LAW 1, on T AND on main's LODESTAR 2.4.0): Ctrl+P + "Selection only" prints ONE UNMARKED blank sheet
  (Chrome's header/footer only; no schedule content can reach it). The proto's printguard.js closes it.
- Proto: v2's witnesses green (14/14 dialog, page.pdf matrix, guard 17/17); pin census = v2's eleven exactly.
- FELL: witness 4 as worded (deck geometry moves 28.5 pt; words and K hold); A6 200 % strips WRAP (a one-line
  reader misreads them); printguard's comment is POLARIS-only (TEXT).
- UNVERIFIED: printer, other browsers, Compare deck K>=2, v2's 330-char case, pointer clicks.
- lead_ruling_needed: N4 on main (recommend no main hotfix: content-free, R-100 Q5's class; fixed by lane P).
