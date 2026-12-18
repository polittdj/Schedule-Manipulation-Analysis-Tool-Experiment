# E-04 v2 RETURN — second verifier on E-04-F1 (head c664873d, 2026-12-10 18:25Z)

**E-04-F1 (LAW 1): CONFIRMED** — my own reproducer (v1's probes not read).

ROUTE: the shipped `lodestar/LODESTAR.pyz` under Python 3.10; a real Chromium uploads `page_space_population`'s list-233.xlsx
(155 rows; K = 2 by the state and the exported PPTX); the page's own Print button; sheets by `page.pdf`; read by pdftotext AND
a raster count of the marking's colour. `scratch/E-04/v2/v2probe.py`, logs `v2/out/run*.log`.

PRINTED: `Executive 100%  sheets 5 (K 2)  bands/sheet [1, 0, 1, 0, 1]  source/sheet [0, 0, 1, 0, 1]  task words [0, 40, 0, 38, 0]
=> sheets with a slide and NO marking: [2, 4]`. Same on B5, A5, Statement, Letter >= 120 %, A4 >= 110 %; K = 3: [2, 4, 6]; Compare too. Controls green (Letter / A4 / Legal, Letter 105 %, A4 102 %). My geometry prediction (breaks iff short side
- 0.8in < 7.3in x scale) matched 12 of 12. Seen: `v2/out/exec-sheet2-2.png`, the slide, bare.

CAUSE: a scratch copy with only `height:7.3in` -> `100vh` holds on short paper.

ORACLE: R-32 (A178). RULINGS: none makes it intended (ATTACK-347: a page count only); R-79 applies.

SCOPE CORRECTION to v1: at Letter 106-110 % / A4 103 % the slide's sheet KEEPS its top strip (loses the second, and the line);
wholly bare sheets start at Letter 120 % / A4 110 %. Default paper at 100 %, and K = 1: fine.

CLASS: one site, `lodestar_studio.css:523`. POLARIS² (`100vh`) MEASURED fine on the same papers and scales. No test prints a
deck on short paper or scaled; README :105-106 is false there.

FIX EXPECTED: no fixed-height sheet — R-79's margin boxes + guard, a short-paper and a scaled test.

NOT ESTABLISHED: Chrome's own dialog / a real printer (R-76); Firefox / Safari; UNCLASSIFIED; a schedule deck.
