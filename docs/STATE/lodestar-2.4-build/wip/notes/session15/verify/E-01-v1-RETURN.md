# E-01-v1 RETURN — POLARIS printed sheets, the print guard (head c664873d, 2026-12-10 14:59-15:40Z)

**Counts:** 22 entries — HOLDS 19 · FAILS 0 · MOOT 1 (LAW1-244) · UNVERIFIED 2 (LAW1-287, NUM-525).
PRODUCT 0 · TEETH 2 · TEXT 0 · NOTE 2. Mutants: 16, 2 survived. Worktree untouched.

**Oracle (mine):** pdftotext / pdftoppm on every PDF; both markings and the notice typed by hand.
- Chromium as served: 43 nav-reachable pages, 242 sheets, plus /help, /analysis, the empty-window One-Pager (6 / 5),
  Compare's 17-sheet case, the deck at K = 1, 2, 3, Letter and A4, CUI / UNCLASSIFIED / Spanish, four themes: every sheet's
  first and last line is the marking, ink 21:1 (deck strips 10.4:1 / 8.3:1).
- Not-Chromium simulation and scripting off: every print ONE sheet, text exactly [marking x2, notice, marking x2]; the deck's
  own print rule in effect ([op-paged, K]); the no-layer case holds; hostile names and the sentinel on no guard sheet.
- 0,3,2 by hand; census 629 / 627 and 979 / 977 counted; all nine installers carry the guard files byte-identical.

**TEETH**
- E-01-F1: a string version compare lifts the guard for Chromium 90-99; 143 of 143 pass.
- E-01-F2: a catch block that lifts the guard (fail open) passes 143 of 143.
The head's printguard.js is right on both (node, 19 brand lists).

**UNVERIFIED**
- A real Firefox / Safari print (only Chromium here; simulation only).
- The REAL print dialog's Margins None / Minimum in Chromium (ADR-0565 :132): `chrome_kwargs()` is the headless shell, no
  preview. `scratch/E-01/probe4.py` is ready; it needs the full Chromium under xvfb-run — the lead's call.
- Margin boxes "from Chromium 131"; CI's font figures (22 sheets / 44 bands); CI's state; 59ca3053's "36 failed / 4 passed".

**Do not repeat:** the two modules at head (113 + 30 passed); the 16 mutants; m16 = ADR-0565's "29 failed, 1 passed,
1 error" exactly; the disclosed limits (two ids without @layer, visibility, opacity) are real and absent from src/.
m7 / m7b did NOT reach the reader's ground-alpha limit (LAW1-288): economy mode kills them first.

Files: `notes/E-01-v1.json`, `notes/E-01-v1.md`, `scratch/E-01/` (probes, mutants, logs, PDFs).
