# REVISION-C — what fell in the stage-C plan's attack, and how the reviser ruled

Reviser C-revise, session 7 (A173), 2026-12-04, 21:11Z-21:59Z (`date -u` read at each end). B = `/tmp/claude-0/s/145695053445/scratchpad/build`.
The plan: `$B/plan/STAGE-C-PLAN.md` and its briefs, rewritten IN PLACE. The attacks: `$B/plan/attack-law1.md` (SKC1-01 … -10),
`attack-law2.md` (SKC2-01 … -10), `attack-arch.md` (SKC3-01 … -17). The reviser's notes: `$B/notes/C-revise.md`; its scratch:
`$B/scratch/C-revise/` (`rerun/` holds every probe's output as run again; `r1_…`, `r2_…` and `plug/rev_patch_plugin.py` are its own).

**How each finding was ruled.** Every EXECUTED finding was RUN AGAIN by the reviser — the skeptic's own probe, unedited, against
`$B/wt/Cmaps` (`0fa9be0a`; `git status --short` there: 0 lines after the last run) — and its output compared with the recorded one;
every finding BY QUOTATION was read again in the file it quotes. Where the tree has moved since (the MAIN tree stands at `9c7c25f4`:
B10fix and B11 carried in at 21:07Z / 21:09Z), the code a finding rests on was read on the main tree too. Nothing in any tree was edited.

**Counts: 37 findings — 37 ACCEPTED, 0 refuted whole.** Five are accepted with a clause set aside or a different correction than
the skeptic's first proposal (marked ◐). No finding blocks stage C. The three that matter most:
1. **SKC2-03 with SKC2-02 and SKC2-01** — ruling 16 showed 465 figures whose rule nothing on this machine verifies, held to an oracle
   whose UNIT the plan had wrong, and asked the operator about two confounded rows. Now: a figure is SHOWN only where the two
   candidate rules agree (8,778 of the 9,259 stored rows), the rest are refused by name until the operator's check; the oracle is
   compared in its own unit; the check asks seven cells and says what each answer does.
2. **SKC3-07 / SKC1-02 with SKC3-04** — two states the briefs BUILT had no way out on the page (a switch ON and hidden), and "set" and
   "clear" posted the same bytes. Now: ruling 15 hides only what turns an option ON or sets it; OFF and clear stay wherever a document
   holds the state; the target is cleared ONLY by `action=clear`.
3. **SKC3-02 with SKC3-14** — an auto-submitting select wrote an undo step per arrow key and DROPPED a choice made while a call was in
   flight; and a mapping form was a snapshot that undid another tab's change. Now: a keyboard change commits on blur or Enter, a
   submission made while busy is queued, and `mapping` keeps a field that is absent (measured: no existing pin moves).

## 1. Law 1 — `attack-law1.md`

| id | ruling | checked again by | what changed |
|---|---|---|---|
| SKC1-01 | ACCEPTED (the Edge half stays UNVERIFIED: no Edge here) | `p4_static.py` run again: identical (no `translate`, no `notranslate`, no `writingsuggestions` on the page). Microsoft's page read again through the Microsoft Learn search tool (a generic query): "By default, the Include related matches in Find on page feature …", "sends the text of the webpage, your search terms, and a service token", "aren't available when using InPrivate browsing" — as quoted; the policy `RelatedMatchesCloudServiceEnabled` exists (release notes, version 118) | Plan 2.1 (4) no longer says "Nothing reaches the network"; (5) adds `translate="no"`, `<meta name="google" content="notranslate">`, `writingsuggestions="false"`. `web/lodestar_shell.py` gets an owner (NEW sub-stage **C1c**). Operator question **O6** (which browser, managed?). Stage F's sentence; the test build checks Ctrl+F and the translate bar |
| SKC1-02 | ACCEPTED | `p2_hidden_vs_refused.py` A, B: identical (change ON across two day lengths reached with no refused step; both switches ON with no target; the Excel export still says so). `_slack` read on main: a mixed pair refuses OFF as well as ON | Plan 2.2: hidden = what turns ON or sets. C6: a switch that is ON always shows its words and its [Hide]. C2b A4: OFF accepted wherever a document holds the state, a mixed pair included (B9 item 2 becomes "refuse ON only": **L8**). C0's registry gains the three states now. One finding with SKC3-07 |
| SKC1-03 | ACCEPTED | `p1_post_surface.py`: identical (no name read back today for an undrawn target; no `mapping` call reaches an inactive, undated or reversed task's name) | Plan 2.1 (2) says stage C WIDENS what a POST reaches, by two named readers; C10 proof 4 gains the POST half with sentinels. No narrowing (G49 ruled: the page may name the target) |
| SKC1-04 | ACCEPTED | `p3_browser.py` part B (Chromium 158): identical but for the port — the other origin's `<img>` is blocked from READING and still takes the one-shot sentence. `_gate` read on main: a GET is held to the Host gate only | C1a: a GET a browser marks as from another origin, and not a top-level navigation to a document, is refused before `_consume` (**L19**; a header-less client still can: named in 2.1 (4)) |
| SKC1-05 | ACCEPTED (by reading; nothing of it is built) | `reports/session_payload.py` :625-668 read on Cmaps and main: the slack's reader refuses an unknown refusal, a note kind outside its set, a count that is no whole number ≥ 1, refusal with notes, a name for an undrawn target | C8's refused-by-name list gains five rules and a test through each restore door with the page GET after it; C4's notes function is total over what the reader lets through |
| SKC1-06 | ACCEPTED | `p4_static.py` B-D: identical (`html.escape("Area & Team")` equals its `quote=False` form; an unquoted `value=std:Actual Finish` parses short; today's sinks are sound) | C0's alias is `Area & "Team" <b>'s`; C-COMMON rule 5: every attribute that carries a key, a label or a name is QUOTED and escaped with quotes; C5a's forms are tested with keys that hold a space and a `%` |
| SKC1-07 | ACCEPTED | `p3a_print_redfirst.py` (Chromium, print media): identical — closed today by one CSS rule, red under the forced-visible mutant | C5a lands the print pin with the first page-only name; C-COMMON: no `visibility` on a new class; C10 proof 4 walks the print |
| SKC1-08 | ACCEPTED | `p2_hidden_vs_refused.py` C: identical (form door keeps FIRST, JSON door LAST). `_json_body` read on main (`json.loads`) | C1a: a JSON body that names a field twice is refused by name; 2.4 says "the form door" |
| SKC1-09 | ACCEPTED (its `localhost` → `::1` line stays UNVERIFIED: no IPv6 here) | O1 and C-M2 §9 read again ("no record shows the operator accepted it … Limit (3) is where acceptance would first be asked for": `maps/C-M2.md` :332-338) | O1 now ASKS for the acceptance (b1 / b2); 2.1 (4) adds "load a file of its own" and "take the sentence owed to you"; the `::1` check joins the test build's list |
| SKC1-10 | ACCEPTED | CONTRACT G35 read again: nine properties and the project Name | C0's fixture sets all nine, the project Name, a task's Notes and the ALIAS of a field nobody selects |

## 2. Law 2 — `attack-law2.md`

| id | ruling | checked again by | what changed |
|---|---|---|---|
| SKC2-01 | ACCEPTED | `p03_unit_on_twins.py <java/out>`: identical — declared 600 on a 480 calendar stores 3840 for 480 minutes; the plan's `stored / 10` rule is RED on five of ten converter-written files while LODESTAR's figure is the converter's own days on all ten. `J1Unit.out` read (Java not run again) | C3 compares in the stored element's OWN unit and asserts the population's unit facts; converter-written twins join as embedded bytes (never as `<Project>` files under `tests/fixtures`: `tests/lodestar/test_lodestar_schedule.py` pins that corpus at exactly 29 — read by the reviser); the Java sources are kept beside the brief. "to the minute" leaves the plan and stage F's sentence |
| SKC2-02 | ACCEPTED | `p04`, `p08`, `p09`: identical (both of UID 14's figures are exact ties; MS Project's own Duration is not the task-calendar count on UID 94 or UID 14; clean rows exist only in the Large Test File family) | **O2** rewritten: seven cells, each with what its answer does, a third outcome included; C3's test of six named rows pins the CONVERTER's figures and is renamed |
| SKC2-03 | ACCEPTED — the plan's default CHANGES | `p09`, `q4_projcal`'s figures re-derived by the reviser's own `r1_default_population.py`: own-calendar rows whose two counts differ 465, elapsed rows 5, rows across a disputed recurring day 11, overlaps 0, SHOWN 8,778 of 9,259 | Plan 2.3 and C3: a figure is shown only where the task's own calendar and the project calendar count the same; kinds `own_calendar` and `elapsed` refuse the rest by name. ONE constant flips it when O2 is answered (**L2**) |
| SKC2-04 ◐ | ACCEPTED, corrected the skeptic's SECOND way | `p10_pair_by_key.py`: identical (`'Prior Forecast Finish (Date1)'` heads PRIOR's "Contract Finish" value) | C7: each side's column is headed by ITS OWN document's basis label — no pairing by key at all for ruling 16; C9 loses the "same date" line. B6's extras have the same defect: **L14** (default: C7 pairs an extra on key AND label) |
| SKC2-05 | ACCEPTED (note) | `p03.out` row C: declared 480, calendar's day 600 | C7's one note also names a document's two days where they differ |
| SKC2-06 | ACCEPTED (note) | `J2Default.out` read; the reader on that file gives no declared day | C3: a file that declares no day has no figure at all (kind `day`), said once; never the calendar's day in silence. The same fallback under G35's duration extras goes to the lead (plan §6) |
| SKC2-07 | ACCEPTED (note) | `p04.out`: 197 exact ties, 115 where half-even differs, the "three rows" one pair of instants | C3 pins the tie count and names the three by that fact; stage F says the rounding is LODESTAR's own |
| SKC2-08 | ACCEPTED (note) | `p15_same_date.py`: identical (35 rows print one date twice beside a non-zero figure) | C9's line under the picker says the figure counts between the TIMES the two dates hold; stage F limits the converter claim to Baseline Finish |
| SKC2-09 | ACCEPTED | `p14_recurring_hole.py`: identical (2.00 d shown for 1.00 d beside one unrelated dated day off) | C3's `recurring` is the MEASURED rule: every date the rule gives inside the span must have its dated entry; a recurrence type the count cannot expand refuses |
| SKC2-10 | ACCEPTED (note) | `p12`, `p13`, `p13b`: identical (Thanksgiving: Occurrences 8, nine dates written; 11 compared rows cross one) | The same kind refuses a span that holds a date of such an exception; O2 gains one look; the lead is told the day is in the slack's ruler and the product's CPM too (plan §6) |

## 3. Architecture and UX — `attack-arch.md`

| id | ruling | checked again by | what changed |
|---|---|---|---|
| SKC3-01 ◐ | ACCEPTED; clause (c) set right | `p01_views_noscript.py`: identical (scripting off: ONE rendering for four seeded views). On main the view select is `ls-view ls-js-only` — already hidden with scripting off, so no control is left to "list" | Scripting off is rendered and swept in Dark ONLY; C0's sweep asserts the view took (`dataset.theme`) |
| SKC3-02 ◐ | ACCEPTED on both executed defects; its WCAG 3.2.2 clause is not relied on | `p02_auto_select.py` (small, SSI), `p02c_dropped.py`: identical (3 arrow keys = 3 steps; two choices, ONE call, no toast). `act()` read on main: `if (view.busy && action !== "preview") return …` | C1b: a pointer choice commits at once, a keyboard change on blur or Enter; a submission made while busy is QUEUED (the latest per form), never dropped |
| SKC3-03 | ACCEPTED | `p03_focus.py`: identical (focus: BODY after a chip's remove and after [Show]; two buttons named "Show") | C-COMMON rule 5: a stable `id` on EVERY control, `data-ls-focus-next`; C1b's `swap()` puts focus on the named neighbour; each button says what it acts on; C10 proof 6 walks by keyboard |
| SKC3-04 | ACCEPTED | `p04_required_noop.py` 1-2: identical (the browser posts NOTHING for the empty set form; the reader's body for it is the clear's) | C2b A7: `target` clears ONLY on `action=clear`; absent or empty is refused by name. `required` is a courtesy. C0's reader states "this press posts nothing" and the browser twin proves it by a no-request wait. Wave-1 tests send `target=` AND `action=clear`, right before and after C2b |
| SKC3-05 | ACCEPTED | `p04_required_noop.py` 3-4: identical (a form posted as it stands: 303, no step, no word) | C10 proof 2 names THREE outcomes; a no-op is silent and the session identical (**L15**) |
| SKC3-06 | ACCEPTED | `p05_controls.py`, `p05b_drawer_heads.py`: identical (four visible controls no form owns; the drawer is in the no-script document, hidden; one rule shows it). `.no-js [data-ls-jsonly]{display:none!important}` is the standing convention on main | C1c marks the four and lands the drawer's rule; C0 writes the fourth structural rule and C5a lands it over every state; 2.4 says "the slide is not painted; the tables are shown"; C10's population is every visible control |
| SKC3-07 | ACCEPTED (one finding with SKC1-02) | `p06_stuck.py`: identical | as SKC1-02; C6's two tests are renamed; C10's census has two rows per switch |
| SKC3-08 | ACCEPTED (note) | `p09_excel_lines.py`: identical (+186 / +216 px on an Excel-only Compare page) | A page that holds NO schedule says it ONCE under the lists; per-slot and per-pair lines only where a schedule is held. Hooks fixed in C-COMMON: `data-ls-option`, `data-ls-stands-for` |
| SKC3-09 | ACCEPTED | `p17_tour.py` run again and its picture LOOKED AT (the tour stands over an unmapped schedule, "STEP 2 OF 7", the toast behind the scrim); `maybeAutoTour` read on main: unchanged; `kind` IS a key of the state answer | C1b: the tour starts by itself on the first SLIDE of a session. No eighth step (**L18**). Demos and palette: "not touched, on purpose" (plan §6) |
| SKC3-10 | ACCEPTED (note) | grep on main: `ls-card` is two elements and four rules; `ls-chip` is the link's kind chip; `ls-plain`, `ls-sched`, `lsFields`, `lsSlack`, `data-ls-auto`, `data-ls-keep`, `data-ls-option`, `data-ls-stands-for`: free | The card's class is `ls-sched`, a chip's `ls-field-chip`; C0 re-runs the census on its worktree |
| SKC3-11 | ACCEPTED (note) | `p18_drawn_word.py`: identical ("204 tasks drawn" over a slide that places 134). The toast's two pins are in C2b's own test file (grep on main) | C2b: the toast says "selected"; **L17** |
| SKC3-12 ◐ | ACCEPTED; its token figures are UNVERIFIED | arithmetic done again (C5: 9 × 4 × 2 × 2 = 144 images; C6 128; C9 96). The wall's numbers are the repository's memory note "session-context-wall-measured" (testimony; read by the reviser) | C-COMMON "Rendering": a stated budget — at most 2 × (states) + 4 images LOOKED AT; the rest saved for the sweep and the verifier. C5 is cut in two (C5a, C5b) and so are C1 (a, b, c) and C2 (a, b) |
| SKC3-13 | ACCEPTED | `p24_drop_on_card.py`: identical (a file dropped on the card posts nothing) | The card carries `data-ls-drop`; C1b routes a drop on a zone that is not a form through its slot's form, by a fixed table of ids |
| SKC3-14 ◐ | ACCEPTED; the reviser took option (b), not the skeptic's default (a) | `p20_stale_form.py`: identical. The reviser's own measurement: "an ABSENT mapping field is KEPT" put into `_mapping` in memory (`plug/rev_patch_plugin.py`), ten test files: "218 passed in 33.08s" + "209 passed in 35.32s" — NO existing pin moves (not run: B11's words file, the browser files) | Plan 2.4, C2b A8: `mapping` keeps what a body does not name; `add=` / `remove=` for one extra. The hidden-whole-mapping helper, its structural test and "a form that omits the basis clears it" are GONE. NOT attacked by a skeptic: **L13** says how to go back |
| SKC3-15 | ACCEPTED (note; by reading) | C9's brief and section 5 read again; NEXT-SESSION names no owner for ruling 17's list (grep) | O3 and O5 are put to the operator BEFORE wave 2; O4's option (a) says the number is NOT seen on the PowerPoint or PDF; O1 says the target is typed; ruling 17's edge cases go to stage E (tests) and F (the list); "selected" is L17 |
| SKC3-16 | ACCEPTED (ten notes) | `p21`, `p23` (picture looked at), `p19`, `p22`, `p27`, `p25`, `p26` run again: identical but for timings; (c), (f), (j) read on main; (g) counted on main: 0 hex, three `rgba(0,0,0,…)` | (a) the box's pattern takes edge white space; (b) the select's `title` and a line under it carry the full label; (c) the log names the KIND of field change (**L16**); (d) `#lsSlack` stands directly under "1 · The two lists", each card is a `<details open data-ls-keep>`, one more size (1152 × 720), the focus ring measured; (e) the reader: a disabled button is "no press", no control uses `form=`; (f) NOT built, said in §6; (g) the colour test types its three exceptions; (h) one hidden field and a nameless button; (i) to stage E, with the numbers; (j) `SCHEDULE_HELP` and the 64 MB sentence get an owner (C5b) |
| SKC3-17 | ACCEPTED | the named test run alone: "1 passed in 1.18s" without, "1 failed in 0.23s" with A1 in memory (`plug/skc_a1_plugin.py`); the test is the same text on main | C2b: it MOVES BY NAME — its second half becomes a FIRST drop on a fresh session; A1's own test pins the replacing drop |

## 4. Not from a finding — what the reviser added, and why

- **B11's hand-over to stage C** (`notes/S7-lead.md`, 21:11Z — after the plan was written): a HALF-MAPPED pair draws a Compare slide.
  Run again (`r2_half_mapped.py`): fields chosen on PRIOR only → kind `slide`, "0 slipped … 4 removed", and the PowerPoint, the PDF and
  the Excel export all leave (200) saying so. The plan's L9 default ("C changes no comparison") let a false comparison leave. Now the
  default is: while a slot's schedule waits for its fields the pair holds no compared row — no Compare slide, no PowerPoint, no PDF,
  and a workbook that carries no comparison (C2a's gate; **L9**, the lead's to confirm).
  And "an unmapped schedule's page still offers template / example / Excel help": C5a's main column points at the card alone.
- **The "Layout" select beside a schedule** (C-M4 §1.3, never assigned): C1c labels it "Excel layout".
- **A mapping whose swimlane or flag is outside the offer** (law1's "seen, not my lens"): the select carries an option for the value in
  force (C2a's fact, C5a's markup); under L13 changing one field no longer touches the other.
- **Three new sub-stage cuts**: C1 → C1a (server) ∥ C1b (script) ∥ C1c (the page's hygiene) — no file shared, all group 1; C2 → C2a
  (facts and the pair's gate) then C2b (actions), back to back in ONE worktree; C5 → C5a then C5b. Eleven sub-stages became
  fifteen (`C1.md`, `C2.md` and `C5.md` are now pointers); six groups: {C0, C1a, C1b, C1c, C2a → C2b, C3} → {C4, C5a} → {C5b, C7, C8}
  → C6 → C9 → C10.
- **The gate of L9, measured before it was written into a brief**: answering `None` while a schedule waits reddens two B4 pins (an
  unmapped pair's WORKBOOK must still be written and round-trip): "2 failed, 443 passed in 65.11s" (`plug/rev_gate_plugin.py`). The
  shape C2a builds — the pair compared with the other side's items withheld, so no compared row — : "445 passed in 68.35s", and the
  half-mapped pair is `unusable`, its PowerPoint and PDF answer a sentence, its workbook is written (`r3_half_mapped_gate2.out`).
- **B11's census reads the SOURCE** (read on main: `_STEM`, `TABLE`): a string literal with "row", "column", "sheet", "skipped" or
  "usable" in a sentence module needs a table entry in a file stage C gives to nobody. The plain lines the plan and the maps proposed
  were reworded without those words (C-COMMON rule 9); the one exception — an entry for a sentence about an Excel list — is named.

## 5. Attacked by the reviser and HELD (so nobody re-runs it)

- **The reviser's own designs, each measured in memory before it went into a brief** (QC-3: the revised plan is a plan):
  "an absent mapping field is kept" — 427 of 427 existing tests green (L13); the gate of L9 in its second shape — 445 of 445; C1a's GET
  rule — 215 + 104 green, 0 of 1,855 GETs refused (`plug/rev_getgate_plugin.py`); a switch turned OFF in a mixed pair needs no change
  under the action (`r4_switch_mixed.out`). 191 NEW test names in the briefs collide with no test of the main tree, and the 30
  existing names they cite as pins all exist there (a script over the fifteen briefs and the plan).

- Every executed finding reproduced: 13 law2 probes, 5 law1 probes, 22 arch probe runs and one plugin test — byte-identical outputs but
  for ports and timings. No skeptic was caught wrong on a fact.
- The anchors the briefs name resolve on the MAIN tree (`9c7c25f4`), B11 in: `_list_section`, `_two_lists_section`, `_slot_info`,
  `rail_region`, `timeline_model`, `compare_model`, `_data_drawer`, `_compare_rows`, `studio_state`, `TOUR`, `SCHEDULE_HELP`; `_check`,
  `reuse_mapping`, `document`, `remap`, `retarget`, `switch`, `adopt`, `left_out_named`, `_REASON_WORDS`, `compare_waits`,
  `timeline_waits`, `not_held`; `VALUES_WIDTH`, `VALUES_HEADERS`, `_values_row`, `_values_of`, `_list_record`, `schedule_from_record`,
  `_schedule_settings`, `_schedule_from_sheets`; `CompareRow`, `CompareDoc`, `same_slack_day`, `slack_day_note`, `SLACK_HEADERS`,
  `compare_tableset`, `compare_json`, `onepager_tableset`; `_FORM_ROUTES`, `_LANDING`, `LodestarServer`, `_gate`, `_json_body`.
  (`nothing_drawn` is `reports/onepager.py`'s, `NOTE_KINDS` `reports/schedule_slack.py`'s, `_calendar_fields` the TEST's.)
- The archive holds 59 members on main (`test_the_archive_holds_exactly_59_members_…`): C3 says 59 → 60 unless #753 moves it first.

## 6. UNVERIFIED by the reviser

- Microsoft Edge itself (SKC1-01), a page from the internet against SKC1-04, `localhost` → `::1` (SKC1-09): nothing here can run them.
- MS Project itself: every line of O2.
- The token cost of a picture (SKC3-12): the image COUNTS are arithmetic; the cost per image is a formula nobody measured here.
- L13 ("absent keeps") against B11's words file and the browser files: not run (the words file is not in `wt/Cmaps`, and the main
  tree was under the lead's regression set). C2b runs it first.
- The Java probes (J1, J2, J3) were read, not run again; the twins they wrote were read by the tree's reader again (`p03`).
- That the fifteen briefs each fit one agent: an estimate, as before — smaller than it was.
- B11fix and B7bfix (wave 6, in flight at 21:11Z): stage C starts from the head the lead names, with them in; every anchor is a NAME.
- From the repository's memory notes, and how they were used: "session-context-wall-measured" (for SKC3-12's budget, as the skeptic
  used it) — testimony; nothing in the notes asked for an action.

CLOSED 21:59Z (`date -u`), 2026-12-04. Nothing in any tree was edited by the reviser; `git -C $B/wt/Cmaps status --short`: 0 lines.
