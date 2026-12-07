# Pb-v2 RETURN — PASS · wt/Pb @ d20f393d (HEAD verified) · 16:32Z

ORACLE (own, `scratch/Pb-v2/probes/oracle.py`: raw rows → expected items/lanes/milestones/links; product read only from the dumped `studio_state`): 151 cases = every 10th `deck_cases()` + all link cases + AT_THE_FLOOR + named + cap130/pair/links + t3/c3. K census 108 at 1, 43 at ≥2. Checked: each item once over the pages, `left_off` empty, risks; headline lanes/ms/acts/"on K"; HUD; sub "the K slides"; deck sentence "needs K"; subtitles "slide k of K"; `continued`/`more` from lane indices; null keys at K=1; link flags, rail, "N of M" (N = ends on no common page). Result: 150 agree; 1 disagreement `x-noted` = ORACLE WRONG (a row with no swimlane and none above is skipped by the intake; product's own "Rows skipped" notice; H identical). Teeth: 6 in-memory mutants all RED by name ("2 of 3 want 1 of 3"; lanes 20 want 38; flag; continued; item twice; K). On H's dump: left_off 19, items differ 20, headline 8.
Records: timeline-006 38/29/40 on 2; t3 816/86/783 on 29; c3 K30; cap130-links "1 of 3".

K=1 SAMENESS (k1diff.py vs a git-archive H, live): 108 K=1 cases — moved ONLY layout ×5 (AT_THE_FLOOR), compare-030 notices + main, R-31 rail words. Unnamed: 0.

PRINT (page.pdf, no manual beforeprint; pdftotext): 13 cases incl c3 K30/t3 K29: Letter = A4 = K, 2 strips each sheet, subtitles in order, sheets gone after. H: cap130 1 sheet (want 3).

LAW 1 (print sink): s120-3-2 / compare-120: `<b>` 0, MARKS as text, sentinel absent in DOM/page/PDF (control: sentinel IS in the file).

R-40 RECORD (/api/swap SSI pair, min of 3): H 1.975 s (load 1.42–1.55); build 4.722 s (load 1.57–1.62; 1,998,103 B, K 15).

ALSO: diff = 9 M + 2 new, all Pb's OWNS (R-34 file granted). Every src line read. Tests one at a time all green (deck_studio 13, deck_browser 13, schedule_page 539, server 197, record_2_2 22). Expected reds: pyz 2 + installer lockstep 1 — REBUILD NEEDED. Gate: ruff clean, format 1974, mypy 195 clean, bandit 0, node 0.

UNVERIFIED: printing from a real browser menu before the boot /api/state answers.
