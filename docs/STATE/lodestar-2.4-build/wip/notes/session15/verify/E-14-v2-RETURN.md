# E-14-v2 RETURN — second verifier, head c664873, 2026-12-10 18:50Z

Both PRODUCT findings CONFIRMED by my own reproducers (the program as a subprocess; probes `scratch/E-14-v2/`).

## E-14-F1 — CONFIRMED (LAW 1)
- Real input: population list 007 exported as CUI; its `today` cell TYPED in LibreOffice Calc (a General cell: even a correct
  `2026-03-09` becomes the number 46090). Restore in an Unclassified session: **HTTP 500, the file's list on the slide, marking
  still Unclassified, no log step**; the next deck holds 13 of 13 of the file's names under Unclassified strips (`f1.txt`).
  Same on the built archive (3.10), the released 2.4.0, and the committed SSI schedule (format 4, `s1.txt`).
- With scripting on the page says "The upload did not reach LODESTAR." and still draws the old list; its PowerPoint button
  downloads the file's list (`f1b.txt`).
- Controls pass: untouched export, LibreOffice re-save, refused file.
- No ruling intends it; CONTRACT G45 (b) calls this class a defect.
- Fix: read the date before touching the session; refuse it by name.

## E-14-F2 — CONFIRMED (LAW 1, narrower than its title)
- Real Chromium, JavaScript off, the README's plain forms: SSI pair on Compare (CUI), an Unclassified export restored on the
  Timeline. The pair's deck goes from 2 CUI strips per slide to 0; the page shows no sentence (`f2.txt`). JavaScript on: the toast
  names "marking Unclassified applied to both pages".
- The page strips do turn UNCLASSIFIED and the log names the restore.
- Oracle: ADR-0544 "applies … the marking and SAYS so".
- Fix: write the restore's sentence to the landed page's banner (`lodestar_actions.py:227-229`).

## UNVERIFIED
Excel itself (LibreOffice measured). F2 on 2.4.0 (v1's run only). The undo.

## For the lead
Whether a file may lower the marking at all is the operator's. Class sites: `E-14-v2.json`.
