# Px-v1 RETURN — FIX-NEEDED (wt/Px untouched; 04:30Z, load 2.3; scratch/Px-v1/)
DEFECTS
1. `test_onepager_painters_render.py`, build: "8 failed, 38 passed"; HEAD copy "46 passed". Needs the lead's OWNS-CHANGE ruling.
2. SURVIVOR V10 (Compare deck `carrying=… and k == 0`). It passes the new file and fallback ("45 passed"), five others ("170 passed") and words ("111 passed"). Witness `probes/v10.py`: a stripped cap-pair restores "(45, 45)", not "(130, 130)". R-25 (3) for Compare has no test.
3. SURVIVOR V3 (`cross_slide_notes` without the ON_SLIDE_REASON filter), LAW 1. `probes/v3.py`: an out-of-window link end, and the mutant's `notesSlide1` names the undrawn task. No test.
4. SURVIVOR V8 (`_compare_facts` page 1 only): the c3-ssi pptx bytes differ. No test.
5. SURVIVOR V5 (`_deck_notes` all notes): the t3/c3-ssi workbooks differ. No test.

RAN: new file build "18 passed", HEAD "11 failed, 7 passed" (the same 11). Re-pins red on HEAD by name; deck_fallback red by V7 (3). record_2_2 "22 passed". 45 name/must-hold files one at a time: green except #1. Worktree: server "197 passed"; guards+installer "1 failed, 564 passed" (wheel); pyz 2 lockstep: REBUILD NEEDED. Gate clean (mypy "195", bandit 0).
MUTANTS, red by name: V1, V9 parts_in_order; V2c written_bare; V4 marking_pdf; V6 workbook; V7 fallback. V2 EQUIVALENT.

LENS A (stage E):
- F3 HEAD vs build, 594 K=1 cases + LTF pair: 0 unequal. The 5 floor cases differ.
- All 164 K≥2 cases clean: parts/sldIds/rIds/Overrides/`<Slides>K`; notes only on cross-link slides, 2 per link; /Count = K + annex; 1 attachment; marking+source on every page; items once, bare lane; settings on slide 1 only; no sentinel.
- Restore by record: deck_json equal ×4. From alt text: Excel equal; schedule K 4→1 and 7→3 (extras lost).
- R-21 OK both ways. 2.2.2/2.4.0 restore 130 items; schedule decks are refused ("format 4"). LibreOffice 3/4/7.

LOOSENED: census 30→5, by name. UNVERIFIED: PowerPoint, browsers.
