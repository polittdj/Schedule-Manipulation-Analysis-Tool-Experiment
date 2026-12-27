# Pe-v1 RETURN (first independent verifier of G6 / Pe; A179; Opus 5.5) — 2026-12-09 ~00:47Z — FIX-NEEDED
wt/Pe HEAD == H6 2668bf89; `git status --porcelain`: only the 3 new test files (untracked); `diff --stat H6`: empty. Import printed under wt/Pe/src.
Nothing edited in wt/Pe or M; mutants only in my copies scratch/Pe-v1/mut/<M>/src. Notes notes/Pe-v1.md; probes scratch/Pe-v1/probes/.
PRODUCT (LENS A, my own session — 150 rows, 5 lanes, the five marks as lane + task + FILE name set in state, sentinel in unread col G,
one cross-slide link, clock 2028-03-15 frozen for both, deck taken from the Python seam): CLEAN, timeline K3 [60,60,30] and compare K3
[60,30,60], CUI AND UNCLASSIFIED. Seam == POLARIS² #opPages == LODESTAR /api/state pages; both pagers paint page k == deck page k; each
program's K sheets (Letter/A4 K): keys == page k, both strips == its own marking (lodestar_shell.marking / chrome._cui_marking), ONE
source == the typed route line, no <b>, sentinel 0; pptx of both routes K slides marked + sourced; LODESTAR pdf K+1 (annex) marked +
sourced; sentinel 0 in every member / stream / cell (broad regex). Studio over HTTP (export, restore of each, /marking, /undo): B1 green.
RUNS: reports file "8 passed in 18.17s"; lodestar file "3 passed in 7.46s"; browser module default fonts "12 passed in 148.52s", CI
fonts (fonts-ci3.conf) "12 passed in 173.99s". Must-hold (one at a time): record_2_2 22; deck_exports 30; deck_studio 13; restore_api 15;
deck_layout 23; web deck_page 19; lodestar_server 197; lodestar deck_browser 13; the 3 files in ONE process "23 passed in 143.99s". NOT re-run by me
(src unchanged, builder's lines are testimony): web/lodestar page_space_browser, web deck_browser, progress_browser/page, painters_render.
GATE: ruff "All checks passed!"; format "2157 files already formatted"; bandit exit 0; browser_resolver "5 passed"; `.chromium.launch(`
of the 3 files only in tests/web/test_onepager_deck_render.py; no playwright text in the other two.
BUILD items: A1 A2(+annex) A3 B1 C1 C2 C3(option B, R-56/#756/ADR-0565 named, no xfail) C4 (117 decks, 254 slides, inside budget) —
all built; R-58 1-7 met (6: both font sets green here).
LENS B: builder's mutants re-run in MY copies, each red by name: MA1 A1[t,c]; MA2 A2[t,c]; MA3 A3[pptx,pdf]; MB1, MB2 B1 x3; MC1 C1[t,c];
MC2 C2 lodestar x4; MC3 C2 x8; MC4b C4. My own: V1 SURVIVES (D1); V2 (no-slide print given strips by the code's own zone path) — C3
stays green, state source None at no slide: refutes my worry that C3 blocks a strips fix; V3 SURVIVES (backlog 1).
DEFECTS: see the defects field (D1 PRODUCT-class LAW 1 guard survivor; D2 TEETH on a LAW 1 guard; D3 TEXT on a LAW 1 pin).
BACKLOG: (1) C2's POLARIS² half judges only inside-bar texts (pps._INSIDE_INK: op-label-in / op-date-in); V3 (sf-themes.css: every other
slide text at fill-opacity .06 — 136 of 152 texts) -> C2[polaris-console] "1 passed"; the module / C2 docstrings say every text reaches
4.5:1. Fix: narrow the words (5 min) or add an every-text POLARIS² sweep (~1 h). Not LAW 1 / NUMBERS.
NUMBERS (stage E): t-006 K2 [36,33], c-068 K3 [35,30,32] (A1/B1/C1 green at H6); B1 schedule K3 [41,41,39]; A2 K3 + annex 4; C4 49+68
decks, 254 slides. LAW 1 (stage E): A2, B1, C1, C3 as built + D1/D2 once fixed.
UNVERIFIED: Chrome 159 / CI; POLARIS²'s UNCLASSIFIED sheets held by Pj's F8 (not re-run under a mutant by me).
Memory: index read; no note bore on this verify.
D1 PRODUCT (class: a LAW 1 guard survivor, ADR-0564 — the product at H6 is RIGHT): C1 prints a CUI session only. Mutant V1
  (lodestar_studio.js paintMarks writes "Controlled Unclassified Information • CUI" whatever S.marking) -> `-k "both_programs_paint or
  no_slide"` "3 passed, 9 deselected"; probe l1.py on V1: "timeline-UNCL L sheet 1..3 … ['Controlled Unclassified Information • CUI']"
  (pristine: 'Unclassified • no CUI controls asserted'); grep: no test that reads .ls-print-mark sets an UNCLASSIFIED session.
  FIX: C1 gains an UNCLASSIFIED case (LODESTAR by its /marking form or LodestarState.unclassified; POLARIS² ai_config classification
  UNCLASSIFIED): every sheet's two strips == lodestar_shell.marking(True)[1] / chrome._cui_marking(st)[1]; V1 red by name.
D2 TEETH on a LAW 1 guard: A2's SPELLINGS cannot see the sentinel in a pptx ALT TEXT record (pptx._attr(json.dumps(..)) spells it
  `S1&lt;b&gt;&amp;\&quot;'`). probes/alt.py: the twin's LODESTAR pptx with its drawn <a:t> runs blanked still holds 8 alt-text
  sentinels -> A._found [] (the twin finds it only through the drawn runs). FIX: add that spelling; the twin asserts it is found in the
  alt text alone (drawn runs blanked first).
D3 TEXT on a LAW 1 pin: C3's docstring says the no-slide sheet carries "no task, swimlane, file name or date of the list"; `words`
  holds names, lanes and the file name only — no date is checked. FIX: add the list's dates as the slide writes them, or drop "date".
