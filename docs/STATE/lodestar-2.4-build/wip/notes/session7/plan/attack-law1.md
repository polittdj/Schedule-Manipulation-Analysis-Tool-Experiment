# attack-law1 — skeptic `law1` (SKC1-nn) on STAGE-C-PLAN.md (LODESTAR 2.5 stage C)

Lens: Law 1, security, what leaves the machine or sits on disk, the picker, hidden-vs-refused, hand-made requests.
Written 2026-12-04 20:06Z-20:24Z (`date -u` read at each end). B = `/tmp/claude-0/s/145695053445/scratchpad/build`.
Read in full: COMMON-S7, briefs/C-plan.md, briefs/C-maps.md, STAGE-C-PLAN.md, the twelve briefs under plan/briefs/, maps/C-M2.md (all),
maps/C-M4.md §0-§1; the CONTRACT's ask, rulings 3, 8, 11, 15-18, G7, G10, G35, G38, G39, G49-G51, D5-D7 (NOT the whole CONTRACT: said so).
Probes: `$B/scratch/skc-law1/` (`l1.py` the library; `p1` … `p4`, each with its `.out`), every one run as
`cd $B/wt/Cmaps && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$B/wt/Cmaps/src:$B/scratch/skc-law1 python -u <probe>` — the library asserts the
import path is inside the worktree; `git -C $B/wt/Cmaps status --short` was empty after the last one (0 lines, 20:22Z). Tree: `0fa9be0a`.
An in-process server (`lodestar.server.serve(0)`), C-M2's raw client; "the analyst" sends a browser's headers, "the other process" only Host.
No fact below came from the repository's memory notes.

STATUS: COMPLETE. 10 findings: 0 block, 5 change a sub-stage, 5 notes. 7 executed, 1 executed in part, 2 by quotation (marked).

| id | one line | severity | executed |
|---|---|---|---|
| SKC1-01 | "Nothing reaches the network" and point (5) read ONE section of Microsoft's page; two more send the PAGE's text, one by default | changes a sub-stage (C5 + a file nobody owns, section 5, stage F's words) | in part |
| SKC1-02 | C6 hides a switch that is ON: two states with no way out on the page, both reached with no refused step | changes a sub-stage (C6; C2-A4's words) | yes |
| SKC1-03 | "a target call reads that task's name back … is stage B's surface" is false: stage C creates that read-back, and reaches names no POST reaches today | changes a sub-stage (2.1 (2)'s words; C10 proof 4) | yes |
| SKC1-04 | a page of another origin takes the one-shot sentence a form post left: stage C's scripting-off refusals travel in it | changes a sub-stage (C1) — or a named limit | yes |
| SKC1-05 | C8's "refused by name" list has no rule for a basis note's kind, its count or the basis key: the slack's reader has all three | changes a sub-stage (C8, C4) | no (unbuilt): by quotation |
| SKC1-06 | C0's escaping sentinel ("Area & Team") cannot tell an escape that leaves quotes alone; a field key is no constant for an unquoted attribute | note (C0, C-COMMON rule 5, C5) | yes |
| SKC1-07 | the print door: closed today by ONE CSS rule, pinned by nothing for the page-only names | note (C10 proof 4) | yes |
| SKC1-08 | "the server keeps the FIRST of a repeated field" is the form door's rule; the JSON door keeps the LAST | note (C1 or 2.4's sentence) | yes |
| SKC1-09 | O1 asks a fact and decides for the operator ("ships either way"); (4)'s "WHOLE" leaves two things out | note (section 5, 2.1 (4)) | no: by quotation |
| SKC1-10 | C0's sentinels are the Title and the Author: G35 names nine properties and a project Name; the page is a NEW surface for them | note (C0, C10) | no: by quotation |

---------------------------------------------------------------------------------------------------------------------------------------

## SKC1-01 — "Nothing reaches the network": the plan read one section of the page it cites  (changes a sub-stage)

**The plan's claim.** 2.1 (4): "Nothing reaches the network; no web page can do any of it." 2.1 (5): "Every text box stage C adds carries
`autocomplete=off spellcheck=false` (Edge sends typed text to Microsoft by default: C-M2 §8)." — the ONLY browser feature the plan rules on.

**The contradiction (Microsoft's own page, the one C-M2 §8 cites — learn.microsoft.com/legal/microsoft-edge/privacy, fetched 20:20Z through
the Microsoft Learn tool; quoted):**
- `#find-on-page`: "**By default**, the Include related matches in Find on page feature allows Find on page to find other related matches …
  When the … toggle is turned on, Microsoft Edge sends **the text of the webpage**, your search terms, and a service token to a Microsoft
  cloud service". (Ctrl+F — on a page where stage C lists up to 100 left-out names per card and a drawer of rows.) "Related matches in
  Find on page aren't available when using InPrivate browsing."
- `#translate`: "a library on your device … samples certain visible portions of a webpage, to detect the original language. If the detected
  language … isn't one of your preferred languages, Microsoft Edge offers to translate … If you do decide to translate a webpage, Microsoft
  Edge sends … to Microsoft Translator …: 1. **The text of the webpage** that you want to translate." And
  (learn.microsoft.com/troubleshoot/microsoft-edge/experience/edge-translate-not-working): "if you selected Always translate from
  [Language], Edge translates matching pages automatically without prompting you."
- `#writing-assistance`, Text prediction: "Microsoft Edge automatically provides word and sentence predictions in certain text boxes … sends
  … 1. The text in the text box … Typed characters and text predictions are cached for up to 30 days". The page does not say that
  `spellcheck=false` turns prediction off (the Editor is a second feature, with its own toggle).

**Executed (`p4_static.py`, section A).** The page as served: `<html lang="en" class=no-js data-theme=dark>` — no `translate` attribute, no
`<meta name=google content=notranslate>`, no `writingsuggestions` attribute anywhere; the title box is
`<input type=text name="title" … maxlength=120 autocomplete=off>` (the plan knows the missing `spellcheck`; C5 adds it).
A schedule's task names are in whatever language the project is written in; the page says `lang="en"`.

**NOT executed (UNVERIFIED).** No Edge here: whether Edge applies these three features to a page on `127.0.0.1`, and what the operator's
(managed?) Edge is set to. Whether Chrome's translate bar or any assistant sidebar reads the page: not examined.

**Why it is the plan's to fix.** R-L1 as amended is a ruling on what leaves the machine; stage C adds to the page exactly the texts G35 and
G49 keep out of every export (left-out names, an undrawn target's name) plus every field's alias — "the text of the webpage". The
passive-surface rule (2.1 (2)) is RIGHT, and this is its strongest reason (a standing list of every task would be in that text) — but the
plan gives the weaker one (a local process, which can POST anyway: SKC1-03).

**Correction.**
1. `web/lodestar_shell.py` (touched by NOBODY in the plan's table; an archive member): `translate="no"` on `<html>` and
   `<meta name="google" content="notranslate">`, on every page (launch and stopped pages included). Give the file to C5 (it already fixes
   the title box) or to the lead as a carried one-liner. Red first, by name: `test_every_page_opts_out_of_the_browsers_translation`
   (red today: p4 A).
2. C-COMMON rule 5: a text box also carries `writingsuggestions="false"` (the HTML attribute for the browser's own suggestions — from
   memory, UNVERIFIED in Edge: harmless where unknown).
3. 2.1 (4) and stage F's README sentence: "LODESTAR itself sends nothing to any network. Your BROWSER has features of its own that can
   send what a page shows or what you type — in Microsoft Edge: Find on page's related matches (on by default), Translate, writing
   assistance — turn them off, or open LODESTAR in an InPrivate window." Never the bare "Nothing reaches the network".
4. Section 5, a question that IS the operator's (what leaves the machine): "Which browser opens LODESTAR on the laptop you use for real
   schedules, and does your organisation manage its settings?" (a) Edge, managed (b) Edge, my own settings (c) another browser. And the
   operator's test build (section 6) checks, in that browser, that Ctrl+F and the translate bar are quiet on the studio page.

## SKC1-02 — a switch that is ON and hidden: two states with no way out on the page  (changes a sub-stage: C6)

**The plan's claim.** C6: "The switches — only once a target is set (before: ONE line, 'Pick a target to show driving slack.')" and "Where
the two files count a day differently the change's control is HIDDEN and one line says why". C2-A4: the change turned ON is refused where
the days differ; "Turned OFF it is ALWAYS accepted (a state no control could empty is the trap G39's amendment names)". C10 proof 7: "a
held target can be cleared, a switch turned off … each from the page, scripting off."

**Executed (`p2_hidden_vs_refused.py`, A and B — every step an ordinary accepted action, none that A4 would refuse).**
- A: two schedules on one 8-hour day, a target, `show=on change=on` ("Driving slack shown; change from PRIOR shown."), then CURRENT
  replaced by a file whose project calendar counts a 10-hour day: PRIOR `(target 2, show True, change True, per_day 480)`, CURRENT
  `(2, True, True, 600)`, `same_slack_day(...)` False. The state A4 means to keep out exists, ON — and C6 hides its control there.
- B: `show=on`, then "Clear the target": CURRENT `(None, True, True, 0)`, and the Excel export's settings still say both switches on
  (`slack show`, `slack change` found in the workbook). C6 then shows "Pick a target to show driving slack." and no switch.
  (Asked with no target, the action answers "Driving slack hidden." / "Driving slack shown.": it is no backstop either way.)
- By reading (`lodestar_actions._slack` → `_pair_refusal(..., held=False)`): in a MIXED pair a switch is refused OFF as well as ON
  (plan 2.5 item 2: "KEEP"), so a schedule document beside an Excel list that holds show ON says so in every export until the pair is
  two schedules again; ruling 15's backstop needs only the ON refused.

So C6's brief contradicts C2-A4's own reason and C10's proof 7; C10 would find it in wave 5, after C6 and C9 built on the section.

**Correction.** C6: what is hidden where an option cannot work is the control that turns it ON. A switch that IS on keeps its words and its
one [Hide] button beside the plain line — the shape "Clear the target" already has in a pair that cannot. Red first, by name:
`test_a_switch_that_is_on_can_be_turned_off_from_the_page[the-days-differ|no-target|a-mixed-pair]`. C2: OFF is always accepted in a mixed
pair too (the lead's call: it moves B9's item 2 from "KEEP" to "refuse ON only"), or the mixed-pair case is listed as a known limit.
C0's registry gains both states now (C10's brief lists only the first, as its own addition).

## SKC1-03 — the target's read-back is NOT stage B's surface; stage C widens what a POST reaches  (changes a sub-stage: the words, C10)

**The plan's claim.** 2.1 (2): "What a POST can reach (one `mapping` call names every task: C-M2 §3, 1.23 s; a `target` call per Unique ID
reads that task's name back) is stage B's surface: named in (4), not narrowed here."

**Executed (`p1_post_surface.py`; a file with one task of each class; the analyst maps Text1 / Flag1).**
- A `target` call per Unique ID by the header-less process, then every GET surface and the three exports: for an unflagged, a left-out,
  an inactive, an undated, a reversed, a summary task and task 0 — **no name in the POST's answer, none in the page or `/api/state`,
  none in an export**. Only a DRAWN target's name comes back (answer, page and export: G49 as built). The read-back the plan calls stage
  B's does not exist on this tree: C2's B4 and C6's "Target: Unique ID N — <name>" create it.
- Every include field the action takes (`Flag1`, `Flag2`, `std:Active`, `std:Milestone`, `std:Summary`; `std:Critical` refused: not in
  this file) × four swimlane keys, 24 `mapping` calls: names reached by SOME call — drawn, unflagged, no-lane, summary, a custom
  field's value and alias. **Names NO call reaches: the inactive, the undated and the reversed task's** (and the Title). "One mapping
  call names every task" is true of the tasks `select()` can draw.
- Stage C puts exactly those on an answer for the first time: C2's B2 / C5's list names the left-out tasks (inactive, undated, reversed:
  100 a card, by ONE `mapping` call with a flag that marks them), and B4 names ANY task but task 0, one `target` call each.

So the POST surface is WIDENED in stage C, not left as it was. The exposure sentence in (4) ("read any field of a loaded .mpp") becomes
truer by it, but the plan's reason for calling the picker free of cost is not what the tree shows.

**Correction.** 2.1 (2) says it plainly: "Stage C widens what a POST reaches by two readers — the card's left-out names and the target's
name: any task's name but task 0's. Named in (4)." C10 proof 4 gains the second half of the surface, typed in its table and pinned by
sentinels (C0's fixture already has an inactive, an undated and a reversed task): after one `mapping` and one `target` call by a client
with no header, WHICH sentinels are on a page — so the README's sentence is tested, not assumed — and STILL never: the Title, the
Author, a task's Notes. No narrowing of B4 is proposed: the operator's "even if it is not displayed" needs the name read back.

## SKC1-04 — a page of another origin takes the sentence a form post left for the analyst  (changes a sub-stage: C1 — or a named limit)

**The plan's claim.** 2.1 (4): "no web page can do any of it." C10 proof 2 (every form, scripting off): "OR nothing changed and the page
carries the refusal's sentence." D5: "a hand-made request is still answered truthfully."

**Executed (`p3_browser.py`, part B; Chromium 158.0.8127.36).** The analyst's form post (no `Accept: application/json`, as a browser with
scripting off sends it) answers 303 and leaves the one-shot sentence pending ("Read again.xml as the CURRENT schedule: 10 tasks. …").
A page served by ANOTHER loopback port holds `<img src="http://127.0.0.1:<port>/api/state?page=compare">`. The browser reports the
image `net::ERR_BLOCKED_BY_ORB` — it may not READ the answer — but the request reached LODESTAR: the pending sentence is `None`
afterwards and the analyst's next page view does not show "Read again.xml". (`web/lodestar_studio.py::_consume`: any GET of a page or of
`/api/state` reads the sentence once and clears it; only a POST is held to the cross-site gate, `lodestar/server.py::_gate`.)

A scripting-on call carries its toast in its own answer; the scripting-OFF door — the one stage C makes whole — carries every refusal in
that one-shot sentence. So a page of another program (and "the other process", and the analyst's own second tab) can make a refusal
SILENT: the analyst presses "Set target", nothing changes, nothing is said. No content leaves; the four verbs of (4) stay true.
NOT executed: a page from the INTERNET (the browser's own local-network rules may ask first: UNVERIFIED).

**Correction.** C1 (it owns `lodestar/server.py`): a GET that a browser marks as coming from elsewhere (`Sec-Fetch-Site` `cross-site` or
`same-site`, and not a top-level navigation) is refused as a POST is — it has no reader anyway — and never reaches `_consume`. Red
first, by name: `test_a_get_from_another_origin_neither_reads_nor_takes_the_one_shot_sentence` (red today: this probe). A client with no
header still can (it is the adversary (4) names): say so there — "… and make LODESTAR drop the one sentence it owed you" — and have
C10's proof 2 run with nothing else reading. If the lead rules it out of 2.5.0, it is a NAMED limit in section 6, not silence.

## SKC1-05 — the record door for the basis: three refusals the slack's reader has and C8's list lacks  (changes a sub-stage: C8, C4)

**The plan's claim.** C8 build 1-2: the basis travels as `[key, label]`, a day and "its notes as `[[kind, count], …]`"; "Refused by name,
never repaired: a figure cell with no basis key; a basis key with no label or no day; a day that is no whole number of minutes; a figure
that is not two-decimal text; `-0.00`." C4 build 3: "ONE function turns a basis's notes into the page's sentences, live and restored".
C2-B1, the model: "An unknown kind is a `ValueError`."

**The contradiction (the tree's own reader, `reports/session_payload.py:641-663`, read).** The slack's state is refused unless
`refusal in SLACK_REFUSALS`, every `note[0] in NOTE_KINDS`, each count is a number, and `refusal and notes` never stand together. C8's
list names none of these for the basis. A deck is a file from outside: its record may carry any text as a note's kind, any value as its
count, `std:Finish` (which C4's `_check` refuses LIVE) or a string of no field's shape as the key. Then either C4's function raises at
RENDER — every answer re-renders the rail, so every page view after that restore is a 500 in plain text ("LODESTAR hit an unexpected
error.", `lodestar/server.py::_dispatch`), and with scripting off the analyst has no Undo button to leave by — or it prints record text
in a sentence. (The slack's reader also refuses a NAME for a target the slide does not draw, `:666-668`: G49 held at the door.) NOT executed: nothing of it is built.

**Correction.** C8's refused-by-name list gains: a note kind that is not one of C3's five; a count that is no whole number above zero; a
basis key that is `std:Finish` or is not shaped as a field key; a label over a stated length. Red first, by name:
`test_a_basis_record_from_outside_is_refused_by_name[an-unknown-note-kind|a-count-of-text|finish-itself|a-key-of-no-shape|a-label-too-long]`,
through each restore door on a live server, the page GET after each one answered 200. C4: the notes' function is total over what the
reader lets through (the reader is the gate; the function never raises on a restored document).

## SKC1-06 — the escaping sentinel cannot fail where the new markup is weakest  (note: C0, C-COMMON rule 5, C5)

**The plan's claim.** C0 fixture: "Text1 with an alias that needs escaping ('Area & Team')"; C5:
`test_the_offers_are_text1_30_and_flag1_20_alias_first_and_escaped`, "each option's `title` its full label",
`aria-label="Remove <label>"`; C6: an option's label "<Unique ID> — <name>".

**Executed (`p4_static.py`, B-D).** `html.escape("Area & Team") == html.escape("Area & Team", quote=False)` → True: a helper that leaves
quotes alone passes every test built on that alias, and C5 puts labels inside `title="…"` and `aria-label="…"`. The house style writes
constants UNQUOTED (`value={slot}`, `id={sid}`, `name=slot`: `web/lodestar_studio.py:1316-1321`), and a field key is not one:
`<input type=hidden name=extra1 value=std:Actual Finish>` parses to `value='std:Actual'` and a stray attribute `finish` — the whole
mapping silently short of a field. HELD: today's sinks are sound — a hostile alias, task name and file name (`"><i id=…>`) made no
element on the page, every occurrence escaped.

**Correction.** C0: the aliased Text field is `Area & "Team" <b>'s` (quote, apostrophe, angle, ampersand, space); the drawn name, a
left-out name and the not-drawn target's name carry the same marks. C-COMMON rule 5: "every attribute that carries a key, a label or a
name is QUOTED and escaped with quotes". C5's `test_every_mapping_form_carries_the_whole_mapping` uses keys with a space and a `%`
(`std:% Complete`, a baseline key). One parametrised test walks every NEW sink with text from the file AND from a restored record
(the extras' labels, the basis's label, a drawn target's name all come from a deck after a restore).

## SKC1-07 — the print door  (note: C10 proof 4)

**The plan's claim.** 2.1 (2)(ii): the three PAGE-ONLY texts are "never in an export, the record, a log label or a sentence that leaves";
C10 proof 4 walks the pages, `/api/state` and the six exports. Print is not named (the page has a Print button: `window.print()`).

**Executed (`p3a_print_redfirst.py`; Chromium; print media emulated; scripting on AND off).** A mock of stage C's card put into `#lsRail`
(a `.ls-plain` line, an open `<details data-ls-keep>` naming a left-out task, a "Target: … — <name>" line): on screen all three are
visible; **in print none is** — scripting on, the print holds the slide's own texts only; scripting off, nothing. RED FIRST: the same
mock with `visibility: visible` forced on its elements IS seen in print in both modes (my first control forced it on the card alone and
could not go red — the rule hides each child by itself; kept in `p3_browser.out`). So the door is closed today, by ONE rule
(`static/lodestar_studio.css:461`, `body.ls-app *{visibility:hidden}`, the print zone excepted) that no stage-C test names.

**Correction.** C10 proof 4 adds the print: under `emulate_media(media="print")`, scripting on and off, no page-only sentinel is visible;
red under a mutant that gives `.ls-card` `visibility: visible`. C5 / C6 / C9: no `visibility` on a new class.

## SKC1-08 — a repeated field: the two doors disagree  (note: C1, or 2.4's sentence)

**The plan's claim.** 2.4: "The server keeps the FIRST value of a repeated field, the script the LAST". C-COMMON rule 1 the same.

**Executed (`p2_hidden_vs_refused.py`, C).** Form door, `title=FIRST&title=LAST` → 303, the title is "FIRST". JSON door,
`{"page":"compare","title":"FIRST","title":"LAST"}` → 200, the title is "LAST"; `{"show":"off","show":"on"}` → "Driving slack shown."
`json.loads` keeps the last of equal keys (`lodestar/server.py::_json_body`). The SERVER keeps the first at one door and the last at the
other: a hand-made body that says off AND on is "answered truthfully" two ways.

**Correction.** C1: `_json_body` refuses a repeated key by name (an `object_pairs_hook`; 400 "a request field is repeated") —
`test_a_studio_call_that_names_a_field_twice_is_refused`; or 2.4 says "the form door". C10's two-doors proof then covers hand-made bodies.

## SKC1-09 — O1 and "the exposure named WHOLE"  (note: section 5, 2.1 (4); by quotation)

- **O1 decides what it asks.** "We recommend answering (a) or (b) as it is: 2.5.0 ships either way without a lock on its pages". C-M2
  §9.1, which the plan builds on: "no record shows the operator accepted it … Limit (3) is where acceptance would first be asked for".
  The brief gives the operator "what leaves the machine". As written no answer changes what ships, and nothing asks for the acceptance
  R-L1 lacks. Correction: O1's (b) splits — "(b1) ship 2.5.0; I accept that another signed-in person can read any field of a loaded
  .mpp until the lock exists. (b2) no .mpp loading on a shared computer until the lock exists." — and the recommendation says which.
- **"WHOLE" is short by two.** (4) lists read / change the slide and its marking / stop. C-M2 §2 executed more: the other process
  UPLOADS a file of its own — LODESTAR then reads it, and a native .mpp is handed to the converter under the analyst's account — and
  (SKC1-04) takes the sentence owed to the analyst. Add both in plain words.
- UNVERIFIED, for the test build beside L7: LODESTAR listens on `127.0.0.1` only, while its Host gate admits `localhost:<port>`
  (`lodestar/server.py:348`). Where `localhost` also means `::1`, a program listening on `[::1]:47810` is handed a browser that was
  told "localhost" — whatever L7 does to `SO_REUSEADDR`. Not executable here (`bind [::1]` → "Address family not supported";
  `getaddrinfo('localhost')` → `127.0.0.1` only: p2 E). LODESTAR itself never prints "localhost" (grep: the gate only).

## SKC1-10 — C0's sentinels  (note: C0, C10; by quotation)

C0: "SENTINELS: the Title, the Author, an UNFLAGGED task's name, a left-out task's name, a value in a field nobody selects." G35: "the
schedule's Title, Subject, Author, Company, Manager, Category, Keywords and Comments, and the project-level Name, never enter a document,
record, sentence or export". B5's census holds the EXPORTS to that; stage C's card, section and pickers are the first page surface built
from the schedule itself, and C10 proof 4 can only miss what the fixture does not carry. Correction: the fixture sets all nine, a task's
Notes, and — for C10's "the label of a field nobody selected" in an export — the ALIAS of a field nobody selects (a sentinel; C8 asks
for one of its own for a date field). C-M2's `c2lib.plan` is a model (Title, Author, Notes, an unselected field's value and alias).

---------------------------------------------------------------------------------------------------------------------------------------

## What HELD under attack (executed unless marked)

- G49 as built: a target's name is on an answer, a page and an export ONLY while it is a drawn row (p1 B, eight classes).
- Today's sinks escape a hostile alias, task name and file name (p4 D). The unknown-slot sentence echoes 20 characters of a hand-made
  slot in its toast only; nothing raw on the page (p2 D).
- The print door (SKC1-07). The script already posts the pressed button's own field (`lodestar_studio.js:293`, read): C6's one-button
  switches need no change of C1's for that.
- By reading only: the cross-site gate stands before routing (`_dispatch` → `_gate`), so C1's four routes inherit it; `_LANDING` is a
  fixed table. Not re-run: C-M2's `no-store`, cache and second-launch measurements.
- The passive-surface rule itself and the picker narrowed to a typed Unique ID plus the selected rows: no refutation found — SKC1-01
  gives it a better reason than the plan does. ("Rows DRAWN on the slide" in 2.1 (2) and "rows the CURRENT schedule SELECTS" in C6 are
  one thing in the code — `doc.items`, `lodestar_schedule._with_state` — and G50 lets a row left OFF leave by name: no finding.)

## Seen, not my lens (for `arch`; by construction, not executed — nothing of it is built)

- A mapping whose swimlane or flag is OUTSIDE the offer exists by a hand-made POST (p1 C: `lane=std:Name`, `include=std:Active` accepted)
  or a restored record. C5's fields form carries `lane` and `include` in its two selects and leaves them out of the hidden mapping; a
  select with no matching option posts its FIRST one — "Choose the swimlane field…", value "". Changing the flag then empties the lane:
  the whole-mapping rule broken by the page's own form. An option for the value in force ("<label> — not offered here") closes it.

## UNVERIFIED (mine)

- Edge itself on a loopback page: Find on page's related matches, Translate, text prediction (SKC1-01); `writingsuggestions` in Edge.
- A page from the internet against SKC1-04 (the browser's local-network rules); `localhost` → `::1` (SKC1-09): no IPv6 here.
- SKC1-05 and the "not my lens" item: read and reasoned, not run — C4, C5, C8 are unbuilt.
- The CONTRACT was read in the parts named at the top, not whole.
