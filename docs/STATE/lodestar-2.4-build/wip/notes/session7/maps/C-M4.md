# C-M4 — ruling 15 and the schedule card (map for LODESTAR 2.5 stage C). READ-ONLY reconnaissance.

Mapper: C-M4 (session 7, A173). Tree read: $B/wt/Cmaps, detached at 0fa9be0a (B=/tmp/claude-0/s/145695053445/scratchpad/build).
Probes: $B/scratch/C-M4/probes/ ; their output: $B/scratch/C-M4/out/. Every claim: file:line (in the Cmaps worktree) or a command run.
Abbreviations: R = `src/schedule_forensics/reports/schedule_read.py`, LS = `src/schedule_forensics/web/lodestar_schedule.py`,
A = `src/schedule_forensics/web/lodestar_actions.py`, M = `src/schedule_forensics/web/lodestar_studio.py`,
SV = `src/schedule_forensics/lodestar/server.py`, J = `src/schedule_forensics/web/static/lodestar_studio.js`.
Every probe: `cd $W && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$W/src:$S/probes python $S/probes/<name>.py` (W = $B/wt/Cmaps, S = $B/scratch/C-M4);
each asserts `schedule_forensics.__file__` is inside $W. `git status --short` in $W: 0 lines after the last run (19:29Z).

STATUS: DONE (started 19:03Z; the map's numbers re-checked 19:27Z, by `date -u`; clock reads in the notes file).
- READ: COMMON-S7, briefs/C-maps.md (preamble + C-M4), CONTRACT-with-S7-amendments.md (all 1,042 lines), STAGE-RULES.md, NEXT-SESSION.md
  "Session 6" (:6-296), B9.md and B9-verify.md (whole); R :120-400, :441-500, :838-887, :1149-1330, :1427-1747; LS and A (whole);
  M :1196-1370, :1671-1683; SV :205-232, :492-500, :711-726; J :95-130, :286-300; maps/C-M1.md (whole: a pointer — what I reuse I re-ran).
  GREPPED, not read whole: G51.md, B10.md, B2.md, both B11 briefs, notes/B11.md (in flight). NOT read: B9fix.md, B8.md, B6.md, B4.md, B3.md.
- RAN: p01 (fields, 43 MSPDI), p02 (the backstop: 17 states x 6-7 asks), p03 (edges), p04 (reuse + the largest file), p05 (browser: select /
  datalist), p06 (the card's functions at 20,000 and 200,000 tasks), p07 (27 distinct real .mpp converted and read), p08 (the largest file
  through the server), p09 (the checkbox trap, both halves), p10 (an extra chosen on PRIOR only), p11 (two claims of this map re-checked),
  p12 (what the page says today of an unmapped schedule and of left-out tasks). Helper: cm4.py (my own hand-built MSPDI: every left-out reason, task 0 named the Title, Text / Flag / Date / Number /
  Baseline fields). Every probe is a file under probes/ and its output a file under out/ (p01 … p12).

---------------------------------------------------------------------------------------------------------------------------------------

## 0. The six facts everything below rests on

1. NO control exists today for any option of this map: a grep of M for `name=lane|name=include|name=target|name=show|name=change|"lane"|
   "include"|extra1|show_slack|show_change|.slack|left_out|text_fields|flag_fields|basis` finds 0 lines. `text_fields`, `flag_fields`,
   `guess_mapping` (R:1543, :1548, :1734) and `left_out_named` (LS:293) have NO caller in `src/` (grep). The three actions answer
   `POST /api/mapping|target|slack` only (A:307-312); no form route (SV:212-228).
2. The page never greys an option out for want of data today. It simply does not render the section: "2 · Shape the slide" only for page
   kind slide / window, links and exports only for kind slide (M:1676-1680). The only `disabled` attributes are Undo / Redo (lodestar_shell.py
   :146-147) and the script's "Add logic link" until two items are picked (J:204). Ruling 15's "hidden" is the page's existing habit; the
   NEW part is the one plain line.
3. Page kind per state (executed, p02): Timeline — nothing `empty`, Excel list `slide`, schedule with no fields chosen `unusable`, fields
   chosen `slide`, restored `slide`. Compare — nothing `empty`; ONE slot loaded (even a mapped schedule) `empty`; two UNMAPPED schedules
   `unusable`; every other pair `slide`. So neither the card nor the driving-slack section may hang on `kind == "slide"`: the fields are
   chosen, and a target CAN be set, while the page is `unusable` (C6 below).
4. The mapping body is the WHOLE mapping (A:495-505; absent = ""), per slot; `slot` absent on Compare = CURRENT (A:473).
5. Every committed call answers the whole rail again (SV:715-725 -> M `rail_region`), and the script swaps it with `host.innerHTML = html`
   (J:98-107): whatever a card or a picker prints is paid on EVERY answer (a title edit, a scrubber commit).
6. The offer D5 / G35 asks for is NARROWER than the backstop: `select()` takes ANY field as the swimlane and any `flag` OR `bool` field
   as the include (R:1693-1697; LS `_check` :427-434). Executed (p03 A): lane = `std:Name`, `std:Start`, even `Flag1` are accepted and
   draw; include = `std:Milestone` draws 1 task. So "not a Text1-Text30 field" is NOT refused by name anywhere — the narrow offer is the page's alone.

---------------------------------------------------------------------------------------------------------------------------------------

## 1. THE CENSUS (ruling 15) — every option whose availability depends on what is loaded

Ruling 15 verbatim (CONTRACT :104-107): "Hide it + one plain line (Recommended)": the option disappears, and one short line says what
loading a .mpp would add. D5 as amended (:892-903): hidden with one plain line, never greyed out; a target a schedule document still holds
keeps its CLEAR; the actions keep refusing by name as the backstop.

"Today" below is the same for every NEW option: nothing — no control, no line (fact 0.1). The backstop column is what the action ANSWERED
(p02: each ask on a fresh server brought to that state through the real routes; out/p02_stdout.txt). `label=None` = nothing changed, nothing
logged. The lines are MY proposals (plain words; the planner / B11 own the final wording).

### 1.1 Per SLOT (the Timeline's list slot; Compare's PRIOR and CURRENT) — the schedule card: swimlane field, include flag, add a field, chips

| the slot holds | what the action answers when asked anyway (executed) | the option should be | the ONE plain line (proposal) |
|---|---|---|---|
| nothing (T0, C0, an empty Compare slot) | warn "The list slot holds no schedule: drop a .mpp or MS Project XML file on it to choose its fields." / "The PRIOR slot holds no schedule: …" (A:481-487) | absent (no card) | none of its own — the drop zone's invitation is the line (G32, B11's: it must name .mpp; today it says "Drop the Excel list here", M:1252, and the input's `accept=".xlsx"` M:1264, :1319 hides a .mpp in the file dialog) |
| an Excel list (T1, C1, either slot of C4 / C5 / C9) | warn "An Excel list's swimlanes and tasks are its columns: it has no fields to map." (LS:458-460) | HIDDEN | "This is an Excel list: its columns are its fields. Load a .mpp here to choose a swimlane field, an include flag and extra fields." |
| a schedule, held, fields not chosen (T2, C6) — the state EVERY upload starts in | accepted: "Schedule fields changed" / "PRIOR schedule fields changed"; toast "Fields chosen for the schedule: 4 tasks drawn, 7 flagged tasks left out." | SHOWN — the card is the only place the fields can be chosen (today MAIN's head is "No list loaded — drop an Excel list to build the one-pager." and the file card says "0 items · 0 swimlanes · Unique ID column B (no id in it)": executed, p12; B11's words) | — (the document's own note stands in the card: "Nothing is drawn yet: choose the field that names each task's swimlane and the flag that marks the tasks to draw.", LS:226; on the page NOWHERE today: executed, p12) |
| a schedule, held, whose file defines NO Text1-Text30 field | (the offer is empty; the action would accept any other field — fact 0.6) | swimlane select HIDDEN | "This schedule has no Text1–Text30 field to use as the swimlane." |
| a schedule, held, whose file defines NO Flag1-Flag20 field | (as above; `std:Milestone` etc. would be accepted) | include select HIDDEN — nothing can be drawn | "This schedule has no Flag1–Flag20 field, so nothing marks the tasks to draw. Set a flag in MS Project and load the file again." |
| a schedule, held, fields chosen (T3, C7, C8) | accepted; an equal mapping is no step (`label=None`, no toast: A:509-510) | SHOWN | — |
| … with six extras chosen | a seventh: warn "At most 6 extra fields can be shown at once; 7 were chosen." (R:278-282) | "add a field" HIDDEN, chips stay | "Six fields are shown — remove one to add another." |
| a schedule NOT held: restored from its record (T4, C10, PRIOR of C11) — or let go by the four-schedule bound (B10) | warn "The schedule on the list slot is not held: the slide was restored from its record. Drop its file on the list slot again to change its fields." / "The PRIOR schedule is not held: … PRIOR slot …" (A:488-494) | selects, "add a field", chip removes HIDDEN; what the document still knows stays as TEXT (section 2.8) | "To change these fields or see the left-out names, drop the schedule's file here again." (Not "restored": after the bound lets a schedule go that word is false — B10.md:210, owed to B11.) |
| a schedule rebuilt from a deck that LOST its record (mapping empty, rows drawn) | as the row above (p03 E) | as above | the document's own note, which exists: "The fields this slide was drawn with are not known: they were in the record its deck lost. Drop the schedule's file again to choose them." (LS:94-97) |
| any schedule document — the DELTA BASIS (ruling 16; nothing built) | NO backstop yet: `POST /api/basis` -> 404 "no studio action named 'basis'"; a `basis` field in a `mapping` body is IGNORED in silence — the mapping is accepted without it (p03 A, last two asks) | Excel list: HIDDEN. Held schedule: shown. Not held: hidden. | Excel: "Load a .mpp to show how far each Finish is from a date you pick, such as Baseline Finish." Not held: the row above's line. Stage C must BUILD the refusal by name (an Excel list, a restored document, a field that is no date). |

Counts behind the two "defines no … field" rows (they are the COMMON case on the reference files, not an edge):
- the 29 MSPDI fixtures (p01): Text1-30 defined in 10, Flag1-20 in 4, both in 4, neither in 19;
- the 14 intake MSPDI (p01): Text in 3, Flag in 0;
- the 27 DISTINCT real .mpp under `00_REFERENCE_INTAKE` (29 files; converted with the vendored converter and read, p07): Text in 18, Flag in 7
  (the Large Test File family only), both in 7, neither in 9.
  => with D5's offer (Text1-30 / Flag1-20) 20 of the 27 real .mpp can draw NOTHING. That is what the operator asked for ("the text field …
  as well as Flag field"), and the line above says it plainly — but the planner should put it to the lead: the action already accepts the
  four standard Yes / No fields (`std:Milestone`, `std:Critical`, `std:Summary`, `std:Active`), and widening the OFFER to them is one place.
  (Against it: `std:Active` x Text9 on the largest file selects 2,072 tasks — p04 C — and B10 measured the layout at ~3 s for 2,000 drawn
  items and ~10 s for 4,000, holding the session lock.)

### 1.2 Per PAIR (Compare) — the driving-slack section: target (set), target (clear), "show driving slack", "show the change from PRIOR"

| the pair | target SET answers | target CLEAR | a switch | section should be | the ONE plain line (proposal) |
|---|---|---|---|---|---|
| the TIMELINE page, any state (T0-T4) | warn "Driving slack is the Compare page's: its target and switches need a PRIOR and a CURRENT schedule." (A:80-83) — same for clear and both switches | same warn | same warn | absent | optional, in the Timeline's schedule card only: "Driving slack is on the Compare page: load last month's and this month's .mpp there." |
| nothing + nothing (C0) | warn "A driving-slack target needs a schedule in both slots: the PRIOR slot holds nothing and the CURRENT slot holds nothing." | silent no-op (`label=None`, NO toast) | warn "The driving-slack switches need a schedule in both slots: the PRIOR slot holds nothing and the CURRENT slot holds nothing." | HIDDEN | "Load two .mpp files to see driving slack." |
| Excel + Excel (C1) | warn "… the PRIOR slot holds an Excel list and the CURRENT slot holds an Excel list." | silent no-op | warn (same tail) | HIDDEN | "Load two .mpp files to see driving slack." |
| one schedule + an empty slot (C2, C3) | warn "… : the CURRENT slot holds nothing." | silent no-op | warn (same tail) | HIDDEN | "Load a .mpp in the CURRENT slot too to see driving slack." |
| one schedule + an Excel list, no target held (C4, C5) | warn "… : the PRIOR slot holds an Excel list." | silent no-op | warn (same tail) | HIDDEN | "Driving slack needs a .mpp in both slots — PRIOR holds an Excel list." |
| the same, the schedule document STILL HOLDING a target (C9: target 4, both switches on) | warn (as C4) | ACCEPTED: "Driving-slack target cleared" (G39) | warn (as C4) — the switches stay ON in the document | HIDDEN, save ONE control: clear the target | "Driving slack needs a .mpp in both slots — PRIOR holds an Excel list. The target is still Unique ID 4. [Clear the target]" (executed, p11: the DATA drawer keeps the three slack columns — the target's row reads 0.00 for CURRENT, "—" for PRIOR and the change — and the Excel export keeps them and the target; outside the session log nothing on the page names the target. The line is what explains them.) |
| two schedules, held, NEITHER mapped (C6; page kind `unusable`) | ACCEPTED: "Driving-slack target: Unique ID 4" | no-op | ACCEPTED: "Driving slack shown" | SHOWN (fact 0.3) | — |
| two schedules, held, mapped (C7, C8) | accepted; the same target again is no step | accepted | accepted; the same state again is no step | SHOWN | — |
| … whose project calendars count a day differently (480 and 600 minutes; p03 C) | accepted | accepted | "show the change" is ACCEPTED ("Change from PRIOR shown.") although the change is NOT computed (every cell "—"; G35) — NO backstop | "show the change" HIDDEN; the rest shown | "The change is not shown: PRIOR counts an 8-hour day and CURRENT a 10-hour day." (today's sentence, already on the page in MAIN, is 42 words: `onepager_compare.slack_day_note` :380-392) |
| two schedule documents RESTORED (C10: no schedule held) | warn "The PRIOR and CURRENT schedules are not held: the slide was restored from its record. Drop each one's file on its slot again to set a driving-slack target." | ACCEPTED | ACCEPTED ("Driving slack hidden") | target SET (and its list) HIDDEN; clear and both switches SHOWN | "To choose another target, drop both schedules' files on their slots again." |
| PRIOR restored, CURRENT dropped again (C11) | warn "The PRIOR schedule is not held: … Drop its file on the PRIOR slot again to set a driving-slack target." | accepted | accepted | as C10 | "To choose another target, drop the PRIOR schedule's file on its slot again." |
| rebuilt from a deck that lost its record (p03 E) | warn (as C10) | silent no-op | ACCEPTED ("Driving slack shown.") | as C10 | as C10 |

What the section must SAY that no code says today (not ruling 15, but the same "plain line" duty — each executed, p03 B and p08):
- A target is ACCEPTED with a positive toast — "Driving-slack target set: Unique ID 999." — for a Unique ID NEITHER file holds (refusal kind
  `unknown` on both sides), for the project summary task 0 (`summary`), an undated task (`undated`), an inactive one (`inactive`), and
  `9999999999`. By design (LS:245-246 "never an error"). Then NOTHING on the page says why no slack appears: a refusal KIND is read only by
  the record (`reports/session_payload.py:295, :723`; grep of `.refusal`), and no function turns a kind into a sentence (G23 asks for ONE,
  the one a restore calls too — to write). A typo in the box looks like success.
- A valid target no drawn row leads to (the real file, target 7551: refusal "", 0 of 23 rows valued) is also silent: the count of valued rows
  per side is in the items (`slack_days is not None`) — "None of the 23 drawn tasks has a logic path to Unique ID 7551." is derivable.
- The target's name: `SlackInfo.target_name` is "" unless the target is a DRAWN row (G49); the page alone may name it from the held schedule
  (10.6 ms by linear scan at 200,000 tasks, p06). Never for task 0 (its name is the Title: 27 of 27 real .mpp, p07).
- What the box takes (A:75, :601-608; p03 B): " 4 " and "04" are 4; "+4", "4.0", "-4", "4 — Ship", non-ASCII digits and eleven digits are
  refused "The driving-slack target must be a task's Unique ID — a whole number such as 152. Nothing changed." So a list to pick from must
  carry the BARE Unique ID as the option's value and the name as its label.
- With no target, both switches can be flipped (C6, C7) and paint nothing (G39): either hide them until a target is set ("Pick a target
  to show driving slack.") or accept two controls with no visible effect. "Show the change" also paints nothing while "show driving slack"
  is off (D6: the change is drawn inside the slack run).

### 1.3 Options the 2.4.0 page already has that depend on what is loaded (for completeness; all executed in p02 / p03 F)
- "2 · Shape the slide" (title, date window): rendered only for kind slide / window; links and exports only for kind slide (M:1676-1680) —
  hidden, with NO line; MAIN's empty state does the explaining.
- Exports asked anyway: nothing loaded -> 422 "load a one-pager list first — there is no slide to export"; a schedule with no fields chosen
  -> pptx / pdf 422 with the SAME sentence (false: one is loaded; B11's census), xlsx 200 (a workbook is written); two unmapped schedules ->
  422 "load a PRIOR and a CURRENT one-pager list first — there is no slide", xlsx 200.
- The upload form's "Layout" select (M:1234-1237, in every slot's form) is read on the WORKBOOK path only (A:190, :225, :232): beside a slot
  that holds a schedule it still shows and means nothing for the next .mpp. Not a loaded-file option (it belongs to the file to come); if kept
  its label should say "Excel layout".
- Swap / Clear both / Load the example pair: always rendered. Swap with one slot empty MOVES the schedule ("Prior and current swapped", no
  toast); with nothing loaded it and Clear are silent no-ops.

---------------------------------------------------------------------------------------------------------------------------------------

## 2. THE SCHEDULE CARD from the reader's API

### 2.1 How the reader names a field ("alias first")
`FieldDef(key, label, kind, group, raw, alias)` (R:177-186). A custom field: key `ext:<FieldID>`, `raw` = the file's `<FieldName>` ("Text9"),
`alias` = its `<Alias>` or "", and `label` = `"<alias> (<raw>)"` when both exist and the alias does not already end "(<raw>)", else
alias or raw or the id (R:858-863). So the label IS alias-first: "IPT/ SUB (Text9)", plain "Text1" with no alias, and
"Compare Finish Temp (Finish1)" is not doubled (its alias already ends "(Finish1)" in the real file). Standard fields: key `std:<Name>`,
label the MS Project name; baselines `bl:<0-10>:<Start|Finish|Duration>`, label "Baseline Finish", "Baseline3 Start" (R:1321-1326).
`schedule.fields` order: the standard catalogue's order (only fields at least one task CARRIES), the baselines, then the custom fields in
the file's DEFINITION order — every defined task custom field, carried or not (R:1312-1330).

### 2.2 The swimlane candidates — `text_fields(schedule)` (R:1543-1545)
Custom fields whose `raw` is exactly Text1…Text30 (`_TEXT_FIELD_RE`, R:392; "Enterprise Text40", "Outline Code1" are NOT in), in number order.
Measured (p01 on 43 MSPDI; p07 on 27 real .mpp — same figures for the largest family):
- most on one file: 27 (the Large Test File family), 20 of them aliased; longest label 50 characters, "Schedule Integrity Check Notes (SSI
  Tools) (Text2)" (the tail "(Text2)" is the part that says WHICH field); longest field label of any kind 58, "Project Charge Numbers
  (Enterprise Project Outline Code30)".
- 7 of those 27 are defined and carried by NO task (Text2, 5, 18, 19, 23, 24, 28): choosing one leaves every flagged task out
  (executed on my file: "0 tasks drawn, 11 flagged tasks left out", each "no swimlane value"). The offer cannot tell them apart unless the
  card counts values — 98 ms for all 27 by `value()`, 7 ms in one pass over the tasks' values (p04 C); it is per render (fact 0.5), so cache it or skip it.
- distinct values of one Text field: 3 … 1,415 (Text17 "Milestone ID", one per task). Under Flag9 x Text17 the document holds 157 items in
  157 swimlanes and the slide draws 39, leaving 118 off (p08). The card's counts line should carry the SWIMLANE count (today's file card
  already does: "23 items · 5 swimlanes", M:1245-1250) so a wrong swimlane field shows at once.
- one label needs HTML escaping in the real files: "AI&T Preds (Flag16)" (4 fixtures, the 7 Large-family .mpp) — a ready-made escaping witness.
- no duplicate label and no doubled / edge space in any of the 43 + 27 files.

### 2.3 The include candidates — `flag_fields(schedule)` (R:1548-1550)
`raw` exactly Flag1…Flag20 ("Enterprise Flag1/16" are not in). Most: 16 (all aliased; longest "Path/Task Tracing Flag (Flag4)", 30). True on
0 … 186 tasks; 2 of the 16 are true on NO task (Flag14, Flag17): choosing one answers the document's note "No task of the schedule is
flagged to be drawn." (LS:93; executed). Values count as true when stored `1`, `true` or `yes` (R:1668-1670); the converter writes a flag
only when true (all 503 stored Flag1-20 values of the largest file are `1`: executed).

### 2.4 `guess_mapping(schedule)` (R:1734-1747) — never called, and it guesses nothing on real files
It picks the ONE Text field whose alias contains "swimlane" and the ONE Flag field whose alias contains "one pager" / "one-pager" /
"onepager". On all 43 tracked MSPDI and all 27 real .mpp: lane "" and include "" (p01, p07). It does select on a hand-built file whose
aliases say so (mine: "Swimlane", "One Pager" -> both keys). No code calls it: a load lands `FieldMapping()` on the Timeline (A:392) and
`reuse_mapping(...)` on Compare (A:368). If stage C uses it, use it only to PRE-SELECT the two options (the analyst still submits).

### 2.5 "Add a field" — the list, and the cap
- The list is `schedule.fields` minus what G34 withholds (Unique ID, Name, Start, Finish — "the standard fields every table shows"): standard
  fields the file carries, then baselines, then custom. On the largest file: 131 fields -> 127 offered (32 standard, 12 baseline parts — Baseline, Baseline1, Baseline9 and
  Baseline10, each Start / Finish / Duration — and 83 custom; by kind: 32 text, 31 date, 21 number, 19 duration, 17 flag, 4 bool, 3 percent); 7,419 bytes as `<option>`s (p04 C). Smallest
  files: 15-22 fields. 13 of the 27 real .mpp define custom fields NO task carries (up to 24): offered, and every value is "".
- The cap: `MAX_EXTRAS = 6` (R:259), enforced where the mapping is built (`FieldMapping.__post_init__`, R:277-282): a seventh is refused
  "At most 6 extra fields can be shown at once; 7 were chosen."; a field twice "An extra field was chosen twice; each is shown once."; a
  key the file lacks "1 of the extra fields chosen is not a field of this schedule."; a LABEL instead of a key is "not a field" (all executed, p03 A).
- Extras travel as `extra1`…`extraN` in their order, blanks skipped (A:77, :495-505). Six real extras drew: DATA drawer columns "Need date
  (Date1) · Baseline Finish · % Complete · Weight (Number1) · Text2 · Duration", first row `3/20/26 · 3/3/26 · 100% · 3 · Phase A · 1 d`.
- ON COMPARE AN EXTRA CHOSEN ON PRIOR ALONE SHOWS NOWHERE (p10): the tables take a "Prior <label>" / "Current <label>" pair per field of the
  CURRENT slot (G34), and the prior's value only where PRIOR's mapping selects the same key. PRIOR adds Date1 -> no column; CURRENT then
  selects Baseline Finish alone -> "Prior Baseline Finish" is "—" on every row although PRIOR's file stores it. The reuse at load makes the
  two mappings equal; they drift at the first per-slot edit. Either the card says so (PRIOR: "Shown only for fields CURRENT also shows.";
  CURRENT: "PRIOR does not show this field: its column is empty.") or "add a field" on Compare applies to both slots in one step (a change to
  B9's `_mapping`: one action, one undo). The lead's to rule; D5 says only "one mapping PER slot".

### 2.6 The counts line (flagged, drawn, left out)
From the document alone (so it survives a restore): selected = `len(doc.items)`; left out = the DISTINCT Unique IDs of `doc.left_out` (one
entry per (task, reason): G45 c); flagged = their sum. The largest file under Flag12 x Text9: 25 flagged = 23 + 2; Flag9 x Text9: 186 = 185
+ 1 (p04 C). The mapping's toast uses the same two numbers (A:526-533).
TRAP — "drawn" has two meanings on one page (p08): the toast says "157 tasks drawn, 29 flagged tasks left out" while the page's own notice
says "ROWS LEFT OFF THE SLIDE — 118 … 39 are drawn". `select()`'s "left OUT" and the layout's "left OFF" are distinct terms in the code
(G35); the card should not call what `select()` keeps "drawn" — e.g. "186 flagged: 157 selected in 157 swimlanes, 29 left out".

### 2.7 The left-out tasks, by name and reason (page only) — `left_out_named(doc)` (LS:293-306)
Returns `(Unique ID, name, reason)` per `doc.left_out` entry while the document holds its schedule; `()` when it does not. Executed on my
file (p03 E, live): `(6, 'ZQLEFTZQ', 'lane'), (11, 'Two reasons', 'lane'), (7, 'No dates', 'undated'), (8, 'Switched off', 'inactive'),
(11, 'Two reasons', 'inactive'), (9, '', 'nameless'), (10, 'Backwards', 'reversed'), (0, '', 'project')`. So:
- one entry per (task, reason), in REASON order then file order (R:1728-1730): a renderer must GROUP by Unique ID (task 11 is listed twice).
- the reasons' words exist once, in LS `_REASON_WORDS` (:83-90, private): "no swimlane value", "no stored start or finish", "inactive",
  "no name", "finish before start", "the project summary task". A card needs them: expose ONE function in LS rather than a second copy.
- G51's words for task 0: `left_out_named` gives it "" under EVERY reason it has; the page prints "Unique ID 0 — the project summary task",
  never "(no name)" (false: it has a name, withheld) and never the Title. A renderer that prints "(no name)" for an empty name prints that
  false line for task 0 unless it looks for the `project` reason FIRST. (The document's own sentence writes "Unique ID 0 (no swimlane value;
  the project summary task)".) A truly nameless task (9) is "(no name)" by G35 — beside the reason "no name" it reads twice.
- NO renderer exists, and "Unique ID 0 — the project summary task" / "(no name)" are in no `src` file (grep). Today the page prints the
  document's sentence only — counts and Unique IDs, under the notice title "ROWS SKIPPED" — and no left-out NAME anywhere (executed, p12). `tests/reports/
  test_schedule_task0.py` pins `left_out_named`'s "" and the document's sentence — not a page line. OWNERSHIP: B11's session-7 brief
  claims these words (briefs/B11.md "OWED TO B11" item 1) and says hiding controls is stage C's; B11 is in flight — settle who writes the
  renderer's sentence before C does.
- How long can the list be? One real mapping leaves out 186 (Flag9 x an unused Text field); `std:Active` x Text9 leaves out 54; at the cap my
  synthetic file left out 1,000 = 81 KB of markup on every answer (p06). The document's sentence caps itself at ten ("and N more", LS:81,
  :212): the card needs a cap too (and note C-M1: a region swap closes an open `<details>`).
- Cost: `left_out_named` builds a name for EVERY task on each call (LS:303): 0.7 ms at 2,126 tasks, 3 ms at 20,000, 62 ms at 200,000 —
  per card, per answer; an index built once answers in 7 ms there (p06).

### 2.8 What a RESTORE shows (no schedule held — "needs the file again")
A document restored from its PowerPoint, PDF or Excel export (p03 E; all three equal) still holds: `mapping` — the swimlane and include KEYS
(`ext:188743731`, `ext:188743752`: no label travels) and the extras' keys; `extra_fields` — the extras' LABELS ("Need date (Date1)"); the
items; `left_out` — `(Unique ID, reason)`; `problems` — the left-out sentence, word for word; `slack` whole (target, switches, the target's
name where drawn, each side's day and refusal kind); `source` (the file's name). It holds NO schedule: `left_out_named` -> `()`, and no field
list. So the restored card can print: the file's name, the counts line, the extras as plain text (no remove), the left-out tasks by Unique ID
and reason (no names), and one line (1.1). It cannot name the swimlane field or the flag by alias; their built-in names COULD be told from the
key by MS Project's fixed constants (section 4) — a table nobody has written.
A deck that lost its record: mapping `('', '', ())`, no left-out, slack `(None, False, False)`, and the note of row 1.1.

---------------------------------------------------------------------------------------------------------------------------------------

## 3. B9's FIVE OPEN ITEMS (NEXT-SESSION.md :161-166; B9.md :150-162) — the facts, and a recommendation each

1. **A schedule dropped on a slot that already held a schedule document takes neither its fields nor its target** (A:362-372; Timeline A:392).
   Executed (p03 D), and it is wider than B9's example:
   - D1 TIMELINE: a mapped schedule (two fields + one extra), next month's file dropped on it -> `mapping=('', '', ())`, "Nothing is drawn
     yet: choose the swimlane field and the include field." The Timeline has no other slot: EVERY monthly update re-chooses everything.
   - D2 Compare, PRIOR empty: the same loss. D3 Compare, PRIOR an Excel list, CURRENT holding target 4 and both switches: the new CURRENT is
     unmapped AND `slack=(None, False, False)` — the target is gone (B9's example).
   - D4 two schedules, CURRENT with its OWN two extras: the new CURRENT takes PRIOR's mapping (no extras); the sentence says "It starts from
     the PRIOR schedule's swimlane field and include flag." and does not say CURRENT's own extras went.
   - The other direction works even from a RESTORED slot (C11): CURRENT dropped beside a restored PRIOR took PRIOR's mapping keys and target.
   RECOMMEND (the lead rules; G23 and D5 name the OTHER slot only): a schedule that REPLACES a schedule document starts from THAT document's
   mapping first — `reuse_mapping(read, replaced.mapping)`, by key, where this file carries the fields — and from the other slot's only when
   the replaced one offers none; the pair's state from the other slot when it holds one, else from the replaced document. Two lines in
   `_schedule_loaded`, one undo step as today; the sentence says which it started from. Without it the Timeline card is re-filled every month.

2. **The switches in a mixed pair are refused** (A:644-647; executed C4, C5, C9). Ruling 15 hides them, so the refusal is the backstop D5
   asks for: KEEP. Two things stay true and should be known: the switches' state survives in the schedule document (C9: still on), and the
   refusal is NOT symmetric — a restored pair and a two-day-length pair accept "show the change" (1.2).

3. **`mapping` accepts Unique ID, Name, Start and Finish as extras** (executed, p03 A and p04 D). On the Timeline the DATA drawer then reads
   "Swimlane · Unique ID · Item · Type · Start · Finish · Complete · Unique ID · Name · Start · Finish" — three headings twice, the second
   Start as `3/2/26` beside the first's ISO date. On Compare: "Prior Start" beside "Prior start", "Prior Name" beside "Prior name",
   "Prior Unique ID" beside "Unique ID" — pairs that differ by a capital — and the same in the Excel export.
   RECOMMEND: refuse the four in the action too, by name (in `lodestar_schedule._check`, LS:427-442 — B2's file — so a hand-made request
   and a restore agree), and do not offer them. The swimlane field and the include flag are also accepted as extras (a "Swimlane (Text1)"
   column equal to the Swimlane column; a flag column that is "Yes" on every row): do not OFFER them; refusing is optional.

4. **A Unique ID past ten digits cannot be targeted** (`_UNIQUE_ID`, A:75). Executed: a task with Unique ID 12345678901 is read, drawn,
   valued as a row (1.00), exported and restored — and as a target answers "The driving-slack target must be a task's Unique ID — a whole
   number such as 152." (false of that file). The reader takes any integer (R:658-670); Microsoft's schema says only "Integer"
   (learn.microsoft.com/office-project/xml-data-interchange/uid-element); 2^31−1 has ten digits; the largest Unique ID in the 70 files is 7,552.
   RECOMMEND: raise the bound to 18 digits (still bounded: no huge-integer parse), so whatever the reader draws can be targeted and a list
   built from the file's own tasks can never offer an ID the action refuses. Low priority; hand-made files only.

5. **A checkbox needs its hidden "off" AFTER it — and that is only half** (executed both halves, p09). `server._form()` keeps the FIRST
   value of a repeated field (SV:496-498): `show=on&show=off` -> on; `show=off&show=on` -> off for ever; a bare unchecked box posts nothing
   and `slack` refuses "Say which driving-slack switch to set…". The studio's script keeps the LAST value (J:292-295): for a CHECKED box with
   its hidden "off" after it a browser posts `show=on&show=off` (server: on) and the script sends `{"show": "off"}` — with scripting on the
   switch can never be turned on. RECOMMEND: no checkbox. Each switch is two submit buttons (`name=show value=on|off`) or a `<select>` —
   one field, so first and last agree — which is how every on / off control of today's page is built (C-M1 section 2, its p11); pin it
   with a real no-script browser, not the tests' `_Forms` (it cannot model a checkbox: C-M1 section 2.3).

---------------------------------------------------------------------------------------------------------------------------------------

## 4. A SECOND SLOT'S MAPPING REUSED BY FIELD ID (G35's last sentence)

WHAT IS BUILT: `reuse_mapping(schedule, mapping)` (LS:309-323), called when a schedule lands in a Compare slot whose OTHER slot holds a schedule
document (A:362-372), then `adopt()` for the pair's state (LS:280-290), and one of three sentences (`_started`, A:405-421). Matching is by KEY
only. Executed, both directions (PRIOR mapped then CURRENT dropped, and the reverse; p04 B):
- the same fields: reused whole — "It starts from the PRIOR schedule's swimlane field and include flag and its 2 extra fields."
- the second file lacks one extra: "… and 1 of its 2 extra fields — this file does not carry the rest."; lacks both: "… and 0 of its 2 extra
  fields — this file does not carry the rest." (true, clumsy).
- the swimlane field OR the include flag is not defined there: NOTHING is reused — "The PRIOR schedule's swimlane field or include flag is
  not a field of this file. Nothing is drawn yet: choose the swimlane field and the include field." (it does not say which).
- the mapping is per slot afterwards: changing PRIOR's leaves CURRENT's (p04 B, p10).
- the other slot may be a RESTORED document: its keys and the pair's state are still taken (C11).

"FIELD ID" IS MICROSOFT'S OWN CONSTANT — the reader's key is `ext:` + the file's `<FieldID>`, and:
- Microsoft's PjField / PjCustomField enumerations (learn.microsoft.com/office/vba/api/project.pjfield, …/project.pjcustomfield) list
  pjTaskText1 = 188743731, Text2 = 188743734, Text3 = 188743737, Text9 = 188743749, Text10 = 188743750, Text11-Text30 = 188743997-188744016,
  pjCustomTaskFlag2 = 188743753, Flag12 = 188743973, Flag20 = 188743981, pjTaskDate1 = 188743945, pjCustomTaskNumber1 = 188743767 — the very
  ids in the MPXJ-written files (Text9 "IPT/ SUB" is `ext:188743749`, Flag12 "Prog Summ" `ext:188743973`).
- Microsoft's "Custom Field Data in XML" (learn.microsoft.com/office-project/xml-data-interchange/custom-field-data-in-xml) shows MS Project's
  OWN XML: `<ExtendedAttribute><FieldID>188743731</FieldID><FieldName>Text1</FieldName><Alias>MyLocalCustomField</Alias>…` in the definitions
  and `<ExtendedAttribute><FieldID>188743731</FieldID><Value>…</Value>` under the task, and says "all local custom field definitions are
  written". So G35's "UNVERIFIED for MS Project's own XML" is now supported by Microsoft's documentation — still not by a file MS Project
  wrote (none in the corpus): documented, not executed.
- The same page says ENTERPRISE custom field VALUES are not `ExtendedAttribute`s in MS Project's own XML (they are `<b408001>…` elements):
  the reader reads `ExtendedAttribute` children only (R:1220-1235), so such a field would be OFFERED (its definition is a task field by
  `_is_task_field`, R:866-870) and show "" on every task. Local Text / Flag fields are not affected. UNVERIFIED on a real file.

ONE ID, ANOTHER MEANING (p04 A): across the 43 tracked files 111 custom keys are seen and 2 carry more than one label —
`ext:188743731` (Text1): "Trace Log Field (Text1)" in 5 files, "Trace Log (Text1)" in 4, plain "Text1" in 4; `ext:188743767` (Number1):
"Driving Slack (Number1)" in 9, "VAR to Compare Finish (Number1)" in 4. Inside one project's versions the labels are equal (the SSI pair:
131 keys, 131 equal labels; the Hard File chain: 0 unequal). A reuse by key between two DIFFERENT projects silently carries Text1 "Trace
Log" over to a Text1 that means something else.

WHAT THE CARD MUST SHOW:
- each slot's OWN labels for its swimlane field, include flag and extras — read from that slot's file — so an id that means something else
  there is SEEN (the load sentence never names a field: no alias may enter a toast or a log label, A:17-19);
- that the fields were started from the other slot: today only the one-shot load sentence says it (gone on the next page view); a card that
  wants it lasting must derive it (equal keys in both slots), since nothing is stored;
- which extras were dropped at the reuse ("1 of its 2"): also one-shot today;
- on Compare, the PRIOR / CURRENT asymmetry of extras (2.5).

---------------------------------------------------------------------------------------------------------------------------------------

## 5. HOW BIG — tasks, lanes, fields; a `<select>` and a `<datalist>` at 2,126, 20,000 and 200,000 options

THE LARGEST REAL FILES (p01, p07): 2,126 tasks (the Large Test File family; 9.3-10.0 MB .mpp -> 23.0-23.8 MB XML, converted in 2.7-4.4 s,
dropped on a slot and answered in ~2.0 s); 131 fields (48 standard and baseline, 83 custom); 27 Text and 16 Flag fields; 33 date-kind
fields; 403 summaries; largest Unique ID 7,552; longest task name 103 characters (the Large family's names are 20-character scrambles: any
byte count on them is a floor). Swimlanes under a sane mapping 3-8; worst found 157 (2.2). Most tasks one Flag marks: 186.
What a target can be: 1,723 of the 2,126 tasks are no summary, active and dated; a summary (403) is refused `summary` (p08); `driving_slack`
costs ~3 ms a target there. Every other tracked file holds 6-145 tasks. At the caps: 200,000 tasks fit 64 MB only when lean (my 200,000
dated, flagged tasks WITHOUT links are 48.8 MB, read in 6.0 s; with links 80.9 MB — refused by the byte cap; real density is ~94 tasks/MiB, B10).

THE SMALL CONTROLS ARE FREE: the swimlane select <= 30 options, the flag select <= 20, "add a field" <= 127 options = 7.4 KB.
`text_fields` + `flag_fields` 0.04 ms; `select()` 9 ms and `document()` 36 ms at 2,126 tasks (86 / 103 ms at 200,000) — per mapping change.

A LIST OF EVERY TASK (the target picker), measured here — headless Chromium 158.0.8127.36 through `chrome_kwargs()`, 4 shared cores, one
page at a time, the option's value the bare Unique ID and names of ~38 characters (p05; out/p05_stdout.txt):

| control | options | rail markup | the same in an /api answer (JSON) | full page: response -> load | the studio's swap (`innerHTML` + layout) | the NEXT swap | opening it | DOM nodes |
|---|---|---|---|---|---|---|---|---|
| `<select>` | 2,126 | 171,551 B | 182,216 B | 116 ms | 7.9 + 6.9 ms | 13 ms | 239 ms | 12,803 |
| `<select>` | 20,000 | 1,650,072 B | 1,750,107 B | 190 ms | 60 + 87 ms | 143 ms | 1,409 ms | 120,048 |
| `<select>` | 200,000 | 16,898,074 B | 17,898,109 B | 2,705 ms | 663 + 919 ms | 1,750 ms | 7,095 ms | 1,200,045 |
| `<datalist>` | 2,126 | 153,524 B | 157,803 B | 20 ms | 4.5 + 1.8 ms | 7.5 ms | (4 keys typed: 52 ms) | 12,795 |
| `<datalist>` | 20,000 | 1,461,178 B | 1,501,205 B | 133 ms | 55 + 18 ms | 129 ms | (87 ms) | 120,039 |
| `<datalist>` | 200,000 | 14,809,179 B | 15,209,206 B | 988 ms | 582 + 263 ms | 1,645 ms | (140 ms) | 1,200,033 |
| a bare `<input>` | — | — | — | 25 ms | 0.4 + 0.7 ms | 0.7 ms | (84 ms) | 34 |

Server side, per render: writing the options costs 1.3 ms at 2,126, 15 ms at 20,000, 162-197 ms at 200,000 (p05, p06).
READ IT WITH FACT 0.5: the list is in the rail, the rail is in EVERY answer. Today's whole Compare answer for the largest pair is 97,899 B
(rail 23,328 B; p08) — a 2,126-task list makes every answer 2.6-2.9 times as large and adds ~10 ms a swap: usable. At 20,000 tasks every
answer gains 1.5-1.75 MB and ~130-150 ms; a `<select>` there takes 1.4 s to open: marginal. At the cap every answer is 15-18 MB, every
swap 1.6-1.75 s, a `<select>` 7 s to open: NOT usable. (The rail already scales with the DRAWN rows: the link picker lists them twice —
rail 72,536 B at 185 drawn rows, p08; its `pred` and `succ` selects hold 186 options and 29,214 B each, p11.)
What stays usable at any size: the typed Unique ID (the action takes it bare) with the name read back on the page (10.6 ms by linear scan
at 200,000), and a list of the DRAWN rows only — 8 KB for 100 rows, 85 KB for 1,000 (p06) — whose names are on the slide already.

---------------------------------------------------------------------------------------------------------------------------------------

## 6. SURPRISES (what the planner must not get wrong)

1. 20 of the 27 real .mpp define no Flag1-Flag20 field and 9 no Text1-Text30: under D5's offer they draw nothing. The "has no … field"
   line is the common case on the reference files, and `guess_mapping` guesses nothing on any of the 70 files.
2. A target is "set" with a green toast for a Unique ID no file holds, for a summary, an undated or an inactive task — and nothing on the
   page says why no slack appears. No kind-to-sentence function exists.
3. Dropping next month's file on a slot that held a schedule throws its fields away — on the Timeline every time — and, beside an Excel
   list, the target with them (open item 1).
4. The checkbox trap has two halves that contradict each other (server first value, script last value): no checkbox.
5. Unique ID / Name / Start / Finish as extras make duplicate column headings ("Prior Start" beside "Prior start").
6. On Compare an extra chosen on PRIOR alone shows nowhere, and CURRENT's extra shows "—" for PRIOR unless PRIOR selects it too.
7. "Drawn" means two things on one page: 157 "drawn" by the toast, 39 "drawn" by the slide's notice.
8. Two unmapped schedules are page kind `unusable` and one loaded Compare slot is `empty` — yet fields are chosen and a target can be set
   there: the card and the section cannot hang on the page's kind.
9. "Show the change from PRIOR" has NO backstop in a two-day-length pair: the action accepts it and every change cell is "—".
10. The delta basis has no backstop at all: a `basis` field is ignored in silence today.
11. A task list in the rail is paid on every answer: fine at 2,126, 15-18 MB and 1.7 s a swap at the 200,000-task cap.
12. The same field id means different things in different projects (Text1: three labels in the corpus): the reuse by key is silent about it.
13. B11 (in flight) claims the left-out words and the "not held" sentence; no renderer exists for either. Re-read after B11 lands.

## 7. UNVERIFIED
- A HEADED browser: every browser figure is headless Chromium on a shared 4-core box; the `<select>` popup time is the click's own
  duration there, and whether a `<datalist>` popup of 20,000+ suggestions is usable under typing was not seen (only that 4 keys land).
  Firefox, Safari, a real analyst's laptop: not run.
- MS Project's own "Save As XML": documented by Microsoft (section 4), not executed — no such file here. Enterprise custom fields
  (values outside `ExtendedAttribute`): by reading the documentation and R only.
- Whether MPXJ writes a DEFINITION for every used Text / Flag field of a .mpp: in the 43 tracked MSPDI no task value sits under an
  undefined FieldID (my own scan of the XML, beside the reader's note R:1395-1399), the 27 converted .mpp raised one reader note in all
  (on "Jacked up Schedule 2.mpp", whose MSPDI twin's one note is about blank rows; that note's text was not kept), and the un-aliased,
  used Text1 / Text6 / Text7 of the largest file are defined — not read in MPXJ's source.
- MS Project's largest Unique ID (2^31−1 assumed): Microsoft's page says "Integer" only.
- The proposed lines' wording: mine, shown to no one; no line was rendered or measured for width in the 320-px rail.
- B11's final words and whatever it changes in `_slot_info`, the file card, the notices: this map is of 0fa9be0a.
- Not read whole: B9fix.md, B8.md, B6.md, B4.md, B3.md (G51.md, B10.md, B2.md grepped for the card).
- The four-schedule bound's "not held" state was not reached by my probes (B10's and B11's): I rely on the same `schedule is None` branch.
- A native .mpp through the page's own route (bridge + Java) was not run by me: p07 used the documented converter command; p02-p10 MS Project XML.
