# Stage C — common to every C brief (REVISED after the plan's attack). Read $B/COMMON-S7.md FIRST, then this, then your brief.

B = `/tmp/claude-0/s/145695053445/scratchpad/build`. Your id is your brief's: `C0`, `C1a`, `C1b`, `C1c`, `C2a`, `C2b`, `C3`, `C4`, `C5a`,
`C5b`, `C6`, `C7`, `C8`, `C9`, `C10`. (`C1.md`, `C2.md` and `C5.md` are pointers: those sub-stages were cut in the attack.)
- YOUR WORKTREE: `$B/wt/<id>` — the lead makes it, detached at the head it names (B11, B10fix, B11fix and B7bfix IN; C3 alone may start
  without them). C2b works in C2a's worktree, after it. Edit ONLY there, ONLY the files your brief says you OWN. A file you do not own
  that you find you must touch: STOP, say so in your return.
- Notes `$B/notes/<id>.md` (as you go: done / each red-green pair with its command and summary line / in progress / the exact next step /
  UNVERIFIED). Scratch `$B/scratch/<id>/` (mutant copies, probes, screenshots).
- READ: `$B/plan/CONTRACT-with-S7-amendments.md` — the operator's ask, rulings 1-18, and the flags your brief names (the operator's words are
  the authority); `docs/STATE/lodestar-2.4-build/STAGE-RULES.md`; `$B/plan/STAGE-C-PLAN.md` sections 0, 2 and 3 and your row of section 1;
  `$B/plan/REVISION-C.md` — the rows your brief cites as "(SKCn-nn)": each names the probe that showed the defect you are building
  against (`$B/scratch/skc-law1/`, `skc-law2/`, `skc-arch/`); the map sections your brief names (`$B/maps/C-M1.md` … `C-M4.md`).
  All of it is TESTIMONY: the tree is the truth.
- FIRST STEP, before any edit (QC-3): find every anchor your brief names BY NAME in your worktree (B11 and B11fix rewrote several
  functions after the maps were written — a line number in a map or an attack is stale); write down the assumptions your part rests on;
  attack each with an executed check on the unchanged worktree; record what fell in your notes. A premise that falls changes your plan —
  say so, do not build on it.

## Rules stage C builds under (each is pinned by a test once C0 / C1c / C5a land it)
1. NO CHECKBOX. A one-button control (a switch, a chip's remove, a clear) is a form whose field(s) are HIDDEN inputs and whose ONE submit
   button carries NO name and an accessible name that says what it acts on ("Hide driving slack", "Remove Phase (Text2)"): it must not
   ride on the script's `ev.submitter`, and no two buttons of a card may read alike. No form carries two successful controls of one name
   (the FORM door keeps the first of a repeated field; the JSON door refuses a repeated key by name once C1a lands). No control uses the
   `form=` attribute (C0's reader walks the tree).
2. A form that posts to `mapping` sends `slot` and ONLY the field its control changes: the action KEEPS what a body does not name
   (C2b's A8; plan L13). One extra is added with `add=<key>` and removed with `remove=<key>`. The one form that sends a whole mapping on
   purpose is "Use the PRIOR schedule's fields". NEVER a hidden copy of a field beside the control of the same name.
3. A card is a SIBLING of its slot's upload form, never inside it (a `<form>` in a `<form>` is dropped by the browser), and carries
   `data-ls-drop=<slot>` (a file dropped on it lands in its slot: C1b).
4. With scripting off there is ONE view (Dark) and the slide is not painted; the TABLES are shown (C1c); a control that needs the script
   carries `data-ls-jsonly` and is not shown. What a control needs read is server-rendered in the rail.
5. A text box: `autocomplete=off spellcheck=false writingsuggestions=false`. A select or a text box: a `<label for=…>`. EVERY control you
   add: a stable `id` (a chip's by slot and field key, never by position) and, where the control is gone after its own press (a chip's
   remove, "Clear the target"), `data-ls-focus-next="<the id focus goes to>"`. EVERY attribute that carries a key, a label or a name is
   QUOTED and escaped WITH quotes (`html.escape(…, quote=True)` — a field key holds spaces and `%`: `value=std:Actual Finish` parses
   short). Every sink you add is TESTED with C0's five-mark text (`Area & "Team" <b>'s`) — from the file and, where the text can also
   come from a RESTORED record (an extra's label, the basis's label, a drawn target's name), from a record edited to carry it: no
   element and no attribute may be made by the data. Classes of their OWN: `ls-plain` (a plain line), `ls-sched` (the card), `ls-field-chip` (a chip) — `ls-card`, `ls-chip`,
   `ls-slot-info` and `ls-file-sub` are TAKEN. No new class declares `visibility` (the print rule hides the rail by it). Hooks: every
   control carries `data-ls-option` (one of `lane include add remove basis target-set target-clear show-on show-off change-on change-off
   take-fields`), every plain line `data-ls-stands-for="<the options it stands for>"`. Colours from the tokens only; an icon only from
   `web/lodestar_icons.py`'s sprite (an unknown name is a 500 page). No nested `<aside>` / `<main>`. No option VALUE of 16 hex digits.
6. LAW 1: a log label, a toast and a sentence that leaves carry the action, the slot and at most a Unique ID — never a field's alias, a
   task's name or a value. PAGE-ONLY (never in an export, the record, a log label or a PRINT): a left-out task's name (G35), the name of
   a target that is not drawn (G49), a field's label in a picker. NEVER on any surface: a standing list of the schedule's tasks; the
   schedule's Title, Subject, Author, Company, Manager, Category, Keywords, Comments and the project Name (G35, G51); a task's Notes;
   `task.name` (the reader's made-up "Task N").
7. LAW 2: a number shown equals its reference, or is REFUSED BY NAME; a missing value is an em dash on the page and an EMPTY cell in
   Excel — never 0, never a guess. An oracle is never a value this program computed.
8. No new key of `/api/state`, no growth of its `loaded` object, no new session attribute: what you add lives in a DOCUMENT.
9. Every sentence about a schedule passes B11's census (`tests/lodestar/test_lodestar_schedule_words.py`: no "row N", "column X", "the
   sheet", "status column", and — the lead's ruling on B11's V3 — a schedule is not "a list" and has no "rows"). The census also reads
   your SOURCE: a function of a sentence module whose string literal holds "row", "column", "sheet", "skipped" or "usable" must be
   typed in its `TABLE`, or `test_every_function_that_carries_a_sheet_word_is_typed` is red. So WRITE WITHOUT THOSE WORDS — "tasks",
   "fields", "the tables", "blank" — in every line and sentence you add. Where a sentence about an EXCEL list truly needs one, type
   its function in that table (`excel: …`) and say so in your return: it is the ONE edit you may make in that file, and if two
   sub-stages of one group make one, the lead merges them.
10. HIDDEN is what turns an option ON or SETS it. What turns it OFF or CLEARS it is shown wherever a document still holds the state. Only
    `action=clear` clears a target. Until C2b is in, a test that clears one sends `target=` AND `action=clear` (right before and after).

## The gate (your brief adds its named test files)
`python -m ruff check <files you touched>` and `ruff format --check` on them; `python -m mypy src/`; `bandit -q -r src/schedule_forensics`
(only a non-zero exit is a failure); `node --check <file>` for each `.js` you touched, one per call. ONE pytest process at a time:
`cd $B/wt/<id> || exit 1; PYTHONPATH=$B/wt/<id>/src python -u -m pytest <files> -q -p no:cacheprovider` — read the summary line.
THE TRIPWIRES, whenever your brief names them: `tests/reports/test_record_2_2.py` (an Excel list's eight carriers and six exports: it
never moves — red means STOP), `tests/reports/test_onepager_date_runs.py`, `tests/reports/test_deck_fallback_schedule.py`,
`tests/lodestar/test_lodestar_schedule_words.py`. Python 3.10: every archive member you touched is imported and exercised by a std-lib
probe under `/root/.local/share/uv/python/cpython-3.10-linux-x86_64-gnu/bin/python3.10`. You do NOT rebuild the archive in the main
tree; you MAY rebuild it inside your worktree by its absolute path to see the lockstep tests green, and you say "REBUILD NEEDED" all the
same. At most 3 mutants of your own, each in a scratch COPY, each red BY NAME; a verifier runs the campaign after you. A claim that must
block a merge is tested in a module with NO browser (CI's `browser` job is not in `check`'s needs).

## Rendering (C1c, C5a, C5b, C6, C9, C10) — a BUDGET, not "everything"
With scripting OFF a page has ONE view (Dark), whatever view is saved: never render or sweep a no-script page "in four views".
SAVE under `$B/scratch/<id>/shots/`, for each state your brief lists: the four views (Dark, Bright, High contrast, Console) at
1440 × 900 with scripting on; Dark at 1440 × 2000 with scripting on (the whole rail); Dark at 1440 × 900 with
`java_script_enabled=False`; and, for your densest state alone, Dark at 1152 × 720 (the operator's laptop at 125 %).
LOOK (the Read tool) at NO MORE than 2 × (your states) + 4 pictures: each state once in Dark with scripting on and once with it off;
the three other views of your densest state; the 1152 × 720 picture. Write in your notes what you saw — a clipped label, a control
below the fold, a line that reads twice, a view where a chip vanishes, what must be scrolled for. Say the number you looked at.
Every saved picture is judged by C0's sweep (`tests/lodestar/test_lodestar_schedule_page_browser.py`: the measured half, which also
asserts the page IS in the view asked for) and by the VERIFIER, who starts with an empty context. A browser through
`tests/web/browser_chrome.chrome_kwargs()`, ONE at a time.

## Return (under 300 words, structured)
status; what was built (names); each red / green pair (command + summary line); pins moved (file::test, old → new, why); pins held
(the tripwires' summary lines); mutants; what was rendered, how many pictures you LOOKED at and what you saw; files changed; "REBUILD
NEEDED" (and the member count, if it moved); gate lines; what fell in your QC-3; UNVERIFIED; findings for the lead.
