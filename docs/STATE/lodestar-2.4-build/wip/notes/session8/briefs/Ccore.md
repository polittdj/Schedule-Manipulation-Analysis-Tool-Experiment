# Brief C-CORE — the studio's controls a TEST BUILD needs: choose a schedule's fields, choose the driving-slack target

Read $B/COMMON-S8.md first (B=/tmp/claude-0/s/422178489013/scratchpad/build). Your id: `Ccore`. Notes: $B/notes/Ccore.md. Scratch: $B/scratch/Ccore/.
YOUR CHECKOUT: $B/wt/Ccore, detached at 0ffe6a52 (= dbf823d4 + two documents-only commits; stage B is in; `main` @ c04193ae merged; the archive current; the
system Python is re-installed: fastapi 0.141.1). Edit only there.

WHY A CUT: the operator's weekly allowance is nearly spent. The full stage-C plan (docs/STATE/lodestar-2.4-build/wip/notes/session7/plan/STAGE-C-PLAN.md: fifteen
sub-stages, its briefs under docs/STATE/lodestar-2.4-build/wip/notes/session7/plan/briefs/, its revision docs/STATE/lodestar-2.4-build/wip/notes/session7/plan/REVISION-C.md) waits for the reset. You build ONLY what lets
the operator use a native .mpp end to end on their own laptop. Read: CONTRACT.md (the operator's ask, rulings 15, 17,
G35, G39, G49, G51, D5, and R-L1 after G51), STAGE-RULES.md, the plan's sections 0, 2.1, 2.2, 2.4, 2.5, 2.6 and the
briefs C-COMMON.md, C1a.md, C2a.md, C2b.md, C5a.md, C5b.md, C6.md, and the map
docs/STATE/lodestar-2.4-build/wip/notes/session7/maps/C-M1.md (what exists, the pins, the checkbox trap). The briefs
are the DETAILED design, attacked and revised: build to them for what this cut keeps. Where this cut and a brief
differ, THIS CUT WINS; what the cut leaves out you leave out and LIST in your return.

IN (each a plain working HTML form — it must work with scripting off; with scripting on it may simply navigate):
1. **The pair's gate (C2a):** no comparison is drawn while a schedule waits for its fields (today a half-mapped pair
   draws "0 slipped … 9 removed"); the page says what to choose instead. One kind-to-sentence function for the slack
   refusals; the card's and the section's FACTS as pure functions.
2. **The doors (C1a, only what the forms need):** form routes for `mapping`, `target` and `slack` beside their
   `/api/…` twins, each landing back on its slide; `mapping` KEEPS what a body does not name (C2b's rule), so a form
   that sends one field cannot empty the others; only `action=clear` clears a target; OFF is always accepted;
   Unique ID, Name, Start and Finish are refused as extras (B9's item 3).
3. **The schedule card (C5a + the plain part of C5b), per schedule slot, on both slides:** the swimlane select
   (Text1-Text30, alias first), the include-flag select (Flag1-Flag20), "add a field" (the standard fields the file
   carries, then its custom fields; at most six; each chosen field removable), ONE counts line (flagged, drawn, left
   out), the left-out tasks BY NAME with their reason — page only, never in an export, a print or the record (G35;
   G51's words for task 0: "Unique ID 0 — the project summary task") —, and what a schedule that is not held shows
   ("needs the file again"). Switches and choices are SELECTS or SUBMIT BUTTONS, never a checkbox with a hidden "off".
4. **The driving-slack section on Compare (C6):** a TYPED target Unique ID (the page then names that one task: R-L1
   (2); NO list of the schedule's tasks anywhere), clear, "show driving slack" and "show the change from PRIOR" each
   with its own ON and OFF; why nothing shows (the refusal kinds, in sentences).
5. **Ruling 15:** an option the loaded files cannot support is HIDDEN and ONE plain line stands in its place, saying
   what loading a .mpp would add; OFF and clear stay offered wherever a document still holds the state (G39).
6. Every new sentence about a schedule goes through B11's `words()` helper: tests/lodestar/test_lodestar_schedule_words.py
   stays green (extend its typed table for the functions you add).
OUT (do not build; list as left): the script's enhancements (C1b), the instruments (C0) beyond what your own tests
need, the page hygiene (C1c), ruling 16 — the delta basis — in every form (C3, C4, C7, C8, C9), "use the PRIOR
schedule's fields", the whole-page census (C10), any layout or painter change (stage D2: the slide does not yet draw
percent shading, extras or slack runs — the tables and exports carry them).

RED BEFORE GREEN, by named tests in a NEW tests/lodestar/test_lodestar_studio_schedule_controls.py (and the existing
files where a pin moves BY NAME — C-M1 says only `test_mutation_a_studio_that_lets_forms_post_navigates` must): each
form posted as a browser with scripting off would post it (urlencoded, the server's own parser) on a LIVE server:
mapping one field keeps the others; an extra added and removed; a seventh refused; a target set by typing, named on
the page and in NO export when it is not drawn (a sentinel name); cleared; each switch ON then OFF; a mixed pair
hides the section and shows its line, and still offers clear; an Excel-only session shows no card and no new line
in its exports (tests/reports/test_record_2_2.py is the tripwire: an Excel list's world does not move); the gate; the
left-out names on the page and in no export or print (sentinels); every action undoable and named in the session log.
At most 3 mutants. Render the card and the section once in the four views (the render-verify skill; look at Dark and
one more) with a mapped pair from tests/fixtures, and once with scripting off.
GATE: your new file + tests/lodestar/test_lodestar_schedule_words.py + tests/lodestar/test_lodestar_studio_api.py +
tests/lodestar/test_lodestar_server.py + tests/lodestar/test_lodestar_surface_uid.py + tests/reports/test_record_2_2.py +
tests/reports/test_deck_fallback_schedule.py + tests/reports/test_onepager_date_runs.py + tests/web/test_onepager_page.py
+ tests/web/test_onepager_surface_uid.py, one pytest at a time; whole-tree ruff check / ruff format --check; mypy
src/; bandit -q -r src; node --check if you touch the script; the changed archive members executed under the real
Python 3.10. You MAY rebuild the archive inside your worktree; say "REBUILD NEEDED".
RETURN (under 300 words): status; per IN item the red line, the green line and the test names; pins moved (old ->
new); files changed; test files for the lead's gate; what you left OUT or could not do; UNVERIFIED; findings.
