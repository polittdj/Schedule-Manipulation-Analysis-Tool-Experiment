# Stage C — common to every C brief. Read $B/COMMON-S7.md FIRST, then this, then your brief.

B = `/tmp/claude-0/s/145695053445/scratchpad/build`. Your id is your brief's (`C0` … `C10`).
- YOUR WORKTREE: `$B/wt/<id>` — the lead makes it, detached at the head it names (B11 and B10fix IN; C3 alone may start without B11).
  Edit ONLY there, ONLY the files your brief says you OWN. A file you do not own that you find you must touch: STOP, say so in your return.
- Notes `$B/notes/<id>.md` (as you go: done / each red-green pair with its command and summary line / in progress / the exact next step /
  UNVERIFIED). Scratch `$B/scratch/<id>/` (mutant copies, probes, screenshots).
- READ: `$B/plan/CONTRACT-with-S7-amendments.md` — the operator's ask, rulings 1-18, and the flags your brief names (the operator's words are
  the authority); `docs/STATE/lodestar-2.4-build/STAGE-RULES.md`; `$B/plan/STAGE-C-PLAN.md` sections 0, 2 and 3 and your row of section 1;
  the map sections your brief names (`$B/maps/C-M1.md` … `C-M4.md`). All of it is TESTIMONY: the tree is the truth.
- FIRST STEP, before any edit (QC-3): find every anchor your brief names BY NAME in your worktree (B11 rewrote several functions after the
  maps were written — a line number in a map is stale); write down the assumptions your part rests on; attack each with an executed check
  on the unchanged worktree; record what fell in your notes. A premise that falls changes your plan — say so, do not build on it.

## Rules stage C builds under (each is pinned by a test once C0 / C5 land it)
1. NO CHECKBOX. An on / off control is ONE submit button carrying ONE field, the state said in words beside it, or a `<select>`. No form
   carries two successful controls of one name (the server keeps the FIRST of a repeated field, the script the LAST).
2. Every form that posts to `mapping` carries the WHOLE mapping — `slot`, `lane`, `include`, every kept extra as `extra1…N`, and any other
   key `FieldMapping` holds — as hidden inputs from ONE helper. A form that sends one field empties the rest (executed).
3. A card is a SIBLING of its slot's upload form, never inside it (a `<form>` in a `<form>` is dropped by the browser: executed).
4. With scripting off the slide is not painted and the DATA drawer cannot open: what a control needs read is server-rendered in the rail.
5. A text box: `autocomplete=off spellcheck=false`. A select or a text box: a `<label for=…>`. A new line or card: a CLASS OF ITS OWN
   (`ls-plain`, `ls-card`, …) — never `ls-slot-info` / `ls-file-sub` (15 tests expect one per slot). Colours from the tokens only; an
   icon only from `web/lodestar_icons.py`'s sprite (an unknown name is a 500 page). No nested `<aside>` / `<main>`. No option VALUE of
   16 hex digits.
6. LAW 1: a log label, a toast and a sentence that leaves carry the action, the slot and at most a Unique ID — never a field's alias, a
   task's name or a value. PAGE-ONLY (never in an export, the record or a log label): a left-out task's name (G35), the name of a target
   that is not drawn (G49), a field's label in a picker. NEVER on any surface: a standing list of the schedule's tasks; the schedule's
   Title, Author and the like (G35, G51); `task.name` (the reader's made-up "Task N").
7. LAW 2: a number shown equals its reference, or is REFUSED BY NAME; a missing value is an em dash on the page and an EMPTY cell in
   Excel — never 0, never a guess.
8. No new key of `/api/state`, no growth of its `loaded` object, no new session attribute: what you add lives in a DOCUMENT.
9. Every sentence about a schedule passes B11's census (`tests/lodestar/test_lodestar_schedule_words.py`, when the tree has it: no "row
   N", "column X", "the sheet", "status column"); a new sentence function is typed in its table.

## The gate (your brief adds its named test files)
`python -m ruff check <files you touched>` and `ruff format --check` on them; `python -m mypy src/`; `bandit -q -r src/schedule_forensics`
(only a non-zero exit is a failure); `node --check <file>` for each `.js` you touched, one per call. ONE pytest process at a time:
`cd $B/wt/<id> || exit 1; PYTHONPATH=$B/wt/<id>/src python -u -m pytest <files> -q -p no:cacheprovider` — read the summary line.
THE TRIPWIRES, whenever your brief names them: `tests/reports/test_record_2_2.py` (an Excel list's eight carriers and six exports: it
never moves — red means STOP), `tests/reports/test_onepager_date_runs.py`, `tests/reports/test_deck_fallback_schedule.py`,
`tests/lodestar/test_lodestar_schedule_words.py` (if present). Python 3.10: every archive member you touched is imported and exercised by
a std-lib probe under `/root/.local/share/uv/python/cpython-3.10-linux-x86_64-gnu/bin/python3.10`. You do NOT rebuild the archive in the
main tree; you MAY rebuild it inside your worktree by its absolute path to see the lockstep tests green, and you say "REBUILD NEEDED" all
the same. At most 3 mutants of your own, each in a scratch COPY, each red BY NAME; a verifier runs the campaign after you.

## Rendering (the sub-stages that change the page: C5, C6, C9, C10)
Each state your brief lists, in the four views (Dark, Bright, High contrast, Console), at 1440 × 900 and 1440 × 2000, with scripting on
and with `java_script_enabled=False`, saved under `$B/scratch/<id>/shots/`. LOOK at every image (the Read tool) and write in your notes
what you saw — a clipped label, a control below the fold, a line that reads twice, a view where a chip vanishes. Then C0's sweep
(`tests/lodestar/test_lodestar_schedule_page_browser.py`) over the same states: the measured half. A browser through
`tests/web/browser_chrome.chrome_kwargs()`, ONE at a time.

## Return (under 300 words, structured)
status; what was built (names); each red / green pair (command + summary line); pins moved (file::test, old → new, why); pins held
(the tripwires' summary lines); mutants; what was rendered and SEEN; files changed; "REBUILD NEEDED" (and the member count, if it moved);
gate lines; what fell in your QC-3; UNVERIFIED; findings for the lead.
