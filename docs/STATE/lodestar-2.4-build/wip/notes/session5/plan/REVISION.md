# REVISION — the reviser's ruling on attacks SK1 and SK2 (LODESTAR 2.5.0, stage B plan)

Reviser RV, 2026-12-04. Tree `/home/user/Schedule-Manipulation-Analysis-Tool-Experiment`, branch
`claude/nice-fermi-vwsjau`, HEAD `a50eca76` (clean before this work). Inputs read: PLAN-COMMON.md, CONTRACT.md,
STAGE-RULES.md, STAGE-B-PLAN.md, briefs B0-B11, `attack/SK1.json`, `attack/SK2.json`.

Method: each finding is testimony. Its reproducer was RUN again, or the lines it cites were READ again, before any
verdict. A remedy that differs from the attacker's says so ("remedy: the reviser's"). Probes and scratch copies:
`/tmp/claude-0/s/681654402863/scratchpad/plan/rv/` (`probes/`, `progid/`, `neg/`, `compobj_census.txt`); pristine
copies of the three edited documents: `rv/CONTRACT.before.md`, `rv/STAGE-B-PLAN.before.md`, `rv/briefs.before/`.

**Result: 21 findings, 21 ACCEPTED, 0 rejected**, plus one finding of the reviser's own (RV-01, folded into SK2-04).
Two new OPERATOR questions: G49 and G50. The operator's ask and rulings 1-11 (CONTRACT lines 22-86) are untouched:
their sha256 is `ecb9a488…ce43` before and after, and every `git diff` hunk starts at line 194 or later.

Files changed:
- `docs/STATE/lodestar-2.4-build/CONTRACT.md` (169 lines in, 47 out; not committed);
- `plan/STAGE-B-PLAN.md`;
- `plan/briefs/B1.md` to `B11.md` (B0 is unchanged);
- this file.

---

## SK1 — the cut between sub-stages

**SK1-01 (major) — the alt text's `shape` and `percent` cannot come from the layout. ACCEPTED.**
- Evidence:
  - I re-ran the attacker's sandbox, with two fields added to `Placed` and `PlacedCompare`. The three census tests
    gave "3 failed in 1.42s"; on the tree they give "3 passed in 0.59s". The three tests are
    `test_onepager_date_runs.py::test_added_2_4_is_exactly_what_both_placed_items_gained_after_their_last_field`,
    `::test_the_layout_json_carries_the_new_keys_on_every_item`, and
    `test_onepager_window.py::test_without_a_window_the_slides_are_the_pristine_slides`.
  - `dataclasses.fields` counts 35 fields in `Placed` and 53 in `PlacedCompare`; neither has a percent or a shape.
  - `pptx.py:1323` is the painter's signature; `:1419-1432` and `:1671` are the item descriptions.
  - `onepager_actions.py` holds the painters' only two callers: `onepager_pptx` at `:820-853` and `compare_pptx`,
    whose painter call is at `:909`.
- Remedy (the reviser's):
  - The two export actions build a per-item facts mapping from the DOCUMENTS (Unique ID, plus the side on Compare →
    `shape`, `percent`).
  - They hand it to the painters as a NEW keyword. Its default is None, so every byte stays as today.
  - G43 holds.
  - Rejected: the painter parsing its own payload (that would be a second reader of the record), and `ADDED_2_5`
    in stage B.
  - A corollary I read myself: `Placed(...)` is built from the stored dates (`onepager.py:3393`). So B3 must keep
    `Placed.start` and `Placed.finish` stored, and B5's fallback restores the stored start.
- What changed:
  - CONTRACT G27.
  - The plan: the B3 and B5 blocks, the ownership rows (pptx.py and onepager_actions.py for B5), and QC-3 row 28.
  - The briefs: B3 (task 8 and a test); B5 (OWN, task 2, the tests, MUST HOLD, the gate).

**SK1-02 — "notes (page only)" breaks the round trip. ACCEPTED.**
- Evidence (re-run):
  - r1 finds 0 non-empty notes in 730 tables over the 29 files.
  - Blind spot 6 (a path across a summary task) gives a note, and the record loses it.
  - r7: 3 of the 29 files carry reader notes (`Schedule.notes`; counts and times only, `_notes` `:1249-1336`).
  - The notes are built from two counts (`schedule_slack.py:416-439`).
- Remedy (the reviser's):
  - B1 adds `SlackTable.note_kinds`: (kind, count) pairs, kinds `calendar` and `summary`. Today's sentences are
    built through ONE function, so stage A's text pins hold.
  - `SlackInfo.notes` becomes those pairs. They are carried as `slack.notes` whenever a target is set, and restored.
  - A document's `problems` and `notes` are ONE function of what the record carries, and B4's restore calls the
    same function.
  - The reader's `Schedule.notes` stay the page's alone.
  - Alternative, for the lead: carry the reader's notes too, as counts.
- What changed:
  - CONTRACT G23, G24 (keys and the round trip), G26 (settings rows), G38.
  - The plan: B1, B2 and B4, the ownership row for `schedule_slack.py` (B1, additions), and QC-3 row 29.
  - The briefs: B1 (OWN, tasks 3 and 7, tests, mutants, gate), B2 (tasks 3 and 5, tests), B4 (task 2, round trip,
    tests).

**SK1-03 — the Title marker is `_record`'s, not the painter's. ACCEPTED.**
- Evidence (re-read): `_record` (`onepager_actions.py:720-735`) builds the settings. `_settings_descr`
  (`pptx.py:858-861`) only serialises what it is handed.
- What changed:
  - CONTRACT G27.
  - The plan: B4 writes the marker; B5 tests it through the deck. Also the ownership row and QC-3 row 30.
  - The briefs: B4 task 2b and its test; B5's OWN line and task 2.

**SK1-04 — G35's carrier grep was absent from the later sub-stages' gates. ACCEPTED.**
- Evidence: I re-read the gates of B6, B9 and B11. Each writes into a carrier (columns, the target, sentences), and
  none ran the grep.
- What changed:
  - `test_deck_fallback_schedule.py` is now MUST HOLD in the gates of B6, B9 and B11 (plan and briefs).
  - QC-3 row 31.

**SK1-05 — the released readers do not restore a record-less deck "without a word". ACCEPTED.**
- Evidence: I re-ran r8 under Python 3.10 with `-I` on 2.2.1 and 2.4.0, with the archives' checksums verified.
  - Both print a GENERIC sentence: "Rebuilt from the deck's shapes — its record was gone — …".
  - The one-day task 103 comes back as a DIAMOND.
  - Milestone 104, which starts earlier, comes back as a BAR.
  - Names are kept unless most of them read as dates.
- What changed:
  - CONTRACT G27 and assumption 8's row.
  - The plan's B5 runs (two rows re-measured on REAL exports) and QC-3 row 32.
  - Brief B5, task 6.

**SK1-06 — G28's account of the product's milestone was incomplete. ACCEPTED.**
- Evidence (re-read): five views.
  - At the START: the main Gantt (`app.js:604-609`), the trace timeline (`app.js:1170-1176`) and the SRA grid
    (`sra_grid.js:277-279`).
  - At the FINISH: `path.js:587-591` and `driving_path.js:189-194`.
- LODESTAR agrees with the path views. Where each view lands on screen is UNVERIFIED (nothing was rendered).
- What changed: CONTRACT G28 and its UNVERIFIED list; QC-3 row 33.

**SK1-07 — the duration extras differ from the product's figure. ACCEPTED as a NAMED Law-2 exception.**
- Evidence (computed): 1.88 against 1.9, 1.04 against 1.0, and 6.25 against 6.2.
  - The product computes `round(minutes / per_day, 1)` on a float (`web/driving.py:314-316`), which rounds half to
    even.
  - LODESTAR's `display()` uses the declared day, 2 dp, half-up on a Decimal.
- What changed:
  - CONTRACT G35.
  - The plan: B2 (the value and its test) and QC-3 row 34.
  - Brief B2, task 3.
  - **STAGE-RULES' Law-2 line must name the exception. That edit is the lead's**; the reviser does not own the file.

## SK2 — Law 1, the edges, and process

**SK2-01 (blocker) — an undrawn target's name leaves the machine. ACCEPTED; it becomes OPERATOR flag G49.**
- Evidence (re-run): exit 0. A task `select()` left out is a valid target, and its sentinel name is what G23's
  `target_name` would carry into the record, the Excel settings and the legend. Ruling 11 lets a left-out task leave
  by count and Unique ID only.
- Default stage B builds: the name leaves only while the target is a DRAWN row of that document (drawn implies named
  on the slide already). Otherwise every carrier and the legend say "Unique ID N", and the page may name it from the
  held schedule.
- What changed:
  - CONTRACT G23, G24, G26, G38, D6 and the new G49.
  - The plan: B2, B4 and B5, and QC-3 row 35.
  - The briefs: B2 (task 5 and a test with a mutant), B4, B5 (census), B9 and B11.

**SK2-02 — "left off … named in exports today, rightly" crossed two terms. ACCEPTED; it becomes OPERATOR flag
G50.**
- Evidence (re-read):
  - Ruling 8's paragraph (operator section, line 75) asks after "the names of flagged tasks left off the slide"
    under G35's rule for tasks left OUT. Ruling 11 answers for left-OUT tasks.
  - The left-off builders (`onepager.py:3354-3365`, `left_off_note` at `:1727-1735`, and `pptx.py::left_off_text`
    at `:1121-1137`) send lane, name, dates and "row N".
- Default stage B builds: today's behaviour. A narrower default would drop rows from the record and the Excel
  export, and a restore would then rebuild a different slide. The one change is that a schedule's line says
  "Unique ID N", never "row N" (G48).
- The operator's paragraph is NOT edited.
- What changed:
  - CONTRACT G35 and the new G50.
  - The plan: B11 (the census includes a slide that leaves rows off) and QC-3 row 36.
  - Brief B11, task 5b.

**SK2-03 — a Ctrl+C leaves a copy of the schedule on disk, unnamed. ACCEPTED.**
- Evidence (re-run, `rv/probes/p_ctrl_c_leftover.py`, with `rmtree` a no-op): the folder stays on disk and the only
  output is "LODESTAR stopped.".
- Cause: `main()`'s `finally` (`__main__.py:160-173`) discards `stop()`'s return.
- Remedy:
  - `main()` prints each folder `stop()` returns, in `_discard`'s sentence.
  - The docstring says "…is gone — unless a folder is named on the way out".
  - The README says a console closed outright prints nothing and that `sweep()` (`mpp_bridge.py:1313`, run at start)
    removes such a folder once it is old enough.
- Windows: UNVERIFIED.
- What changed:
  - CONTRACT G47 and stage F's item 3.
  - The plan's B7 block and QC-3 row 37.
  - Brief B7: task 6b, tests and a mutant.

**SK2-04 — G45(b)'s "pinned as found" pinned nothing. ACCEPTED, and widened by RV-01.**
- Evidence (re-run):
  - The sheet door reads `int(float(cell))` (`session_payload.py:415`), so "4.9" becomes 4, while JSON 4.9 is
    refused.
  - No test pins this.
  - Today "2.9" RESTORES as format 2 (`rv/probes/rv_format_route.py`: "Restored the Timeline slide from the
    export").
- **RV-01 (the reviser's own, executed):** a cell of "inf" or "1e400" raises OverflowError.
  - It passes both doors' `except PayloadError` and reaches the server's catch-all, a 500 saying "LODESTAR hit an
    unexpected error." This happens on the restore AND on a list slot (`_is_export_workbook`).
  - The same line is in the released 2.2.1, 2.2.2 and 2.4.0 archives (`plan/p/arch*/LODESTAR.pyz`).
  - "nan" gives today's PayloadError.
- Remedy (the reviser's; it follows ruling 9's "refused … by today's sentence"):
  - `payload_from_sheets` reads the cell with `float()`.
  - A non-finite cell → today's "names no record format".
  - A whole number → an int ("4.0" is 4).
  - Any other finite number → passed on unchanged.
  - `check_format` refuses a non-whole number by today's sentence. `payload_from_sheets` itself never refuses one,
    because the list slot uses it to recognise an export. Mutant: raising there turns the export-on-a-list-slot
    test red.
- What changed:
  - CONTRACT G45(b).
  - The plan's B4 block (and three tests) and QC-3 row 38.
  - Brief B4, task 4 and its tests.

**SK2-05 — the metadata list named five of nine properties. ACCEPTED.**
- Evidence (re-run census, lengths only — no value was printed): Author in 5 fixtures, Company 6, Manager 5,
  Category 5, the project-level Name 29, Title 29.
- What changed:
  - CONTRACT G35 now names nine properties.
  - B2's test sets them to SENTINELS in an MSPDI built in memory (no new fixture file, so the CUI guard is never
    involved), and B5's census greps for them.
  - The plan's B2 and B5 blocks, QC-3 row 39; briefs B2, B5 and B11.

**SK2-06 — "the digest is never exported" had no test. ACCEPTED.**
- Evidence (re-read): no test in the plan. A dataclass field with the default `repr=True` prints in every repr,
  which reaches assertion messages.
- What changed:
  - CONTRACT G36.
  - B1: `schedule_digest` is `repr=False`, with a test.
  - B5's census greps both documents' digests and goes red under a mutant that writes one into the record.
  - QC-3 row 40.

**SK2-07 — in a mixed pair, B9 refused a clear as well as a set. ACCEPTED (remedy: the reviser's).**
- Evidence (re-read): B9's task 3 refused the action in a mixed pair, which left a state that no control could
  empty.
- Remedy: a CLEAR is accepted wherever a document holds the state; only a SET is refused.
- What changed: CONTRACT G39; the plan's B9 test, renamed; B9's task 3 and its mutant; QC-3 row 41.

**SK2-08 — any OLE2 file went to disk and to a JVM. ACCEPTED (remedy: the reviser's).**
- Evidence (re-run): a .doc was written as `input.mpp` (9,216 bytes) and the JVM ran before refusing it.
- The reviser's census (`rv/probes/rv_compobj.py` reads `\x01CompObj` through the mini-stream and mini-FAT):
  - 29 of the 29 tracked .mpp carry `MSProject.MPP14`.
  - A raw byte search finds it in only 25 of 29.
- MPXJ's `MPPReader` lists 11 ProgIDs.
- On scratch copies (`rv/progid/`): MPXJ refuses the ProgID altered to `MPP15` (`MPXJException`) and to Word's
  ("did not recognise"). The original converts to 22,970,660 bytes.
- Remedy: an OLE2 file goes to the bridge only when its CompObj names one of the 11 ProgIDs. Anything else is
  refused by name, with nothing written. The raw search is the red-first twin.
- What changed: CONTRACT G31 and G46(e); the plan's B8 block (two tests); B8's task 1 and its mutants; QC-3 row 42.

**SK2-09 — a gate before every list-route body regresses an .xlsx. ACCEPTED (remedy: the reviser's).**
- Evidence (re-read):
  - B8's task 5 as first written took the gate before EVERY list-route body, non-blocking, so "a second upload …
    refused at once".
  - A conversion holds that gate for up to `CONVERT_TIMEOUT_S` (180 s), so an .xlsx dropped on the other slot is
    refused. 2.4.0 has no gate.
- Remedy:
  - Only a body whose Content-Length exceeds `UPLOAD_BODY_CAP` takes the gate before it is read, so at most one such
    body is held at a time.
  - A smaller body is read as today, and takes the gate (never waiting) only once the sniff says schedule.
  - The server's docstring is reworded for the larger bodies, which a trickling client can hold up to
    `BODY_DEADLINE_S` (60 s).
- What changed: CONTRACT G31 and G46(g); the plan's B8 block (two tests); B8's task 5, mutants and measurement;
  QC-3 row 43.

**SK2-10 — the product's UTF-16 defect had no owner. ACCEPTED.**
- Evidence (re-run, `rv/probes/probe_s19.py`): the product reads a UTF-16 file that has no mark, and "Café" comes
  back garbled.
- What changed: CONTRACT stage F gains item 3a (the report goes in the ADR and the PR; the lead may send it now);
  QC-3 row 44.

**SK2-11 — who rules each reading was contradictory. ACCEPTED.**
- Evidence (re-read): the header said "the operator's", while G43, G44 and G47 said "the lead's".
- What changed: the G38-G48 header now names the rulers.
  - OPERATOR: G38, G39, G41, G49, G50.
  - LEAD: G40, G42-G48 and every "attack SK" amendment.
- QC-3 row 45.

**SK2-12 — STAGE-RULES still says "LODESTAR 2.4". ACCEPTED, but the edit is the LEAD's** (line 1 confirmed; the
reviser does not own the file). Recorded in the plan's section 0 and QC-3 row 46.

**SK2-13 — the output watch's thread model was unstated. ACCEPTED.**
- Evidence (re-read): `_run_converter` makes a single `proc.communicate(timeout=CONVERT_TIMEOUT_S)` call, and B7's
  task 2 named no thread model.
- Remedy: `communicate()` with a short timeout, in a loop, on the calling thread; no thread added. A red test checks
  that after a watch-stop the folder is gone or named.
- Windows: UNVERIFIED.
- What changed: CONTRACT G47; the plan's B7 block; B7's task 2 and a test; QC-3 row 47.

**SK2-14 — the memory measurements owed were incomplete. ACCEPTED.**
- Evidence (re-read): B10's Part 3 had no figure with four schedules alive at the caps, and none for N bodies
  within 20 MiB held at once on the restore route or as .xlsx lists. The second case already exists in 2.4.0.
- What changed:
  - CONTRACT G46(g) and the UNVERIFIED list.
  - The plan's B10 block; B10's task 11 and its return; B8's measurement line.
  - The lead rules whether to bound it.
  - QC-3 row 48.

---

## For the operator (open; stage B builds the SAFE default meanwhile)
- **G49:** may the name of a driving-slack target that is NOT on the slide leave with an export? Default: no — it
  says "Unique ID N".
- **G50:** may a flagged task left OFF the slide (by capacity or by the window) leave by name, lane and dates, as
  today? Default: as today, except that its line says "Unique ID N" instead of "row N".
- Still open from before: G38, G39, G41.

## For the lead
- STAGE-RULES: line 1 → "2.5" (SK2-12); add G35's named Law-2 exception (SK1-07).
- Send the UTF-16 defect report now or at stage F (SK2-10).
- Rule on bounding N bodies within today's cap once B10 measures them (SK2-14).

## UNVERIFIED after this revision
- The released readers on REAL 2.5 exports (B5); only the synthetic deck has run.
- Where the product's five views place a milestone on screen.
- Windows and macOS: the `communicate()` loop, folders named at exit, the sweep.
- MPXJ beyond the two ProgID alterations; real .doc, .ppt and .msg files.
- Every memory figure B8 and B10 owe.
- Whether the operator keeps G49's and G50's defaults.
- The remedies themselves: each one is a plan, proven only when its sub-stage's red-first test exists.
