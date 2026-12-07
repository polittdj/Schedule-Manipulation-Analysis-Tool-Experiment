# Pb-v1 RETURN — FIX-NEEDED · wt/Pb @ d20f393d (verified) · notes/Pb-v1.md · 2026-12-07 15:46Z

FILES: 11 changed, all Pb's (R-34 grants page_space_browser). Every changed line read. Gate: ruff clean, format "1974 files", mypy "no issues in 195", bandit 0, node ok.

LENS A (own code, nA/nB/hdig.py): timeline-006 K2, lanes 38 (raw and pages JSON), 29/40, HUD 38. t3 K29 816/86/783. cap130 K3 "on 3 slides". Links from pages JSON: "1 of 3", [F,T,T], rail matches (timeline+compare). Every population "links" case: own == shown. H_DIGESTS 100/100 + NOTED re-computed on an H copy: equal. K=1 DOM census = H. LAW 1: sentinel 0 in state; marks only inside JSON.

RED/GREEN: deck_studio H "13 failed" / wt "13 passed"; deck_browser H "11 failed" / "11 passed"; re-pins 12 red on H by name; H's dense page-space test and census control red on build. Must-hold (~45 files, one at a time): green. Tripwire "22 passed". Expected reds: pyz 2, installer 1 (REBUILD NEEDED).

R-32 STOP verified: prov 'SOURCE: long.xlsx · DATA DATE…' ≠ onepager_actions.py:1099 'Source: … · 130 items · generated … by …'. LEAD MUST RULE (OWNS of onepager_actions.py, or permission to compose the string).

DEFECTS (my mutants survive the stage's tests; probe shows a visible change):
1. Ma: all four view.at resets removed. deck_browser "11 passed". Probe: Timeline slide 3 → Compare tab: build "Slide 1 of 3", mutant "Slide 3 of 3". Need a test.
2. Mb2: at K≥2 the preview paints S.pages[at]. "12 passed". Build DD x1 805.333 == preview today_x; mutant 773.192. The test compares keys only.
3. Md: Ctrl/Meta+→ pages. Survives; mutant "Slide 3 of 3".
4. Mc: → pages during the tour. Survives; mutant "Slide 2 of 3".
5. R-28's record (a print from the browser's own menu at boot is UNVERIFIED) is missing.

RECORD: SSI /api/state 2,291,470 B (builder 1,998,050), page 1,067,777 B, form swap 0.065 s. "1 swimlanes" plural: pre-existing (H).
