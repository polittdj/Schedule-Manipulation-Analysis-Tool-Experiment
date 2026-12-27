# Brief F — the FIXER of the whole-page findings (group G5): six small product fixes that Z's census found, the lead's rulings on the rest, and three tests Z could not write

B=/tmp/claude-0/s/422178489013/scratchpad/build. Read $B/COMMON-S8.md first, then THIS brief whole, then — in $B/plan8/briefs/Z.md —
the sections "Common to every brief of the rest of stage C", "The lead's rulings" and the three "GROUP n AS THE LEAD CARRIED IT IN"
blocks (they are part of this brief: the tree's shape, the hooks' names, the words census, what an Excel list's world is). Then
$B/plan8/LEAD-RULINGS-8.md. Your id: `F`. Notes: $B/notes/F.md (keep them current as you go). Scratch: $B/scratch/F/.

## Checkout
$B/wt/F — a git worktree detached at `254ea1f9` (groups 1, 2, 3 AND Z's three test files). Edit ONLY there. Every python command:
`cd $B/wt/F || exit 1; PYTHONPATH=$PWD/src python ...`. Never git add / commit / stash / checkout / reset. Never rebuild the archive
(`lodestar/LODESTAR.pyz`): say "REBUILD NEEDED" — the lead rebuilds once. So `tests/lodestar/test_lodestar_pyz.py`'s byte-identity
tests and what reads the archive are RED in your worktree after your first source edit: expected, name them, do not chase them.

## Where the findings come from (TESTIMONY until you run it)
Z's notes $B/notes/Z-a.md, Z-b.md, Z-verify.md, Z-fix.md; reproducers $B/scratch/Z-a/zf_*.py and $B/scratch/Z-b/zf_*.py, q8.py (run each
as `cd $B/wt/F && PYTHONPATH=$PWD/src python <script>` BEFORE you fix: that printed line is your RED). The lead's own mutant (below, F7).

## You OWN
- `src/schedule_forensics/web/lodestar_studio.py`, `src/schedule_forensics/web/static/lodestar_studio.css`
- `src/schedule_forensics/reports/onepager.py` — `size_notes` and the slide's subtitle ONLY (F2)
- `tests/lodestar/schedule_page.py`, `tests/lodestar/test_lodestar_schedule_page.py`, `tests/lodestar/test_lodestar_schedule_page_browser.py`
- `tests/lodestar/test_lodestar_page_hygiene.py`, `tests/lodestar/test_lodestar_page_hygiene_browser.py`
- for the PINS your words move, and nothing else in them: `tests/lodestar/test_lodestar_schedule_card.py`,
  `tests/lodestar/test_lodestar_studio_schedule_controls.py`, `tests/lodestar/test_lodestar_schedule_words.py`, and any OTHER test
  file a sentence you changed is pinned in (name each in your return, with the line you moved and why).
NOT yours: `web/lodestar_actions.py`, `web/onepager.py`, `web/onepager_actions.py`, `reports/onepager_compare.py`, the script
(`static/lodestar_studio.js`), `server.py`, the README, the version.

## IN — eight items. Each: reproduce (RED), write or change the test so it is red on the unchanged worktree, fix, see it green.
**F1 (ZF-01, gap).** `lodestar_studio.py`, the driving-slack section (find it by `"The change is not shown: PRIOR counts"`). Today that
one plain line shows only while the change switch is OFF (`elif can_show and not same_day and not change`). A pair that reaches two
day lengths AFTER the change was turned ON (state `c-two-days-after-change`) reads "Change from PRIOR: shown" and no line — yet no
change is computed across two day lengths (G35). FIX: the line shows whenever the pair holds a target and counts two day lengths,
the switch ON or OFF. While ON, its words must be TRUE of that state: `The change is not computed: PRIOR counts an 8-hour day and
CURRENT a 10-hour day. Hide it, or load schedules that count the same day.` (keep `_day_hours`; while OFF the sentence stays
byte-for-byte as it is). The Hide button stays (the way out). TEST: Z's census row `two-days-change-on` / `change-on` becomes
`("L", "0x")` — a line AND no control — and the census asserts the line's words in that state. Red first on the unchanged worktree.

**F2 (ZF-02 and the lead's P2V-6, gap) — WORDS ONLY, NO NUMBER MOVES.** `reports/onepager.py::size_notes`: a schedule document says
"…and 115 are drawn, in 115 rows across 1 swimlanes". FIX, for a SCHEDULE document only (`said.schedule`; find how the function
already tells): the count words agree with their number — "1 swimlane" / "2 swimlanes", "1 row" / "2 rows" — in EVERY sentence of
`size_notes` a schedule can say (the left-off sentence, "Dense …", "Extremely dense …"). Same rule for the slide's subtitle (find
`f"{len(doc.items)} items · {layout_lanes} swimlanes · "`): for a schedule document "1 swimlane", "1 milestone", "1 activity",
"1 item" when the count is one. **An Excel list's and a mixed pair's bytes do NOT move** — not one character (that world is pinned:
`tests/reports/test_record_2_2.py` and the eleven non-browser `tests/web/test_onepager_*.py` are your tripwires; if the subtitle's
function cannot tell a schedule from a list without a new argument, add a keyword whose DEFAULT keeps today's bytes for every
existing caller). TEST: in `test_lodestar_schedule_page.py`, on state `t-crowded` (one swimlane): the page's size sentence and the
exported slide's subtitle say "1 swimlane" and never "1 swimlanes"; an Excel list with one swimlane still says exactly what it says
today (pin its sentence as it is — that is the control). Red first.
OUT of F2, do NOT touch: the page's takeaway headline (`web/onepager.py`, "… swimlanes, … milestones and … activities on one slide")
— Z's ZF-09 says it counts 400 activities "on one slide" while 285 are left off. That is a NUMBER on the page: it waits for the
lead's own model (stage E). Do not change it, its words included.

**F3 (ZF-05, gap).** `lodestar_studio.py::_empty`: the three buttons marked `data-ls-pick` ("Choose a file", "Choose the PRIOR
list", "Choose the CURRENT list") do nothing with scripting off (visible, no file chooser, no navigation). FIRST establish, in a
browser with scripting off, how a file IS chosen on an empty page and on a waiting page today (a real `<input type=file>` in a form
with a submit button?). If there is such a way: mark the three buttons `data-ls-jsonly` (the page's convention; the rule
`.no-js .ls-js-only,.no-js [data-ls-jsonly]{display:none!important}` hides them) and prove the plain way is visible and works with
scripting off (upload the fixture, land on the slide). If there is NO such way, do not hide the only door: make the plain way
visible with scripting off (hidden with it on), by the same convention, and say so. TEST: add an EMPTY Timeline and an EMPTY Compare
state to the `_DEAD` sweep of `tests/lodestar/test_lodestar_page_hygiene_browser.py` (red first: it names the three buttons); in
`test_lodestar_schedule_page.py` drop the two `data-ls-pick` let-throughs (the walk's `dead` list and its comment).

**F4 (ZF-10, note → fix).** With scripting off the slide frame (`#lsSlide`) is an empty box and no line says why (an Excel list too:
this is 2.4.0's page as a whole). FIX: ONE plain line inside or directly under the frame, shown only with scripting off (the
`.no-js` convention — `<html class=no-js>` is removed by the script; no `<noscript>` unless the convention cannot do it), hidden
from print. Words — make them TRUE by running it: `The slide is drawn by this page's script, and scripting is off. The downloads
below are complete without it.` Prove the second sentence in a browser with scripting off (a download link is pressed and a
PowerPoint arrives); if it is not true of some download, say which and word the line so it is true. The line names no file, no
field, no task. TEST (hygiene browser file): scripting off → the line is visible on a Timeline slide and a Compare slide, for a
schedule AND for an Excel list, in each of the four views with a contrast of at least 4.5:1; scripting on → not visible; print →
not shown. Red first.

**F5 (the lead's ZW-1).** `lodestar_studio.py`: `f"Driving slack needs a .mpp in both slots — {holds}."`. An MS Project XML pair
takes a target too (Z's verifier printed it), so ".mpp" is narrower than the truth. FIX: `Driving slack needs a schedule in both
slots — {holds}.` (the action's refusal already says "a schedule in both slots"). Move the two pins by name:
`tests/lodestar/test_lodestar_schedule_card.py` (line ~534) and `tests/lodestar/test_lodestar_studio_schedule_controls.py`
(`MIXED_LINE`), and any other the grep `needs a .mpp` finds under tests/. Check `SCHEDULE_HELP` and every other line of the page
for the same narrowing (".mpp" said where an XML schedule works too): list what you find; change only lines that are FALSE of an
XML schedule, and say each.

**F6 (ZV-4, gap) — the lead's bound.** Add `::test_an_answer_for_the_largest_pair_stays_within_its_bound` to
`test_lodestar_schedule_page.py` from the draft $B/scratch/Z-fix/t/test_weight_draft.py (read its notes $B/notes/Z-fix.md), with the
bounds as CONSTANTS in the file (no environment variable): `WEIGHT_BYTES = 2_000_000` (measured 1,363,357), `WEIGHT_SWAP_S = 5.0`
(measured 0.05–0.07 s: the bound is there to catch a blow-up, not to time the machine), and at most 100 left-out names per card —
100 written in the test, never read from the product. See it red three ways in a scratch copy (bytes bound lowered; swap bound
lowered; the product's cap raised) and green on the tree.

**F7 (the lead's ZL-1, LAW 1 — the lead's model checks this).** Z's walk (`::test_every_control_of_every_state_does_its_job_or_says_why`)
presses every control of every state but never READS what the press said. The lead's mutant — in `web/lodestar_actions.py::_kind`,
`parts += [f"a field added: {key}" for key in added] + ["a field removed"] * len(removed)` (a field's KEY in the log label) — leaves
Z's 505 tests GREEN ("505 passed"); only group 1's per-action test names it. ADD to the walk (or beside it, over the same 31
states): after EVERY press, whatever its answer, the new log label (if a step was made), the one-shot sentence / toast, the 303's
`Location`, and every header of the reply carry NONE of: a field's key, label or alias of the fixtures (every one the fixture file
defines — build the list from the helper's own constants, not from the product), a task's name (`TASK_NAMES`), a file's property or
Notes. Then PROVE it: in a scratch copy, the lead's mutant above → red by name; a second mutant that puts the chosen swimlane
field's ALIAS into the toast of the mapping action → red by name; a third that puts the target task's NAME into the target toast
→ red by name (if the tree ALREADY says a target's name in a toast, stop and report it as a finding with the printed line — do not
"fix" the test to allow it without saying so). If a legitimate sentence trips the check (a count, a slot's name), narrow the check
by an explicit, commented allow-list — never by loosening the pattern.

**F8 (the lead's ruling on ZF-03).** The tree's behaviour STANDS: a switch is a setting of the documents, set "with or without a
target" (`_slack`'s docstring, a decision of stage C's core; D5's backstop is for what a loaded FILE cannot support, and a missing
target is not a file's limit). The page hides "Show" with one line; a hand-made POST that turns a switch ON with no target is
accepted, is one undoable step, and paints nothing until a target is set. So: in `PAIR_TABLE` type the action's answer `"+"` on
rows `held-none` and `notheld-none`, options `show-on` and `change-on`; DELETE `ANSWERED_OTHERWISE` and its use; reword the comment
to this ruling. The census must still go red if that POST starts to be refused or starts to make two steps (show it with a mutant).

## Rulings on the rest (NOT yours to change; keep the tests as Z typed them)
ZF-04 (a restored or let-go Timeline schedule has no "driving slack is on the Compare page" line): stands as the tree has it — the
card's one line asks for the file again. ZF-06 (Swap / Clear on an empty pair says so and makes no step): stands — 2.4.0's world.
ZF-08 (no ring on a date box's 4th Tab stop): the browser's own inner control; recorded for the README. ZF-09: OUT (above).

## Red first — by name, each seen red on the unchanged worktree (`254ea1f9`) or under its named mutant
F1 the census row + the line's words; F2 the two `t-crowded` assertions (and the Excel control GREEN before and after); F3 the
`_DEAD` sweep on the two empty states; F4 the no-script line's test; F5 the two moved pins (red after the source change, before the
pin moves — say so); F6 three reds; F7 three mutants; F8 one mutant.

## Gate (ONE heavy process at a time; named files; `-q -p no:cacheprovider`; you are alone on 4 cores)
1. Every file you own or touched, one pytest each.
2. Must hold (you do not own them — if one goes red BECAUSE of your change, do not edit it unless it is a PIN of a sentence you
   changed: then move that pin and name it): `tests/reports/test_record_2_2.py`, `tests/reports/test_onepager_schedule_tables.py`,
   `tests/lodestar/test_lodestar_schedule_actions.py`, `tests/lodestar/test_lodestar_studio_browser.py`,
   `tests/lodestar/test_lodestar_studio.py` (if it exists), the eleven non-browser product files:
   `ls tests/web/test_onepager_*.py | grep -v browser | xargs python -u -m pytest -q -p no:cacheprovider` ("218 passed" today).
3. ONCE, at the end: `LODESTAR_PYTHON310=/root/.local/share/uv/python/cpython-3.10-linux-x86_64-gnu/bin/python3.10 python -u -m
   pytest tests/reports tests/lodestar tests/web/test_monolith_split_contract.py -k "not pdfdetach" -q -p no:cacheprovider` (about
   25 minutes; in the background, read its last lines). Reds that are ONLY the archive's lockstep (the `.pyz` no longer matches
   `src/`) are expected: list them by name and show each fails on "REBUILD NEEDED" grounds, nothing else.
4. `ruff check .` and `ruff format --check .` (whole tree), `python -m mypy src/`, `bandit -q -r src`,
   `node --check src/schedule_forensics/web/static/*.js`. The changed source must run on Python 3.10 (no 3.11-only syntax).
5. Renders to save under $B/scratch/F/shots/ AND LOOK AT: the Compare page in `c-two-days-after-change` (F1), the Timeline in
   `t-crowded` (F2), an empty Timeline and an empty Compare with scripting off (F3), a slide page with scripting off in the dark
   and the light view (F4). Launch the browser as the suite does: `sys.path.insert(0, "tests")`,
   `from web.browser_chrome import chrome_kwargs`, `pw.chromium.launch(**chrome_kwargs())`.

## Return (under 350 words)
STATUS; per item F1–F8: DONE / PARTLY / NOT, its test by name, its RED line and its GREEN line; every pin you moved (file, the old
and the new words); every file you touched; the gate's lines; what you found that you did not fix (new findings `FF-nn`, each with
its reproducer and printed line); what is UNVERIFIED; "REBUILD NEEDED".
