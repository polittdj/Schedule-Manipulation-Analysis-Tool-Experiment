# Brief — stage C maps (READ-ONLY reconnaissance for LODESTAR 2.5 stage C: the studio). Four mappers, one file each.

Read $B/COMMON-S7.md first (B=/tmp/claude-0/s/145695053445/scratchpad/build). You edit NOTHING in any tree. Read and run
in the shared read-only worktree $B/wt/Cmaps (detached at the branch head 0fa9be0a; `PYTHONPATH=$B/wt/Cmaps/src`,
`PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`); probes live in $B/scratch/<your id>/. The CONTRACT to read is
$B/plan/CONTRACT-with-S7-amendments.md (the branch's file plus the lead's two edits of today: G34's reading; D5 amended
for rulings 15 and 16) — read ALL of it: the operator's ask and rulings 1-18 are the authority. Then
docs/STATE/lodestar-2.4-build/STAGE-RULES.md, NEXT-SESSION.md's "Session 6" section (items "Stage C (D5) owes",
"B9's open items"), and the notes under docs/STATE/lodestar-2.4-build/wip/notes/session6/ that bear on your map
(B9.md, B9-verify.md, B9fix.md, B8.md, B6.md, B4.md, G51.md, B10.md; session5/B2.md, B3.md).
Every document is testimony: the tree is the truth; a claim in your map carries file:line or a command you ran.
Write your map to $B/maps/<your id>.md AS YOU GO. Return under 300 words: the facts the planner must not get wrong,
the surprises, what is UNVERIFIED, and your recommendation where the brief asks for one.

## C-M1 — the studio AS BUILT
Every control the studio page has today, by form and by script: `web/lodestar_studio.py` (the page model and its
HTML), `web/lodestar_actions.py` (every action; which have NO control on the page yet — B9 added `mapping`, `target`,
`slack`), `web/lodestar_schedule.py`, `lodestar/server.py` (`_FORM_ROUTES`, how a form post is parsed — `_form()` keeps
the FIRST value of a repeated field —, how undo and the session log name an action), the statics
(`web/static/lodestar_studio.js`, the css, the tokens), the four views (Dark, Bright, High contrast, Console) and how
a view is chosen and rendered. What a schedule upload shows TODAY on each slide (render it: an unmapped schedule, a
mapped one, a two-schedule Compare, a mixed pair) — screenshots into your scratch, described in words in the map.
The tests that pin the page (tests/lodestar/*studio*, *_browser.py, tests/web/test_onepager_*): which pins a new
control would move, by name. The browser test infrastructure (how a page is rendered and measured here). The rule
"every control is a working form without scripting": how today's controls meet it, and the checkbox trap. A table:
control -> form route -> action -> undo label -> script enhancement -> test. List what stage C must ADD (D5): the
schedule card (swimlane field Text1-Text30 alias first, include flag Flag1-Flag20, "add a field" chips, counts,
left-out tasks by name incl. G51's words), the driving-slack section, the delta-basis picker (ruling 16).

## C-M2 — Law 1: the loopback surface (facts for the lead's ruling on the GET routes)
What can a process on the same machine that is NOT the analyst's browser read and do, on the released 2.4.0 archive
(`git show bb33bd23:lodestar/LODESTAR.pyz`, run under the real Python 3.10 in a scratch folder) and on this tree?
EXECUTE it: a header-less client (urllib, no Origin, no Sec-Fetch-Site), a client with a forged Host, with a wrong
Host; GET `/`, `/api/state`, every `/export/*`; every POST route (can it load, change, quit?). What the Host gate and
the CSRF gate (`web/security.py::_csrf_safe`, `lodestar/server.py::_same_origin`) stop and what they do not. Which
responses carry `Cache-Control` and what it says (does a page with task names reach the browser's disk cache?).
What POLARIS² itself does on the same question (`web/app.py`, `web/state.py`: any per-session secret on its GET
routes? it lists every task of a schedule on its pages). The bind address and port (fixed? what a second launch
does). Then ATTACK the lead's PROVISIONAL ruling and say what is wrong with it:
> R-L1 (provisional): the loopback posture is the product's accepted Law-1 boundary — no content leaves the machine;
> POLARIS² and LODESTAR 2.2-2.4 both serve their pages to any local process that passes the Host gate, and neither
> has a per-session secret. So 2.5.0 builds the target picker WITHOUT a session secret, under three limits: (1) the
> list of the CURRENT schedule's tasks is page-only — in the studio page's HTML while two schedules are held; never in
> an export, the record, a log or a sentence that leaves (G49 stands); (2) every response that carries schedule
> content says `Cache-Control: no-store`; (3) the exposure is NAMED to the operator and in the README / ADR in plain
> words (another program or account on the SAME computer can read the page while LODESTAR runs), with a per-session
> key (a one-time launch key exchanged for an HttpOnly SameSite=Strict cookie, required on every route) offered as
> its OWN unit after 2.5.0 — it changes the launch flow, a second launch, and every test that talks to the server.
Measure what that per-session key would cost: how many test call sites talk to the server without a shared helper
(count them), what the launcher and `__main__` do today, what a second launch does. Recommend: keep, tighten or
replace R-L1 — with the evidence. Also list any OTHER way schedule content can sit on disk or leave memory in 2.5.0
(the bridge's private folder is known; the browser's cache; a download's default folder; the session log).

## C-M3 — ruling 16: the delta basis ("Finish minus a date field I pick, in working days, like MS Project's Finish Variance")
1. What MS Project's Finish Variance IS: read Microsoft's own documentation (load the Microsoft Learn tools with
   ToolSearch: `microsoft_docs_search` / `microsoft_docs_fetch`; quote the page and its URL) — the formula, the
   calendar it counts on, the unit it shows, what it shows for a task with no baseline, its sign. Never from memory.
2. What the files hold: does MPXJ's MSPDI carry `FinishVariance` / `StartVariance` per task (unit? tenths of a
   minute?), which date fields the reader (`reports/schedule_read.py`) reads today — standard (Baseline Start/Finish,
   Baseline1-10, Actual, Early / Late, Deadline, Constraint Date, Date1-Date10 custom, ...) with their keys — and what
   the product's importer (`importers/mspdi.py`) reads of them.
3. THE PARITY EXPERIMENT (the plan's load-bearing premise — run it now, in a scratch probe): for every task of
   every tracked MSPDI fixture that stores a Baseline Finish and a Finish, compute Finish − Baseline Finish in WORKING
   minutes on (a) the project calendar, (b) the task's own calendar where it has one; compare with the file's stored
   FinishVariance. Report: tasks compared, exact matches under (a) and under (b), the mismatches by class (elapsed,
   manual, milestones, summaries, inactive, no working time, time-of-day, a baseline on a non-working day ...), and
   which rule reproduces MS Project's own number. Which existing function counts working time between two instants
   (`reports/schedule_slack.py`? the engine's calendar?) and is it exact for this? Days: the stored minutes divided
   by which day length gives what MS Project SHOWS (the declared MinutesPerDay vs the calendar's day — see G35's
   named exception and G18's rounding)? If the fixtures hold no stored variance, say so and say what oracle is left.
4. The path a value would travel if built: the mapping (a new key? `lodestar_actions`' `mapping` action, the
   record's `lane` / `include` / `extras` keys), `select()` / the document builder (`web/lodestar_schedule.py`), the
   item (`OnePagerItem` — a new field, default drawing nothing, so an Excel list stays byte-equal: B0's pins), the
   tables (LODESTAR's drawers, the shared tablesets, Compare's prior / current pair and a change?), the record format
   4 (G26: eleven columns per values row today, `RESTORE_COLUMNS = 13`; G24's keys), every export (the Excel export's
   columns; the record inside the PowerPoint and the PDF), the restore, the released readers. What pins move, by
   name. What "in the tables and every export" must mean on a COMPARE slide (each side's own variance? their
   difference?) — say the options; the operator's words are in the CONTRACT (ruling 16) and nothing else is known.
5. The edge cases to put to test: no baseline, a baseline on a non-working day, a finish at 08:00 vs 17:00, a
   milestone, a summary, an inactive task, a task calendar, an elapsed duration, different day lengths in a pair.

## C-M4 — ruling 15 and the schedule card
1. A census of EVERY option whose availability depends on what is loaded (per slide, per slot, per pair): for each,
   what the page shows today, what B9's action answers when asked anyway (the backstop: execute it), and the ONE
   plain line that should stand where the option is hidden — in words a tired analyst reads once ("Load two .mpp
   files to see driving slack."). Ruling 15, verbatim in the CONTRACT: hidden, never greyed out.
2. The schedule card's content from the reader's API: the swimlane candidates (Text1-Text30, alias first — how the
   reader names an alias; what `text_fields` / `flag_fields` / `guess_mapping` return on the 29 fixtures and on the
   real `00_REFERENCE_INTAKE` MSPDIs: counts, the longest label), the "add a field" list (standard fields the file
   carries, then custom ones; Unique ID / Name / Start / Finish are NOT offered: B9's open item 3), the six-field
   cap, the counts line (flagged, drawn, left out), the left-out tasks by name with reason (page only: G35) and
   G51's words for task 0, what a restore shows (no schedule held: "needs the file again").
3. B9's five open items (NEXT-SESSION.md, Session 6, "B9's open items"): for each, the facts and a recommendation.
4. A second slot's mapping reused by field ID (G35's last sentence): what is built, what the card must show.
5. How many tasks, lanes and fields the largest real files carry (the card and the picker must stay usable at 2,126
   tasks and at the 200,000-task cap: what does a `<select>` or `<datalist>` of that size cost in bytes and in
   render time — measure a page of 2,126 and of 20,000 options in the browser here).
