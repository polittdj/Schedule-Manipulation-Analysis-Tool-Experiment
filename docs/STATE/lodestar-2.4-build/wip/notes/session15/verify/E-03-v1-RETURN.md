# E-03-v1 RETURN — XLATE (translation seam), head c664873d, verifier Fable 5.2, 2026-12-10 14:59-15:20Z

**Counts:** 5 entries — HOLDS 4 (LAW1-160, LAW1-270, NUM-507, LAW1-034), UNVERIFIED 1 (LAW1-057), FAILS 0, MOOT 0.
PRODUCT 0 · TEETH 1 · TEXT 2 · NOTE 2. Mutants 16: 14 red by name, 2 survived. `lead_ruling_needed`: empty.

**PRODUCT:** none. In 8 non-English sessions (es / fr / de; Timeline and Compare; K 1 and 3; a window; ONE item;
UNCLASSIFIED) driven through the page's own controls and a real `page.pdf()`, every sheet read by poppler carries
the English marking twice and the served source line once; no text handed to the recording translator holds the
marking, the line, the count or the sentinel. LODESTAR itself serves no translator.

**TEETH**
- E-03-F1: with either painter's re-fit observer removed, `test_a_translated_slide_keeps_its_texts_inside_it_on_screen`
  stays green on this machine (it judges "past the viewBox" only); the Timeline mutant also survives Liberation Sans.
  Behaviour changed: 58 of 58 labels drawn wider than their cells (103 units in a 35 cell).

**TEXT**
- E-03-F2: `web/i18n.py:1008` Spanish marking says CLASSIFIED; the server answers it on `/api/translate`; no page or
  sheet shows it (32 pages swept). Known: Q5.
- E-03-F3: `lodestar/README.md:192` "serves its pages only to this computer's own browser" still stands; nothing
  shipped names the browser's own features. Known: STAGEF-013 / -041.

**NOTE**
- N1: the pager's ‹ › faces are handed to the translator and replaced by its answer.
- N2: the server's figure gate is a set check: "slide 3 of 1" and re-paired counts pass; a translated slide and its
  printed sheet (R-52) rest on it. A fake backend stood in for a model.

**UNVERIFIED:** LAW1-057 (real Chrome / Edge features; Q17); Windows' bind itself; whether CI's own fonts kill the
Timeline mutant; the Spanish sweep with a schedule loaded; Firefox / Safari print.

**Do not repeat:** P1-P6 in `scratch/E-03/` (`p1_sum.py` prints P1); NUM-507's outerHTML identity, vacuous without
held texts, is done non-vacuously in `p2c_wide.py`. A second verifier should instead try F1 on CI's real font set.

Files: `notes/E-03-v1.json`, `notes/E-03-v1.md`.
