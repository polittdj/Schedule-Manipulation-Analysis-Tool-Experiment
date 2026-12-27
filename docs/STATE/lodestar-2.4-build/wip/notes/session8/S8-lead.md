# Session 8 (A174) — the lead's spine (times read off `date -u`; testimony: check it against the API and the tree)

- 01:15Z session created. Meter: `get_session` said max_tokens 400,000; the operator typed `/autocompact 1m` (then 1,000,000,
  threshold 901,600, source "settings"). `rate_limit_info`: `seven_day_overage_included` / `allowed_warning`.
- 01:17Z-01:21Z READ THROUGH THE API / ls-remote: `main` = `c04193ae`. #754 `merged: true`, merged_at 2026-12-04T21:49:18Z,
  merge commit `c04193ae`, its head `6480a871`. `main`'s CI #2153 (run 47432304257, push, `c04193ae`): **success**, updated
  23:09:17Z. `main`'s installer-smoke #898 (run 47432304177): **success**, updated 21:54:30Z. Open PRs: #738 (this), #748,
  #750, #751, #752, #753 — POLARIS, frozen, untouched.
- Session 7 was still pushing while this session started: `dbf823d4` (the merge of `main`, 01:15:41Z), then `b6afaec6` and
  `0ffe6a52` (documents, 01:18Z). A174 fetched twice and fast-forwarded to `0ffe6a52`. Trap confirmed: expect a late push.
- STEP A, checked (not re-done): `c04193ae` is an ancestor of `0ffe6a52`; `pip install -e '.[dev,browser]'` -> fastapi 0.141.1,
  playwright 1.65.3, pytest 9.1.1; `uv python install 3.10` -> 3.10.20; `build_lodestar.py --check`: current, 1,649,073 bytes.
- BASELINE regression set on `0ffe6a52` (`tests/reports tests/lodestar tests/web/test_monolith_split_contract.py -k "not
  pdfdetach"`, `LODESTAR_PYTHON310` set): "3324 passed, 1 skipped, 2 deselected in 1151.93s (0:19:11)", exit 0,
  01:20:09Z -> 01:39:24Z. The same counts as session 7's on `9c7c25f4`: the merge of `main` moved nothing in the set.
- 01:21Z the briefs made current: session 7's build folder died with its container, so `COMMON-S8.md` and `briefs/Ccore.md`,
  `briefs/Ccore-verify.md` (this folder) are session 7's with that path replaced, the checkout named `0ffe6a52`, the web
  stack's line made true (fastapi 0.141.1) and two bullets added (where the old `$B` files live now; work in a straight line).
  The cut itself is unchanged: B11's V1 / V3 are NOT folded in (after the reset, with the rest of stage C).
- 01:23Z THE OPERATOR, asked for the usage percentage and a go: "80-90 % - builder only" — start the builder; STOP and ask
  again before the verifier.
- 01:24Z C-CORE BUILDER started (one agent, effort high, the session's model): worktree detached at `0ffe6a52` in this
  session's scratchpad; its notes are kept there and copied here when it returns.
- Not subscribed to #738's events (a pair of notices costs about 40,000 tokens): CI is read through the API when needed.
- 01:57Z THE BUILDER RETURNED, DONE for the cut (33 minutes; the harness reported 411,960 subagent tokens, 93 tool uses).
  Its notes: `Ccore.md` (this folder). The LEAD'S OWN CHECKS, each run, on the MAIN tree:
  * red, then green: its new test file alone on the unchanged source: "48 failed, 1 passed in 4.07s"; after `git apply` of
    its diff (every file byte-equal to its worktree's): "49 passed in 6.37s". The archive rebuilt here is byte-identical
    to the one it built: 1,688,064 bytes, 59 members, SHA-256 `9fd8b48f…51ee4934`.
  * every changed source line READ (the diff of the nine `src` files). Whole-tree ruff / ruff format / mypy `src/` clean;
    bandit exit 0.
  * a BLACK-BOX run of the ARCHIVE as its own process under the real Python 3.10.20, HTTP only (`lead-probe-archive.py.txt`
    beside this file — a `.txt` because no `.py` is written under `docs/`): `Large Test File.mpp` and `Large Test File2.mpp`
    through the Java bridge; the Timeline's fields by form, an extra added, the Excel export; both Compare slots mapped;
    a target typed (landing `#lsSlack`), an EMPTY target does not clear, show on / off, pptx + pdf + xlsx 200, clear;
    a switch OFF and a clear with NOTHING loaded answer 303; every page `Cache-Control: no-store`; `/quit` stops it.
    "RESULT: ALL OK". (The probe's first run was the PROBE's defect: it took fields that select no task, and the pptx
    and pdf rightly answered 422.)
  * ONE mutant of the lead's, in a scratch copy: a left-out task's name written into the document's notes (so into
    what leaves) -> `::test_the_counts_line_says_flagged_selected_and_left_out_and_the_page_names_who` and
    `::test_a_typed_target_is_named_on_the_page_and_a_name_that_is_not_drawn_never_leaves` both FAIL (control: 2 passed).
  * two of its renders LOOKED AT (the unmapped pair in Dark; the mapped pair's driving-slack section in Dark).
  * THE REGRESSION SET with the work in: "3373 passed, 1 skipped, 2 deselected in 1141.09s (0:19:01)", exit 0
    (02:01:02Z -> 02:20:06Z) = the baseline's 3324 + the 49 new. And the product's eleven non-browser One-Pager page
    files of `tests/web` with the state-document guards: "230 passed in 44.24s" (three modules are shared with POLARIS²).
- 02:03Z THE OPERATOR, asked about the verifier: "Test build now (Recommended)" — NO verifier before the reset; it runs
  after 2026-12-10, before anything merges. The test build is "builder + lead checked, not independently verified".
- 02:04Z committed locally as `ced1bfd1` (the stop hook asked for a commit); PUSHED only after the regression set, as
  the operator's kickoff says. The test build's steps: `TEST-BUILD.md` (this folder).
- NOT RUN here: the browser files of `tests/web`, the whole suite (CI runs both on the push), anything on Windows.
- 04:45Z THE OPERATOR came back: "Everything appears to work as expected so far.  Continue" — the test build runs on
  their Windows laptop, in their words; which steps and which files they ran was not said (UNVERIFIED in detail).
- 04:47Z CI #2159 on `a569c05f` (run 47467192865), read through the API, each red by its job's own line: `browser`,
  `cui-guard` and `lodestar on Python 3.10` on ubuntu, macos and WINDOWS: success. `floor` and `test (3.11)`: 1 failed —
  the installers' lockstep, this branch's expected red — 9,405 passed. `test (3.13)`: 2 failed — the lockstep and
  `tests/lodestar/test_lodestar_schedule_actions.py::test_after_a_target_every_drawn_items_slack_is_the_replicas_on_the_ssi_pair`
  — `TimeoutError` in the test's own `_call` (the probe's 15 s default) at the `target` call on the 2,126-task SSI pair.
  MEASURED here: that call takes 5.74 s (and answers 3.8 MB); the whole test 18.06 s on `7d8b0170` and 18.12 s on the
  head, so stage C's core did not slow it; #2152's `test (3.13)` passed it. The cause is the client's patience on a
  slow runner, not the program. FIXED, tests only: `_call` takes `timeout`, and that one call gets the 180 s its
  uploads already have. Red: with 1 s, "TimeoutError: timed out … 1 failed"; green: the file "19 passed in 22.55s".
  (A stage-E note stands: a target or a switch on a 2,000-item slide takes about 6 s and returns 3.8 MB.)
- 05:01Z THE OPERATOR, asked for the meter and what to continue: "84% is where my Fable usage for the week is and it
  will reset on Dec. 10 however my weekly usage was just reset today so there is plenty of headroom as long as we use
  other models so plan accordingly." THE LEAD'S PLAN from it: agents run on Opus (high effort) until 2026-12-10; the
  Fable lead takes few turns and validates every result by running it; what touches NUMBERS (ruling 16) is not built
  before the reset; Law 1 and the numbers get their Fable attack in stage E, before anything merges. Wave 1: the
  independent verifier of stage C's core, and a re-plan of the REST of stage C (ruling 16 aside) against the tree as
  C-core left it — plan, attack, revision — before any more is built.
- 05:04Z WAVE 1 launched as one workflow, five agents, all on `claude-opus-5-5` at high effort (read off the agents' own
  transcripts, not off the request). 05:36Z it returned: 32 minutes, 1,259,925 subagent tokens, 289 tool uses.
  * THE INDEPENDENT VERIFIER of stage C's core (`wave1/Ccore-verify.md`): PASS-WITH-ISSUES — one gap, two notes, no blocking
    defect; 10 of 12 mutants killed by name; nine ruling-15 states "ALL OK"; an Excel-only session's six exports byte-identical
    to the pristine side; the sentinels (Title, nine project properties, Notes, a left-out name, a picker label …) in no export,
    log label or restored page; a real browser on the Large Test File pair through the Java bridge, all six exports restored.
    NOT seen by it: a slack NUMBER on the real pair (every target it tried was a summary or had no path): UNVERIFIED there.
    CV-1 (gap, mutant M11: `counts()` counting (task, reason) pairs) — RE-RUN AND CLOSED BY THE LEAD: a new test
    `::test_a_task_left_out_for_two_reasons_is_counted_once`, under M11 "1 failed, 49 passed", on the tree "50 passed".
    N1 (task 0's name guard in `left_out_listed` has no unit test; nothing visible changes) and N2 (a stage-B heading:
    the record sheets carry the slack column's heading with no target set, no values) are carried to stage E.
  * THE RE-PLAN of the rest of stage C, ruling 16 aside (`plan8/REST-OF-C-PLAN.md`, seven briefs, `plan8/REVISION8.md`):
    seven sub-stages in four groups — G1 {D the server's doors, A the actions, P1 the page's hygiene} -> G2 {S the script,
    W the reports' words} -> G3 {P2 the card's and the section's rest} -> G4 {Z the whole page, tests only}. Two attacks
    (law1, arch): 13 findings, 12 accepted, 1 in part, 0 refuted; five of the planner's own assumptions fell to its checks.
  * THE LEAD'S RULINGS: `plan8/LEAD-RULINGS-8.md` — every default of L-a … L-k, L-i as BOTH with a proof on CI's real
    Windows runner added for D, L-k narrowed to a default-keeping keyword. The lead read the plan whole and brief D whole;
    briefs A, P1, S, W, P2, Z were NOT read whole by the lead (their Law-1 items are read and run at each carry-in).
- 05:39Z WAVE 2, GROUP 1 launched: D, A and P1, each in its own worktree at this commit — a builder, then an independent
  verifier, then a fixer where the verifier finds a blocking defect or a gap; all on Opus at high effort. The lead carries
  each in (never an agent's archive), rebuilds once, re-runs the named reds and greens and the regression set.
- 06:48Z WAVE 2, GROUP 1 returned: 69 minutes, nine agents (three builders, three verifiers, three fixers) on Opus at high
  effort, 1,754,394 subagent tokens, 441 tool uses. Every verdict PASS-WITH-ISSUES; one blocking item, and it was a
  CROSS-PIECE one (below). THE LEAD then (06:50Z-07:21Z): read every changed SOURCE line of the three pieces (D 83/7,
  A 139/37, P1 110/34) and every DELETED test line; carried in `src/` and `tests/` only, never an agent's archive;
  ran the new tests RED on the unchanged source — server "18 failed, 179 passed"; actions + controls "30 failed,
  63 passed"; hygiene + schedule tables "16 failed, 11 passed"; the census "1 failed" (`-x`) and its three new tests
  "3 failed, 3 passed" (the three that pass are the mixed pair's HOLDS) — then GREEN with the source in: "197 passed",
  "94 passed", "27 passed", "103 passed". Rebuilt the archive ONCE: 1,702,887 bytes, 59 members, SHA-256
  `91b5dd29f637bfaaafd5e1a34e873766f1afb2c07afbeba1f0f443cabb3b1838`; `--check` current; pyz + py310 "47 passed";
  ruff, format (1,693 files), mypy (195 files), bandit exit 0, `node --check` exit 0.
  * D — THE SERVER'S DOORS (`lodestar/server.py`): `PAGE_PATHS`, `_may_get` (a GET or HEAD with `Sec-Fetch-Site`
    `cross-site` / `same-site` is answered only as a navigation to a document of a page; else 403), `_no_repeat` (a JSON
    field named twice: 400, a preview's too), `_bind_options(os_name)` + `allow_reuse_address = False` (Windows: no
    `SO_REUSEADDR`, `SO_EXCLUSIVEADDRUSE` 1). Verifier: DV-1 (gap: nothing pinned the POSIX half) FIXED by the fixer —
    `::test_a_quit_lodestar_gets_its_port_back_at_once_on_posix`, red under its mutant M8 "assert 0 == 1"; DV-2 (note:
    dropping the `Sec-Fetch-Mode` check survives — very likely an equivalent mutant) left; DV-3 (note: two comments
    called the Linux stand-in "Winsock's value") REWORDED BY THE LEAD. NAMED LIMITS: a request with no fetch metadata
    is answered as before; a link from another site to a page opens it, and that page shows a one-shot sentence in the
    analyst's own window. The lead read the one GET handler that reads a query (`/api/state`, the page's name): a
    foreign navigation never reaches it. CI's `lodestar on Python 3.10` job runs `test_lodestar_py310.py` on
    windows-latest and macos-latest (`.github/workflows/ci.yml:379`): the new
    `::test_a_second_bind_on_a_running_lodestars_port_is_refused` gets its first Windows run there — UNVERIFIED until
    that run is read. A cost on Windows, named and UNVERIFIED: LODESTAR quit and started again at once may open on
    another port.
  * A — THE ACTIONS (`web/lodestar_actions.py`): A1 (`_schedule_loaded`, `_fields_of`, `_started(whose)`: a schedule that
    replaces a schedule document keeps its fields where the new file carries them, a restored document's too; else, on
    Compare, the other slot's), A3 (a target of 1-18 digits), A4 (i) (`_two_day_lengths`, `_DAY_LENGTHS`: "show the
    change" ON refused while the pair counts a day differently), A5 (the target's toast adds each refusing side's
    sentence; warn when both refuse), A9 ("selected"), A10 (`_kind`: the log names the KIND of a one-part change),
    V3 (`_clear`: "Schedule cleared", "Both schedules cleared", "Both slots cleared"). Law 1, read by the lead: the load
    sentence, the toast and the labels carry counts, a Unique ID the analyst typed and a slot's name — never a field's
    label, alias or key, never a task's name. Verifier: AV-1 BLOCKING, and not A's defect — A1 made the words census's
    "let go" scenario undo past the first load (re-drops keep the fields, so four `mapping` calls log no step): FIXED
    BY THE LEAD in the census file (`_let_go_session` undoes UNTIL the first schedule is back, not a counted eight; red
    reproduced in a scratch copy with the old count: "1 failed, 2 passed"). AV-2 (gap: `_kind`'s re-order branch
    untested) FIXED by the fixer, red under its mutant. AV-3 (note) RULED BY THE LEAD: an Excel list beside an EMPTY
    slot keeps "Both lists cleared" (no schedule on the page: nothing of an Excel list's world moves) — pinned as the
    new case `[one-list]` of `::test_clearing_a_schedule_says_schedule_and_an_excel_list_keeps_its_words`, red under
    the lead's mutant L-M1 by that name alone ("1 failed, 5 passed"). AV-4 (a stale comment) REWORDED BY THE LEAD.
    Pins moved, each by its reason: "drawn" -> "selected" (2), target 6's toast (A5), eleven -> nineteen digits (A3),
    the clear labels (V3), the kind labels (A10; two in stage C's core file). A reading the lead accepts and names: a
    replaced document whose mapping is INCOMPLETE (a swimlane field and no include flag) passes on nothing.
  * P1 — THE PAGE'S HYGIENE AND THE STUDIO'S OWN SENTENCES (`web/lodestar_shell.py`, `lodestar_launch.py`,
    `lodestar_studio.py`, `static/lodestar_studio.css`): `translate="no"` + `NO_TRANSLATE` on every page (frame, launch,
    refusal, stopped); `spellcheck=false writingsuggestions=false` on the two text boxes that lacked them;
    `data-ls-jsonly` on the five script-only controls and the drawer SHOWN with scripting off; "Excel layout"; for
    schedules: `_SCHEDULE_LEAVES_OFF`, `window_head(said=)`, `_panel(model, said)`, `_left_off_titled`, "Selected tasks —",
    "… in the PRIOR schedule". Verifier: three gaps (the toolbar's words where the two pages hold different kinds; a
    window that holds no task; a mixed pair's toolbar), ALL FIXED by the fixer with tests, each red under its mutant.
    P1V-4 (note) goes to P2 (G3): the Compare drawer's caption still opens "Compared rows —" for two schedules and is
    cut off by `nowrap`; "1 · The two lists" heads two schedules (exempt by its exact phrase until D2 — W's brief).
    UNVERIFIED: that Microsoft Edge honours `translate="no"`, the meta or `writingsuggestions` on a loopback page.
  * THE LEAD'S BLACK-BOX PROBE (`lead-probe-g1.py.txt` beside this file): the REBUILT archive as its own process under
    Python 3.10.20, the real `Large Test File` pair through the Java bridge, raw HTTP — 25 checks, "RESULT: ALL OK":
    the three pages opt out of translation; a second month's `.mpp` dropped on a mapped Timeline says "Read Large Test
    File.mpp: 2,126 tasks. It keeps the replaced schedule's swimlane field and include flag and its 1 extra field." and
    still selects; the three labels the page showed are in no sentence, label or toast; five foreign image GETs and
    three foreign navigations (the state, an export, a static file) 403 with no-store; a link from another local page
    opens the page; the page's own export still downloads; a repeated JSON field 400 and the title unchanged; 18 digits
    read as a Unique ID, 19 refused; "Both schedules cleared", "Schedule cleared".
  * THE REGRESSION SET with group 1 in (06:59:31Z -> 07:20:53Z): "3452 passed, 1 skipped, 2 deselected in 1228.66s
    (0:20:28)", exit 0 — 3374 before (stage C's core and CV-1) + 78 new; and the product's eleven non-browser One-Pager
    page files of `tests/web`: "218 passed in 46.87s" (the earlier "230" counted the state-document guards with them).
    COMMITTED `07399267` and PUSHED after it (the operator's rule: the regression set before a push).
  * NOT DONE BY THE LEAD: the two new browser hygiene tests were run inside the regression set only, not looked at as
    renders (the builder saved six and looked; the verifier rendered two); nothing on Windows; DV-2's optional extra case.
  * CARRIED FORWARD: to P2 (G3) — "Compared rows —" and the caption's `nowrap`; to stage E — the one-shot sentence a
    foreign LINK to a page shows in the analyst's own window (D's named limit), a client with no fetch metadata, the
    render-side case of two day lengths when "change" was ON before the target (the page hides it by `same_slack_day`;
    no test drives it through a replacing load), the Windows restart cost of `SO_EXCLUSIVEADDRUSE`.
- 07:22Z WAVE 2, GROUP 2 launched from `07399267`'s successor (the record commit): S (the script) and W (the reports'
  words), each in its own worktree — builder, independent verifier, fixer — on Opus at high effort. Both briefs gained
  one block, "GROUP 1 AS THE LEAD CARRIED IT IN" (`plan8/briefs/_G1-CARRIED-IN.txt`): the tree wins over the brief.
- 07:24Z CI READ THROUGH THE API. #2161 on `e5ebd71a` (run 47484989661): `browser`, `cui-guard` and LODESTAR on Python
  3.10 on Linux, macOS and Windows green; `floor`, `test (3.11)` and `test (3.13)` red, each on ONE test, the expected
  one — `tests/installer/test_installers.py::test_embedded_wheel_is_in_lockstep_with_the_source_tree` ("1 failed, 9406
  passed"). 08:28Z: #2163 on `534b33c5` (run 47493675637; GROUP 1 IN): LODESTAR on Python 3.10 green on all three
  systems — **the Windows job's line is "11 passed in 15.29s", no skip: the new
  `::test_a_second_bind_on_a_running_lodestars_port_is_refused` RAN on a real Windows machine and the second bind was
  refused.** NOT seen: that test RED on Windows before the change (it rests on Microsoft's table). `floor` and
  `test (3.13)`: the one expected red each ("1 failed, 9478 passed"); `test (3.11)` was still running.
- 08:22Z WAVE 2, GROUP 2 returned: 60 minutes, six agents on Opus at high effort, 1,228,581 subagent tokens, 302 tool
  uses. Both verdicts PASS-WITH-ISSUES, no blocking defect. THE LEAD then (08:23Z-08:53Z): read every changed SOURCE
  line (S: the script 149/11, the page hooks 51/20; W: 73/34 over four files) and every DELETED test line; carried in
  `src/` and `tests/` only; RED on the unchanged source — the studio's browser file "24 failed, 55 passed", the
  controls file "1 failed, 50 passed", the words census "7 failed, 103 passed" (32 reds, each by its name) — GREEN
  with the source in: "79 passed", "68 passed" (controls + the two hygiene files), "110 passed". Rebuilt the archive
  ONCE: 1,714,917 bytes, 59 members, SHA-256 `03d5a9ba9266240a580f6ae3ff2139c7ff9412d321fc7f07b85e3c4466bbfd5b`;
  pyz + py310 "47 passed"; ruff, format (1,702 files — this ruff counts the Markdown notes too), mypy (195), bandit
  exit 0, `node --check` exit 0.
  * S — THE SCRIPT (`web/static/lodestar_studio.js`; hooks in `web/lodestar_studio.py`): `API` gains `mapping`,
    `target`, `slack` (a schedule's forms are live calls: no page load per press); the submit listener keeps the FIRST
    value of a repeated name (the form door's rule); a queue keyed by the form's id (`enqueue` / `flushQueue` / `run`:
    the latest submission per form, in the order the forms were first submitted); `moves` / `hold` / `letGo` /
    `movingWhy` (a call that replaces or moves a slot's schedule — undo, redo, clear, example, swap, upload — holds
    the slot from SEND to ANSWER: a choice waiting for it is dropped, one made meanwhile is not sent, one toast each);
    auto selects (`isAuto` / `commitAuto`: a pointer choice at once, a keyboard change once on blur or Enter); `swap`
    keeps `details[data-ls-keep]`, unsent text and focus (`data-ls-focus-next`, a list of ids); `CARD_ZONE` (a drop on
    a card goes to its slot's form by a FIXED table); `maybeAutoTour` waits for `kind === "slide"`. Law 1, read by the
    lead: `notSent`'s toast is built from the action's fixed words and `SLOT_NAME` only. Verifier: SV-1 (gap, and the
    most useful find of the wave: a choice made WHILE an undo or a swap was in flight was queued and then changed a
    schedule other than the one it was made on) FIXED by the fixer — the hold above — with
    `::test_a_choice_made_while_its_slots_schedule_is_replaced_is_dropped_with_a_word[undo|swap|upload]`, red first
    "3 failed"; SV-2 (gap: the queue's order unpinned) FIXED, red under the `unshift` mutant; SV-3 (note) folded into
    SV-1. One pin moved (`test_mutation_a_studio_that_lets_forms_post_navigates`: its anchor retyped, same claim).
    UNVERIFIED: arrow keys and Enter on a select's OPEN list in Chrome / Edge on Windows and macOS (headless Chromium
    on Linux only) — at worst a keyboard choice commits on blur instead of at once, never twice and never lost (the
    lead's reading of `commitAuto`, not run on those systems); the hold for redo, clear and the example has no browser
    test (the same code path as undo and swap); the page-left toast. Two readings the lead names: a typed target the
    server refuses is not put back in the box; text typed again that equals the last text SENT is not kept by a swap.
  * W — THE REPORTS' WORDS (`reports/onepager.py`, `reports/onepager_compare.py`, `web/onepager.py`,
    `web/onepager_actions.py` — files POLARIS² shares): every change is behind `said.schedule` / a keyword that
    defaults to the Excel words, so an Excel list's and a mixed pair's bytes do not move (the record tripwire and the
    product's eleven page files are green, below). Of schedules: "task(s) matched by Unique ID", "N task(s) run past
    the date window's edge", "(the selected tasks do not fit one page; …", `LEFT_OFF_TASKS_REASON`, "N tasks left
    off", "N more task", `SUMMARY_COUNTS_ALL_TASKS`, `left_off_notice(lay, said=)`, `LEFT_OFF_LEAD_TASKS`. Verifier:
    WV-1 (gap: the Compare half of the link reason unpinned) and WV-2 (gap: a mixed pair's two sentences unpinned)
    FIXED by the fixer with tests, each red under its mutant. LEFT, by exact phrase: the pptx's and the pdf's "rows
    left off" (stage D2's painters), `onepager_links.py`'s "is no longer in the list", and for P2 the Compare
    drawer's "Compared rows —". UNVERIFIED: a left-off RISK on a schedule's slide is counted as a task.
  * THE LEAD'S REAL-BROWSER PROBE (`lead-probe-g2.py.txt`): the REBUILT archive as its own process under Python 3.10,
    the real `Large Test File` pair, headless Chromium with scripting on — 12 checks, "RESULT: ALL OK": an unmapped
    schedule opens no tour; "Apply fields" is hidden; 27 Text and 16 Flag fields offered; choosing on the selects is
    `POST /api/mapping` with ONE page load in all; "78 flagged: 22 selected in 2 swimlanes, 56 left out"; the state of
    the slide holds no "row" / "list" sentence; the tour opened over the first slide; no toast names a field's label;
    the Compare forms carry their ids; no script error. One render LOOKED AT (the Timeline, Dark, 1440 x 900): the
    slide draws 2 swimlanes, 5 milestones, 17 activities; nothing overlaps. Seen in it: the footer still reads
    "LODESTAR 2.4.0" (the version moves at close-out, stage F).
  * THE REGRESSION SET with group 2 in (08:31:21Z -> 08:52:48Z): "3484 passed, 1 skipped, 2 deselected in 1240.35s
    (0:20:40)", exit 0 — 3452 + the 32 new; the product's eleven non-browser One-Pager page files: "218 passed in
    40.65s". COMMITTED `2a174f99` and PUSHED after it.
  * A HOOK AND THE COMMIT'S IDENTITY: this session's environment sets `GIT_AUTHOR_*` / `GIT_COMMITTER_*` to the
    operator's identity, and the commits are signed with the session's key — which GitHub verifies only for the
    committer `noreply@anthropic.com`. The repository's stop hook flagged the unpushed tip and asked for it to be
    re-stamped; done for that ONE unpushed commit (`f0c8b2eb` -> `2a174f99`, the same tree), and the commits from here
    on are made with those four variables unset. The commits already pushed keep the operator's name: no pushed
    history is rewritten (the operator's rule: never rebase, never force).
- 08:54Z WAVE 2, GROUP 3 launched from the record commit: P2 (the card's and the section's rest) alone in its
  worktree — builder, independent verifier, fixer — on Opus at high effort. Its brief gained the two "AS THE LEAD
  CARRIED IT IN" blocks and two handed-over items (10: "Compared tasks —" and a caption that wraps; 11: W's keyword
  at the studio's `left_off_notice` call). P2 holds the wave's Law-1 item the lead must read and run at carry-in:
  THE PICKER (options are the CURRENT schedule's SELECTED tasks only — never the schedule's tasks: R-L1 (2)).
- 09:38Z WAVE 2, GROUP 3 returned: 44 minutes, three agents on Opus at high effort, 727,889 subagent tokens, 212 tool
  uses. Verdict PASS-WITH-ISSUES, no blocking defect; four gaps, all fixed by the fixer with tests red under their
  mutants (P2V-1 take-fields' guard; P2V-2 the labels beside it are THIS file's; P2V-3 "an 11-hour" / "an 18-hour";
  P2V-4 below). THE LEAD then (09:39Z-10:10Z): read every changed SOURCE line (`web/lodestar_studio.py` 173/18, the
  stylesheet 2/0) and every DELETED test line; carried in `src/` and `tests/` only; RED on the unchanged source "33
  failed, 165 passed" over the four owned test files (each red by its name), GREEN with the source in "198 passed", and
  "122 passed" over the studio's browser file, the two hygiene files and `test_lodestar_surface_uid.py`. Rebuilt the
  archive ONCE: 1,722,910 bytes, 59 members, SHA-256 `7c8e6f0510ea5c24c57be13c4bf34ffae9a424d66195c233b50eb946740da897`;
  pyz + py310 "47 passed"; ruff, format (1,710 files), mypy (195), bandit exit 0, `node --check` exit 0.
  * P2 — `_take_fields` ("Use the PRIOR schedule's fields": one form that posts the field KEYS, the labels beside it
    page-only), `_extras_unpaired`, `_target_picker` (`PICK_CAP` 300; options = the CURRENT document's `items` ONLY —
    R-L1 (2), read by the lead), `_PICK_OUTSIDE`, `_mapped`, `_day_hours` with its article, `SCHEDULE_HELP`, the box at
    18 digits, "Compared tasks —" and a caption that wraps. THE LEAD'S RULING ON P2V-4 (a target in force that is no
    option left the picker showing its first option, so "Use this task" would move the target): the fixer's line stands
    — "The target, Unique ID N, is not one of these tasks." — by Unique ID alone, no empty option; stage E may ask for
    more. The help's two claims RUN by the lead: 64 MB caps the dropped file (`server.SCHEDULE_BODY_CAP`,
    `schedule_read`) AND the converter's output (`mpp_bridge`). LEFT AS IT IS, for stage E: the page says "Driving
    slack needs a .mpp in both slots" while the action says "a schedule in both slots" (an MS Project XML pair does
    take a target).
  * THE LEAD'S BLACK-BOX PROBE (`lead-probe-g3.py.txt`): the rebuilt archive under Python 3.10, the real `Large Test
    File` pair, plain forms — 12 checks, "RESULT: ALL OK": CURRENT mapped "78 flagged: 22 selected in 2 swimlanes, 56
    left out"; PRIOR is offered CURRENT's fields and ONE press maps it; the picker holds exactly 22 options, bare
    Unique IDs, no empty one; a picked task sets the target (Unique ID 5459: a summary in both files, so the toast says
    why no slack shows); the xlsx, pptx and pdf of Compare carry no word of the picker or of take-fields. NOT seen: a
    slack NUMBER on the real pair (the target tried is a summary) — still UNVERIFIED there.
  * THE REGRESSION SET with group 3 in (09:44:33Z -> 10:06:29Z): **"12 failed, 3509 passed, 1 skipped, 2 deselected in
    1260.87s", exit 1** — all twelve in `tests/reports/test_onepager_schedule_tables.py`, each `KeyError: 'Compared
    rows'`: fifteen reads keyed the drawer by its old caption, in a file P2 did not own and its must-hold list did not
    name. FIXED BY THE LEAD, tests only: the reads follow the caption, and the four-pair test pins BOTH ("Compared
    tasks" of a pair of schedules; "Compared rows" of an Excel pair and of a mixed pair): that file "15 passed". THE
    WHOLE SET WAS NOT RUN AGAIN by the lead after this one-file fix (no source moved); Z's gate runs it once more.
    The product's eleven non-browser One-Pager page files: "218 passed in 48.84s". COMMITTED `4425f07f` (group 3) and
    the pin commit after it, PUSHED 10:08Z. A LESSON, the third time in this wave (A1 and the census; here): a
    sub-stage's must-hold list is the planner's guess — only the lead's whole regression set finds the file nobody named.
- 10:10Z WAVE 2, GROUP 4 launched: Z (the whole page: tests and findings, no source) in its worktree, cut in two at
  the plan's seam — Z-a (no browser: the helper, the fixtures and states, the census of ruling 15, every control,
  the ways out) then Z-b (browser: the two doors, the surface — Law 1 —, the four views and the keyboard) — then an
  independent verifier, then a fixer; all on Opus at high effort. Known findings were handed to it (P2V-5 the target
  box far down the rail; P2V-6 "in 115 rows across 1 swimlanes" of a crowded schedule; ".mpp" against "a schedule").
  The four workflow scripts of wave 2 (the exact prompts each agent got) are kept beside this file under `workflows/`
  as `.js.txt`: to run group 4 again in a new container, make the worktree `build/wt/Z` at the branch head, set `B`,
  `H` and the paths in `lodestar-c-wave2-g4.js.txt` to the new session's, and run it with the Workflow tool.
- 11:39Z WAVE 2, GROUP 4 (Z) RETURNED and was CARRIED IN — tests only, no source, the archive unchanged
  (SHA-256 `7c8e6f05…`, the same before and after):
  * WHAT CAME BACK (four agents on Opus, 1.07 M tokens, 90 minutes): three NEW files — `tests/lodestar/schedule_page.py`
    (the helper: 31 states built through the routes, a form reader that posts what a browser with scripting off posts),
    `tests/lodestar/test_lodestar_schedule_page.py` (505 tests) and `tests/lodestar/test_lodestar_schedule_page_browser.py`
    (162 tests). The verifier: "PASS-WITH-ISSUES", four notes / one gap (ZV-1 … ZV-4), every finding ZF-01 … ZF-10 run
    again and confirmed, thirteen mutants (two equivalent, none a real survivor). The agents' notes: `wave2/g4/`.
  * OWNERSHIP, by the lead: `git -C wt/Z status --short` lists the three files only; the worktree's archive is
    byte-identical to the tree's; `git diff --stat 56179b23 d69e6fe5 -- src tests lodestar tools` is empty (so Z's
    worktree and the main tree differ in documents only).
  * READ by the lead: the two census tables (`SLOT_TABLE`, `PAIR_TABLE`) whole, the walk, the passive check, the marked
    let-throughs (ZF-03, ZF-05, ZF-06; ZF-04 typed as the tree has it) and both files' test names. NOT read line by
    line: the helper's fixtures and the browser file (the verifier's mutants are the evidence there) — said, not hidden.
  * RUN by the lead in the main tree: the no-browser file "505 passed in 34.28s"; `ruff check .` "All checks passed!";
    `ruff format --check .` "1717 files already formatted".
  * THE LEAD'S OWN MUTANT (a scratch copy by `git archive`, `scratch/lead/g4mut`): in `lodestar_actions._kind`,
    `parts += [f"a field added: {key}" for key in added] + …` — a field's KEY in the log label. Z's no-browser file:
    **"505 passed" — the mutant SURVIVES Z**; group 1's per-action test names it
    (`test_lodestar_schedule_actions.py::test_the_log_names_the_kind_of_a_single_field_change_and_never_a_label[add]`,
    with four more: "5 failed, 169 passed"). So the whole-page walk presses every control and never READS what a press
    said: a gap, handed to the fixer as F7 (Law 1).
  * THE REGRESSION SET with group 4 in (11:41Z -> 12:06Z): **"4188 passed, 1 skipped, 2 deselected in 1508.88s", exit 0**
    (3521 before + 667 new; the skip is `LODESTAR_PRISTINE_SRC` not set). This run also closes group 3's open point
    (the set had not been run whole after the lead's caption-pin fix). Z-b's own figure for the same set, "4224 passed",
    is 36 more than the lead's count and is NOT explained (its file may have held more ids when it ran): the lead's
    figure is the one to use. COMMITTED `254ea1f9`, PUSHED 12:07Z.
  * THE LEAD'S RULINGS ON Z's FINDINGS (none of them puts a name where it must not be):
    - ZF-01 (gap) the change switch ON across two day lengths shows "Change from PRIOR: shown" and no line — FIX (F1).
    - ZF-02 / P2V-6 (gap) "in 115 rows across 1 swimlanes" of a crowded schedule — FIX, words only, a schedule's
      sentences only; an Excel list's bytes do not move (F2).
    - ZF-03: **THE TREE STANDS.** A switch is a setting of the documents, set "with or without a target" (stage C's
      core, `_slack`'s docstring); D5's backstop is for what a loaded FILE cannot support. The page hides "Show" with
      one line; a hand-made POST is one undoable step that paints nothing until a target is set. The census types "+"
      and loses its let-through (F8). Stage E may ask for more.
    - ZF-04 (note) a restored / let-go Timeline schedule has no "driving slack is on the Compare page" line — STANDS.
    - ZF-05 (gap) the three `data-ls-pick` buttons ("Choose a file" …) are dead with scripting off — FIX (F3). It was
      there in 2.4.0.
    - ZF-06 (note) Swap / Clear on an empty pair says so and makes no step — STANDS (2.4.0's world).
    - ZF-08 (note) no focus ring on a date box's 4th Tab stop (the browser's own inner control) — for the README.
    - **ZF-09 — A NUMBER, WAITS FOR THE LEAD'S OWN MODEL (stage E): the page's takeaway headline says "1 swimlanes, 0
      milestones and 400 activities on one slide" while 285 are left off and 115 are drawn** (`web/onepager.py`, shared
      with POLARIS²'s One-Pager; reproducer `scratch/Z-b/zf_crowded_headline.py`, kept in `wave2/g4/Z-b.md`). An Excel
      list that does not fit says the same today. Nobody touches it before the reset.
    - ZF-10 (note -> fix) with scripting off the slide frame is an empty box and no line says why — FIX: one plain
      line shown only with scripting off (F4).
    - ZV-2 / the wording pair: the page says "needs a .mpp in both slots", yet an MS Project XML pair takes a target
      (the verifier printed it) — FIX: "a schedule in both slots", as the action says (F5).
    - ZV-4 (gap) the weight test had no bound — THE LEAD'S BOUND: the largest pair's page at most 2,000,000 bytes
      (measured 1,363,357), one swap at most 5.0 s (measured 0.05–0.07 s: there to catch a blow-up, not to time the
      machine), at most 100 left-out names per card, the 100 written in the test (F6). The draft:
      `wave2/g4/test_weight_draft.py.txt`.
    - ZV-1: ZF-08's reproducer is `q8.py` alone. ZV-3: answered by the ruling on ZF-03.
- 11:49Z WAVE 2, GROUP 5 launched: F, the fixer of those findings (F1 … F8: brief `plan8/briefs/F.md`) — a builder, an
  independent verifier (first the Excel world's bytes, then "no number moved", then Law 1 with three mutants of its
  own), a fixer; Opus, high effort; worktree `build/wt/F` cut at `254ea1f9`. The script: `workflows/lodestar-c-wave2-g5.js.txt`.
- 12:08Z STAGE D2's PLAN launched (PLAN ONLY — nothing is built before the operator has seen it): two mappers (what
  paints; what the painters would read), a planner (the design, the sub-stages, the oracle, stand-alone briefs under the
  scratchpad's `build/plan9/`), two attackers (`truth`: numbers, Law 1, the bytes; `build`), a reviser that also words
  the operator's questions. Opus, high effort. Briefs: `briefs/D2-map.md`, `D2-plan.md`, `D2-attack.md`,
  `D2-revise.md`; the script: `workflows/lodestar-d2-plan.js.txt`. It runs beside F under a load rule (one short
  python process at a time, no browser file, no whole test directory). Every derivation the plan defines (where a
  completed span ends) is marked "NUMBERS — the lead's model checks this"; ruling 16 is OUT of it.
- THE LEAD'S CONTEXT: an automatic summary at 11:35Z brought it from 84 % to 32 %; 47 % at 12:06Z. This session goes on;
  `NEXT-LEAD-PROMPT.md` is brought up to date for the day a fresh one is cheaper.
- 12:55Z WAVE 2, GROUP 5 (F) RETURNED (three agents on Opus, 0.78 M tokens, 66 minutes) and was CARRIED IN:
  * THE BUILDER'S RETURN WAS EMPTY ("Waiting for the final run's result." — it ended its turn on a background run that
    never finished: its log stopped at 6 %). Its notes (`wave2/g5/F.md`) and the VERIFIER's verdict carried the facts:
    "PASS-WITH-ISSUES", one gap (FV-1: the new Law 1 check never read a REFUSAL of a schedule action nor the JSON door —
    a left-out task's name put into a refusal sentence stayed green) and three notes. The FIXER closed FV-1 (tests only):
    a second sweep of hand-made bodies through the form route AND `/api/<verb>` in all 31 states; red by name under
    three mutants ("5 failed", "16 failed", "19 failed") and a teeth mutant ("25 failed").
  * OWNERSHIP, by the lead: eight files modified, all the brief's; head `254ea1f9`.
  * EVERY CHANGED SOURCE LINE READ by the lead (`reports/onepager.py` 30 lines, `web/lodestar_studio.py` 36,
    `lodestar_studio.css` 3) and every deleted test line. No count, sum, date or comparison changed: `counted()` and the
    subtitle pick a word by `said.schedule and n == 1`; the one changed condition (`elif can_show and not same_day`)
    picks which line shows. `web/onepager.py` is untouched.
  * RED THEN GREEN in the main tree (tests applied first, on the unchanged source): the page file "7 failed, 532 passed",
    the card file "1 failed", the controls file "1 failed", the hygiene browser file "6 failed, 3 passed"; with the
    source: "539 passed", "24 passed", "51 passed", "9 passed".
  * THE LEAD'S OWN FINDING AND FIX: `color:var(--text)` — read by THREE rules of `lodestar_studio.css` (two of stage C's
    core, one of F's new line) and DEFINED NOWHERE (the token is `--text-primary`), so each rule silently inherited.
    A guard added to `tests/lodestar/test_lodestar_page_hygiene.py`
    (`::test_every_variable_the_studios_stylesheet_reads_is_defined_somewhere`): RED "assert ['--text'] == []", then the
    three rules read `--text-primary`: "13 passed". Of 90 variables the stylesheet reads, that was the only one undefined.
  * THE ARCHIVE REBUILT ONCE: **1,725,242 bytes, 59 members, SHA-256
    `22e131909f21ff3748dd584713f03f82dc9eb5474bc4dbee24a7366f4f25affd`**; pyz + py310 files "47 passed"; `ruff check .`
    "All checks passed!", `ruff format --check .` "1726 files already formatted", mypy "no issues found in 195 source
    files", bandit exit 0, `node --check` clean.
  * THE LEAD'S PROBES of the rebuilt archive under Python 3.10 with the real `Large Test File` pair
    (`lead-probe-g5.py.txt`, `lead-probe-g5-slack.py.txt`): the "Choose" buttons are marked script-only on both empty
    pages and a plain upload form stands there; one schedule beside an empty slot reads "Driving slack needs a schedule
    in both slots — the PRIOR slot is empty."; the slide page carries the one no-script line; the stylesheet reads no
    `var(--text)`. Two of the first probe's checks were the PROBE's own faults (a size threshold of 20,000 bytes for a
    PowerPoint of 18,831; an export asked of a pair that selected nothing) — said, not hidden.
  * **A DRIVING-SLACK NUMBER IS NOW SEEN ON THE REAL PAIR** (UNVERIFIED all session). With the first Text field as the
    swimlane, EVERY pickable task of every flag is a SUMMARY in PRIOR (no slack shows, and the toast says why). With
    the 9th flag and the 26th swimlane field: "186 flagged: 186 selected in 6 swimlanes, 0 left out" (PRIOR 185 / 1
    left out), and of 24 targets tried the one with most rows — Unique ID 5603 — shows **15 rows with values**, each to
    two decimals, each change signed (`+0.00` … `+661.11`; e.g. prior 56.00, current 686.36, change +630.36); the Excel
    export names the three columns. **SEEN, NOT CHECKED: whether those numbers are RIGHT for that target (no reference
    run for it here) — stage E, the lead's own model.** The slide draws none of it yet (stage D2).
  * THE REGRESSION SET with group 5 in (13:07:45Z -> 13:33:44Z): **"4227 passed, 1 skipped, 2 deselected in 1555.01s",
    exit 0**; the product's eleven non-browser One-Pager files "218 passed in 48.24s". COMMITTED `ab48e3ec`, PUSHED
    13:35Z. The address `raw.githubusercontent.com/…/ab48e3ec…/lodestar/LODESTAR.pyz` serves 1,725,242 bytes with the
    SHA-256 above (fetched from this container). **STAGE C IS BUILT BUT FOR RULING 16.**
  * LEFT OPEN from group 5: FV-2 (the walk never makes a single-part "Swimlane field chosen" step; group 1's test
    guards it), FV-3 (the print rule of the no-script line is redundant), the "Extremely dense" sentence of an Excel
    list in a real export (no fixture reaches it), F4 looked at in the dark view only, Windows.
- 12:57Z STAGE D2's PLAN RETURNED (six agents on Opus, 1.58 M tokens, 49 minutes) — kept whole under `plan9/`
  (`D2-PLAN.md` 50 KB, `REVISION-D2.md`, six briefs + `_COMMON-D2.txt`, the two maps, the four agents' notes):
  * SIX SUB-STAGES: D2a the layout (alone, first) -> {D2b the oracle (tests), D2t the tones, D2c PowerPoint and PDF} ->
    D2p the three browser painters -> D2e the page's line, the five-painter check, the archive. 32 owned files, none twice.
  * THE ATTACKS: 14 findings (6 `truth`, 8 `build`), 13 accepted, 1 in part, 0 refuted — among them: a legend that said
    "Shaded" with nothing shaded; a finished-part shade only 1.07–1.45 : 1 from its bar in the dark views (remedy: a thin
    "done" mark); a percent of 150 from a tampered record reaching the slide (the layout clamps); a 1000-character
    target name pushing the legend off the slide; a browser check that could not see clipping at all (BLOCKING, test
    rewritten).
  * READ BY THE LEAD: the planner's and the reviser's returns and `REVISION-D2.md` whole; of the plan, section b.2
    only. **NOT read: the rest of the plan and the six briefs — they are read, and their load-bearing lines re-run,
    before D2a is cut.**
  * **THE LEAD'S FLAG L6 (NUMBERS):** the plan ends the finished part at percent x the bar's calendar length and calls
    it approximate, saying "the reader holds no Stop/Resume". That is FALSE in part: `reports/schedule_read.py` lists
    `_Standard("Stop", "Stop", "date")` and `_Standard("Resume", …)`. MS Project's own progress bar ends at a
    working-time date, so percent x calendar length can sit a weekend away from what the scheduler sees in MS Project.
    To settle before D2a: whether the finished part should end at the file's Stop date where it has one (UNVERIFIED:
    that Stop is what MS Project's bar draws to; that the converter fills it). Put to the operator as a question.
  * NOTHING OF D2 IS BUILT. Its NUMBERS and LAW 1 items wait for the lead's own model before any merge.
- 13:36Z THE OPERATOR was given the test build of `ab48e3ec` (`TEST-BUILD.md`, its new first section) and six questions:
  the three open ones and D2's three (how the finished part looks; what gives way to long labels; where it ends).
- THE LEAD'S CONTEXT: 70.6 % at 13:34Z (the meter's WARN). A fresh lead session is now the cheaper way on.
- 23:38Z THE OPERATOR ANSWERED the six questions (verbatim and as rulings 19-24 in CONTRACT.md): (1) a Flag field — "a
  Yes/No choice"; (2) wants a Desktop icon for the new version, custom, to do the port test; (3) Chrome is their default,
  Edge not tried; (4) A — a lighter shade plus a thin line where "done" ends; (5) B — and **no task dropped: go to two
  pages, only if needed** (NEW SCOPE: more than one slide); (6) **match MS Project** for where the finished part ends.
- 23:43Z THE TEST BUILD'S OWN DESKTOP ICON made by the lead (`test-build/`): `LODESTAR-2.5-test.ico` (6,592 bytes, five PNG
  frames 256 … 16, read back by the product's own `desktop_icon.ico_frames`), drawn with the product's geometry and
  encoders, the colours turned round — a GOLD tile, a NAVY star, a teal dot — so it is told from the released icon at a
  glance (`make_test_icon.py.txt` is the generator; the 256-pixel PNG was LOOKED AT). The operator's PowerShell makes
  `LODESTAR 2.5 TEST.lnk` on the Desktop: `python "<folder>\LODESTAR.pyz" --no-shortcut`, its own icon. `--no-shortcut`
  is the point: the test build then cannot re-point the released LODESTAR's shortcut at itself (the README's "whichever
  was started last"). **UNVERIFIED: every step of it on Windows** (the lines mirror `shortcut.powershell_script`).
- 23:47Z TWO MAPPERS launched on Opus (`briefs/D3-map.md`; maps to the scratchpad's `build/maps10/`): `msp` — where MS Project
  ends the finished part of a bar, from Microsoft's own pages, the vendored converter and COUNTS over the two real
  schedules; `pages` — everything that assumes one slide, the byte pins, the split's design options, the size of the work.
- ~23:55Z THE OPERATOR'S SECOND MESSAGE (rulings 25-27 and the port observation, verbatim in CONTRACT.md): the Desktop icon
  worked on Windows; the port is the SAME (47810) on a second start; 7 B — a second slide first, **every label stays
  whole** (this supersedes "extra fields give way first"); 8 A — **as many slides as needed**; 9 A — **Excel lists too**.
  The `pages` mapper's item (4), "labels giving way", is therefore moot; its other items stand.
- 23:57Z THE TWO MAPS RETURNED (Opus, 0.51 M tokens, 10 minutes; kept under `plan10/maps/`, notes under `plan10/notes/`):
  * `msp` — IN THE OPERATOR'S OWN FILES every saved Gantt view draws its "Progress" bar from Actual Start to Complete
    Through, for Normal tasks, never for a summary (30 views, read through the converter's `GanttChartView.getBarStyles`).
    Microsoft Learn defines Complete Through as Actual Start plus Actual Duration; it is not an element of the XML. Every
    in-progress task of both files carries `Stop` (108/108, 92/92); `Stop` equals the calendar walk on 86/108 and 70/92 —
    the misses are mostly SPLIT actual work; **percent x calendar length (stage D2's planned rule) is more than a day off
    `Stop` on 93/108 and 92/92: the lead's flag L6 stands, plan9's `progress_x` falls.** `schedule_read` keeps `std:Stop`
    on every task. ONE CHECK FOR THE OPERATOR'S EYE: Unique ID 6997 of `Large Test File.mpp` (2024-11-01 -> 2025-03-14,
    51 %): the bar's finished part ends about 7 Feb 2025 (`Stop`), 9 Dec 2024 (the walk) or 8 Jan 2025 (percent x length).
    NOT REACHED there: support.microsoft.com (blocked), whether the converter stores or computes `Stop`, any render.
  * `pages` — one slide holds 115 rows at the smallest sizes (59 at a 5.0 pt label); the PDF writer already makes pages,
    the PowerPoint writer only `slide1.xml`; the record belongs to no slide and the released 2.2.2 / 2.4.0 readers opened
    a hand-made two-slide deck; the byte pins are `test_record_2_2.py`'s 14 digests, of a list that fits; about 20 tests
    on left-off rows move by name; the names once "left off, named below" already left in the notes, the annex and the
    Notes sheet (G50), so several slides let nothing new leave. A FOURTH QUESTION FOR THE OPERATOR: how small the text
    may get before another slide starts.
  * NONE OF THIS IS RE-RUN BY THE LEAD YET: it is testimony for the planner, which re-runs it, and for the lead at build.
- 23:59Z ONE PLAN launched on Opus (`briefs/D3-plan.md`; script `workflows/lodestar-plan10.js.txt`; output to the
  scratchpad's `build/plan10/`): stage D2 as rulings 22 and 24 change it (default: the finished part ends at `Stop`,
  one named switch to the calendar walk) and MORE THAN ONE SLIDE (rulings 23, 25-27) — a planner, two attackers
  (`truth`, `build`), a reviser that words at most four questions for the operator and an honest range of agent-hours.
- ~00:00Z (12-06) THE OPERATOR'S THIRD MESSAGE: "10.  B" — ruling 28: the text stops shrinking at a readable size (5.0 pt);
  what does not fit goes to another slide. The planning run (3 minutes old, planning the OTHER default) was STOPPED by the
  lead and started again at 00:02Z with ruling 28 in its brief (`briefs/D3-plan.md`, `workflows/lodestar-plan10.js.txt`
  as re-launched). STILL WITH THE OPERATOR: the one bar by eye in MS Project (Unique ID 6997); Chrome's translate offer.
- THE LEAD'S CONTEXT: 88 % at 00:01Z (the meter's WARN_85). The hand-off documents are current; an automatic summary is
  expected before the plan returns.
- 01:09Z (12-06) THE PLAN IS BACK (run `wf_4d44c93f-261`, four Opus agents, 67 minutes, 337 tool uses; nothing of the
  repository edited by them). KEPT WHOLE in `plan10/`: `PLAN-10.md` (as the reviser rewrote it), `REVISION-10.md` (18
  findings of the two attacks: 17 accepted, 1 in part, 0 refuted), 24 briefs + `_COMMON-10.txt`, the four notes.
  WHAT IT SAYS: 19 sub-stages in 9 groups; paging comes before D2 in each file; ONE switch `paged` (default off =
  POLARIS²'s bytes; LODESTAR on); the finished part is the FRACTION `done_part` = (Stop - Start) / (Finish - Start)
  of the file's own instants (`PROGRESS_END = "stop"`, its other value `"walk"`, both built and tested); the split is
  FEWEST slides, whole swimlanes only when that costs no slide; a risk rides with its swimlane; "(continued)" in the
  drawn lines only; one colour per swimlane across slides; the record stays ONE and gains a 12th cell "Done part";
  `/api/state` gains `slides` only when n > 1; print of n slides is a redesign (its own sub-stage). ITS ESTIMATE: 40 to
  80 agent-hours (about 55), 14 to 27 hours of wall time — an estimate, not a measurement.
- 01:11Z-01:15Z THE LEAD RE-RAN, on its OWN copies (`scratch/lead/p10/`: `tree` = `git archive 2ba98ec3`; `r28` = a
  copy of the planner's ruling-28 prototype, its 4 hunks READ; both `.mpp` files converted AFRESH — they differ from the
  planner's XML in `<CurrentDate>` alone):
  * capacity (`p_cap.py`, tree): `lanes=1 fits 115 (row_h 3.62 label 3.40)`, `largest n with row_h>=7.0: 59 (label
    5.00)`; `lanes=6 fits 105`, `… 54 (label 5.00)`. HOLDS.
  * the finished part (`p_frac.py`): `Large Test File` UID 6997 `start 2024-11-01 08:00 finish 2025-03-14 17:00 Stop
    2025-02-07 17:00 pct 51.0 frac 0.7376`; 108 in-progress tasks, none without a fraction, `min 0.0026 max 0.9963`;
    `Large Test File2`: 92, `min 0.0023 max 0.956`, and THE SAME UID 6997 there: `finish 2027-10-12 11:58 … pct 52.0
    frac 0.0915` — A TASK 52 % COMPLETE SHADED OVER 9 % OF ITS BAR, because the rest of its work was pushed far out.
    That is what "where the done work stops on the calendar" means; it is NOT the percent. THE OPERATOR IS TOLD.
  * the census (`r24_census.py`): `stop==walk (instant)` 86 of 108 and 70 of 92; `Stop AFTER the status date` 3 (UIDs
    5505, 4616, 1489) and 0; the 22 differences `[-3, -3, 1, 2, 9, … 290]` days, the same list in both files. HOLDS.
    (`Resume > Stop` on 105 / 92 tasks is NOT evidence of splits: 17:00 to the next 08:00 is the ordinary case.)
  * the split (`p_greedy.py`, r28): `[30, 30, 30, 30]` by lane 4 slides, filled 3; `[20, 45, 20, 45]` 4 / 3; `[58, 2,
    58, 2]` 4 / 3; `[40, 40, 40]` 3 / 3; `[10]*12` 3 / 3. HOLDS (a stand-in split, not the plan's code).
  * the byte pins (`test_record_2_2.py` on r28): `22 passed in 2.90s`; THE LEAD'S OWN red twin (`BAR_F` 0.68 -> 0.66
    in a second copy): `5 failed, 17 passed`. So ruling 28 alone leaves a list that FITS byte-equal, and the file can
    fail. The planner's 41 moved tests (23 + 11 + 4 + 2 + 1 in its five batch files, READ, not re-run).
  * THE LEAD'S OWN PROBE (`lead-probe-p10-small-text.py.txt`, r28): of the population's 534 slides that fit ONE slide
    at the readable size, none has a label or a legend under 5.0 pt, and 9 (4 Timeline, 5 Compare) carry a SWIMLANE
    NAME at 4.5 pt.
- THE LEAD'S RULINGS ON THE PLAN'S QUESTIONS (QC-3: what the lead attacked, and what fell):
  * Q2 FALLS as defaulted. Ruling 28's words are "the text stops shrinking at a readable size", not "the label".
    In the paged path NOTHING drawn is under 5.0 pt — swimlane names and the legend included — but for a forced
    slide, which the page says. P1a measures what that costs on the population (9 one-slide cases today) and comes
    back if it adds a slide to any other case. The brief `P1a.md` must be changed before G1 starts.
  * Q6 (LAW 1) STAYS OPEN, the lead's: the fraction with the item's start and finish gives the Stop date back to
    about a day, so "no calendar date leaves" is not true as written. The lead leans to the NARROW form (the cell
    for the slot whose finished part a slide can draw); decided at group 2's carry-in, where `S` lands, after a read
    of how the prior slot can come to be drawn.
  * Q1, Q4, Q7-Q12: the defaults stand. Q3 and Q5 are the operator's (questions 12 and 13 below).
  * O4 is NOT ASKED: POLARIS² is frozen by the operator's standing word, so it stays as it is; the operator is told.
  * NOT READ BY THE LEAD YET: the 24 briefs (each is read whole before its group starts; the operator's answers
    change three of them). UNVERIFIED still: everything the plan's (g) lists.
- CORRECTION (01:19Z; this entry first said 01:45Z, a guessed clock — `date -u` read 01:20Z after its push): commit `5d88c3c4` said here, and in NEXT-SESSION.md and NEXT-LEAD-PROMPT.md, that the operator
  "was shown the plan ~8:35 PM ET and asked for go and three answers (11, 12, 13)". THAT WAS WRITTEN BEFORE IT WAS DONE,
  AND IT WAS NEVER DONE (the lead's fault: a record of an act not yet made). What happened instead is the next entry.
- 01:16Z THE PUSH OF `5d88c3c4` WAS REFUSED: the branch held two commits this session lacked — `6f9e1f19` (00:03Z) and
  the merge `49dad5fc` (00:27Z), both by ANOTHER LEAD SESSION, "A175" (`session_01DbUKyy8J4S1Vw9LizPRXY6`, created
  23:40Z from this session's own NEXT-LEAD-PROMPT.md; `get_session`: model `claude-opus-5-5`, `user_switched_model`
  the same; its record `wip/notes/session9/S9-lead.md`). Merged here as `3284188e` (a merge commit; documents only:
  2 files under `session9/`). SO TWO LEADS WORKED ONE BRANCH FROM 23:40Z, and the operator answered questions in both.
  THE LESSON: a prompt for a fresh lead is an invitation; the old lead must ask "has it been started?" at every turn
  (`git ls-remote` showed nothing until A175's first push at ~00:27Z; `list_sessions` would have, from 23:40Z).
- READ FROM A175's OWN RECORD AND ITS SESSION EVENTS (the API; testimony of what the operator chose THERE, not typed here):
  * 00:10Z-00:15Z, question boxes: the finished part ends "At the Stop date (Recommended)"; "Shade + thin line
    (Recommended)"; "A Flag field"; in their own words "Figure out a way to show all request fields on all tasks even if
    you have to go to two pages or more.  The goal is to keep it all on one-page."; pagination "Inside 2.5.0".
  * 01:07Z "Which one should lead from now on?" = "A175, this one (Recommended)".
  * 01:13Z "What should A174 do?" = "Finish plan10 first"; POLARIS²'s page = "Give it extra slides too"; a swimlane's
    continuation marked "(continued)" = "Yes, that's fine (Recommended)"; 11 x 17 paper = "Later (Recommended)".
  * A175 holds TWO plans of its own in ITS scratchpad (not on the branch at 01:20Z): a revision of plan9's D2a for the
    stored Stop (`REVISION-D2a-L6.md`, `briefs/D2a-r2.md`, `RECHECK-1807d003.md`) and a pagination plan (`planP/`:
    `P-PLAN.md`, `REVISION-P.md`, `map-23.md` — it read CONTRACT ruling 9 and the shelved 2.3 branch
    `claude/lodestar-app-updates-q4xos3`, which plan10 did NOT). It waits for plan10 to compare, then builds.
- SO A174 STANDS DOWN AS LEAD once plan10 is on the remote: no question 11-13 is asked here, no "go" is asked here,
  nothing is built here, no workflow is running here. A174's rulings above (Q2, Q6, O4) are now A174's ADVICE to
  A175, which leads.
- FOR A175, WHEN IT COMPARES THE PLANS — what this lead would check first (each re-run above, on real files):
  1. PLACING THE FINISHED PART BY A DATE (`REVISION-10.md` T-01, PLAN-10 b.2 and (e) row 17): LODESTAR's bar runs from
     a start DATE to a finish DATE, so `x_of(Stop date)` drew a 90 % task whose Stop is on its last day WHOLE and a
     20 % task whose Stop is on its first day as NOT STARTED. plan10 draws the FRACTION (Stop - Start) / (Finish -
     Start) of the file's instants. Does "the stored Stop, reduced by the Finish rule" survive `r24_false.py`?
  2. WHAT THE STOP DATE LOOKS LIKE: UID 6997 is 51 % complete with 74 % of its bar shaded in `Large Test File`, and
     52 % complete with 9 % shaded in `Large Test File2` (its finish moved to 2027-10-12). Right by MS Project's rule,
     and a reader will take the shaded part for the percent. THE OPERATOR SHOULD BE TOLD in plain words (A174 told
     them in its last message).
  3. LAW 1: whatever the record carries for the finished part (a Stop date in A175's plan, a fraction in plan10) is a
     field the analyst did not select, and it travels for PRIOR items that no slide shades (`build_payload` writes
     both slots; T-05). plan10's Q6 is open on it.
  4. RULING 28 (CONTRACT.md since `2ba98ec3`; A175's question box of 01:09Z says its plans "already use your rulings
     19-28"): the text stops at a readable size. Measured here on a ruling-28 prototype: a 5.0 pt label holds 59
     rows (54 in six swimlanes), and 9 one-slide population cases still carry a swimlane NAME at 4.5 pt.
  5. POLARIS²: plan10 keeps it on one slide behind a switch (b.10) and shows what breaks without one — its painters
     and page do not loop, so slide 2 would be silently dropped. The operator's "Give it extra slides too" (01:13Z,
     in A175) overturns plan10's default: that work is NOT in plan10's 19 sub-stages or its 40-80 agent-hours.
  6. plan10's own UNVERIFIED list (PLAN-10 (g)) and the 41 tests ruling 28 moves ((f)).
- 01:20Z PUSHED: `49dad5fc..5f6c5e3c` (plan10, this record, the merge of A175's two commits); `git ls-remote` = `5f6c5e3c`.
  The document guards "191 passed" before each of the two commits; no source, test or archive file moved since
  `ab48e3ec`, so no regression set was run for these documents. A175 was told by `send_message` (facts only).
  A174 takes no further step unless the operator asks here.
