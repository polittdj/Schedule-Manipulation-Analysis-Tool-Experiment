# Brief D — the server's doors: a GET from another origin, a JSON body that names a field twice, the Windows bind (group G1)

Your id: `D`. Group G1 beside A and P1 (they share none of your files). You build NO markup, NO script, NO action.
CONTRACT parts: R-L1 (all seven points), D5 (last bullet), D7. Stage C's core already built the four form routes and their fixed
landings (`_FORM_ROUTES`, `_LANDING`, `_FIELDS_LANDING`, `_landing` — keep them).

## You OWN
`src/schedule_forensics/lodestar/server.py`, `tests/lodestar/test_lodestar_server.py`.

## IN (anchors by name: `_gate`, `_json_body`, `_consume`, `_csrf_safe`, `_same_origin`, `LodestarServer`, `server_bind`)
1. **A GET from another origin (R-L1 (4); attack SKC1-04). LAW 1 — the lead's model checks this.** Reproduce FIRST on your unchanged
   worktree: `PYTHONPATH=<wt>/src python $B/scratch/Crest-plan/probes/p2_get.py <wt>` printed on `89e70076`: "form refusal -> 303
   /onepager-compare#lsSlack", "cross-site image GET /api/state -> 200 | carries the refusal sentence: True", "analyst's next page
   still shows the sentence: False" — a page of another origin cannot READ the answer but TAKES the one-shot sentence. Build, in
   `_gate`, before routing and for static files too: a GET or HEAD whose `Sec-Fetch-Site` is `cross-site` or `same-site` is answered
   ONLY when it is a top-level navigation to a document (`Sec-Fetch-Mode: navigate` AND `Sec-Fetch-Dest: document`) **of a PAGE path —
   `/`, `/launch` and the two studio routes of `PAGES` (`/onepager`, `/onepager-compare`), from ONE fixed table** (attack SK8L-01: a
   navigation is not enough — `window.open('/api/state')` or a `location` change to `/export/*` is one too; executed on 89e70076 by
   `$B/scratch/Crest-law1/p_law1.py`, re-run by the reviser: "E1 cross-site NAVIGATE+document GET /api/state -> 200 | takes sentence:
   True | analyst's next page shows it: False" and "E1b cross-site NAVIGATE /export/pdf/onepager-compare -> 200 attachment"). Every
   other such request — `/api/*`, `/export/*`, `/static/*`, `/favicon.ico`, any other path — is refused as a cross-site POST is (403
   "cross-site request refused", `no-store` as every refusal already carries). `same-origin`, `none` and a request with NO
   `Sec-Fetch-Site` (an old browser; a client that is no browser) are answered as today — the header-less client is the adversary
   R-L1 (4) names, and it can still take the sentence: pin that as a named limit. **A SECOND named limit (SK8L-01):** a cross-site
   navigation to a PAGE path is answered and its page shows (and so consumes) the one-shot sentence — in the window that navigation
   opened, in front of the analyst, never readable by the other origin (the reviser's `$B/scratch/Crest-revise/p_nav.py`: "N1 cross-site
   NAVIGATE page /onepager-compare -> 200 | page shows sentence: True | analyst's next page shows it: False"). Pin it by name.
2. **A JSON body that names a field twice (attack SKC1-08) — consistency, not a browser defence (attack SK8L-04).** No browser page can
   send it: a cross-site JSON POST is 403 and a preflight is 405 already (Crest-law1's `p_opt.py`, re-run: "preflight OPTIONS /api/slack
   -> 405", "cross-site JSON POST -> 403"), and the page's script builds an object (`JSON.stringify`). It holds the two doors to ONE rule
   against a client that sends no fetch headers (R-L1 (1) accepts that client). Say it so in the docstring. Today `{"show":"off","show":"on"}` turns the switch ON (planner's probe
   p1: "200 state(target,show,change) = (4, True, False)"): the form door keeps the FIRST of a repeated field, the JSON door the LAST.
   `_json_body` refuses a repeated key by name — `json.loads(…, object_pairs_hook=…)` — 400 "a request field is repeated", before the
   lock is taken, nothing changed, nothing logged; preview calls included.
3. **The Windows bind (R-L1 (6); attacks SK8L-02, SK8L-03, SK8A-03).** `LodestarServer.allow_reuse_address` is 1 today (inherited) and `server_bind` calls
   `socketserver.TCPServer.server_bind`, which sets `SO_REUSEADDR` whenever it is set (read the 3.10 source:
   `if self.allow_reuse_address: setsockopt(SO_REUSEADDR)`). Microsoft documents that on Windows a second bind to a port so bound
   SUCCEEDS, from another account too. In ONE place, with the reason: a PURE function
   `_bind_options(os_name: str) -> tuple[tuple[int, int, int], ...]` — the `(level, option, value)` set before the bind: on `"posix"`
   `SO_REUSEADDR` 1 (today's behaviour, kept); on `"nt"` NO `SO_REUSEADDR` and `SO_EXCLUSIVEADDRUSE` 1 (Microsoft Learn, "Using
   SO_REUSEADDR and SO_EXCLUSIVEADDRUSE": "All server applications must set SO_EXCLUSIVEADDRUSE"; `getattr(socket,
   "SO_EXCLUSIVEADDRUSE", …)` — the constant exists only on Windows' Python). `LodestarServer.allow_reuse_address = False` and
   `server_bind` applies `_bind_options(os.name)` itself, reading `os.name` AT BIND TIME (so a test can monkeypatch `server.os.name`),
   then binds as `socketserver.TCPServer.server_bind` does. The reviser read the page's two tables (same account / other account): for a
   first bind on a SPECIFIC address (LODESTAR binds 127.0.0.1) the "Default" and "SO_EXCLUSIVEADDRUSE" rows are the same ("Success |
   INUSE | Success | ACCESS | INUSE | INUSE": a second SO_REUSEADDR bind on that address → ACCESS) while the "SO_REUSEADDR" row lets
   it succeed — so unsetting SO_REUSEADDR is the fix for both accounts BY THE TABLE, and SO_EXCLUSIVEADDRUSE is the page's own
   recommendation on top (lead question L-i). Its one cost — a port so held is not re-bindable at once after close — is harmless here:
   `lodestar/__main__.py` falls back to `serve(0)` on `OSError`. POSIX unchanged. UNVERIFIED on Windows: say so; give the operator's
   check (start LODESTAR twice: the second window must show another port).
4. **`no-store` on the four schedule routes in the server file's own pins**: add `/onepager/mapping`, `/onepager-compare/mapping`,
   `/onepager-compare/target`, `/onepager-compare/slack` (their 303s) to the hardening matrix that pins `Cache-Control` per answer.

## Red first — tests BY NAME (`tests/lodestar/test_lodestar_server.py`)
- `test_a_get_from_another_origin_neither_reads_nor_takes_the_one_shot_sentence[cross-site-image|same-site-image|cross-site-fetch|same-site-iframe|cross-site-navigate-api-state|same-site-navigate-api-state]`
  — a form refusal leaves the sentence; the foreign GET is 403; the analyst's next page still shows it. RED on the unchanged tree.
- `test_a_static_file_asked_from_another_origin_is_refused` — RED on the unchanged tree.
- `test_a_navigation_from_another_origin_to_anything_but_a_page_is_refused[api-state|export-xlsx|export-pdf|export-pptx|static|favicon]`
  — `Sec-Fetch-Mode: navigate`, `Sec-Fetch-Dest: document`: 403, no download starts (SK8L-01). RED on the unchanged tree (200).
- `test_a_navigation_from_another_origin_to_a_page_shows_the_sentence_there` — the second named limit (SK8L-01), pinned.
- `test_a_link_from_another_page_still_opens_lodestar[cross-site|same-site]` — navigate + document: 200 (green before and after; see it
  red under your mutant 1 below).
- `test_a_get_with_no_fetch_metadata_is_answered_as_before` — 200, and it DOES take the sentence (the named limit).
- `test_a_studio_call_that_names_a_field_twice_is_refused[title|show|target|preview]` — 400 by name, session unchanged, log unchanged.
  RED on the unchanged tree.
- `test_lodestar_does_not_share_its_port_where_a_second_bind_would_succeed` — `_bind_options("nt")` holds no `SO_REUSEADDR` and holds
  `SO_EXCLUSIVEADDRUSE` 1; `_bind_options("posix")` is `SO_REUSEADDR` 1 alone; with `server.os.name` monkeypatched to `"nt"` and
  `setsockopt` of the unknown-here `SO_EXCLUSIVEADDRUSE` recorded rather than applied, a served `LodestarServer`'s socket reads
  `getsockopt(SOL_SOCKET, SO_REUSEADDR) == 0` (Crest-arch's proposal, SK8A-03). RED on the unchanged tree (no function; and
  `a3_bind.py`, re-run: "SO_REUSEADDR on first socket 1").
- `test_a_second_lodestar_on_a_served_port_is_refused_here` — a LINUX CONTROL, not proof (SK8L-03 / SK8A-03: `p_law1.py` re-run printed
  "E6 second bind on Linux (flag ON, unchanged tree) -> OSError: 98" and "E6' second bind with flag OFF -> OSError: 98": green before
  the fix and under every mutant). Say so in its docstring; never count it as a red.
- the four routes' rows in the `Cache-Control` matrix — see each red under a handler mutant that drops the header on a 303.

## Pins
MOVE: none expected. A test that pins a cross-site or same-site GET to 200 moves by name (report it). MUST HOLD: all of
`test_lodestar_server.py` (`_CSRF_CASES` and its two tests, the hardening matrix, `test_quit_answers_then_stops_serve_forever`,
`test_a_result_whose_slot_changed_meanwhile_is_refused_never_committed[…]`, `test_every_export_a_loaded_page_offers_is_served`);
`tests/lodestar/test_lodestar_studio_api.py`; `tests/lodestar/test_lodestar_studio_schedule_controls.py`; (browser)
`tests/lodestar/test_lodestar_studio_browser.py` and `tests/lodestar/test_lodestar_frame_browser.py` — the page's OWN requests are
same-origin and must all still be answered (session 7's reviser measured "0 of 1,855 GETs refused" with this rule in memory: testimony —
re-measure it by those two files).

## Mutants (at most 3)
The rule refusing on `cross-site` alone (the same-site image must be named red); the repeated-key check skipped for preview calls;
`_bind_options("nt")` returning the posix set (SO_REUSEADDR on) —
the monkeypatched-`nt` socket assertion must go red by name (a mutant that only flips the class attribute survives on Linux: SK8A-03).

## Gate (after the common gate)
`tests/lodestar/test_lodestar_server.py`; then `tests/lodestar/test_lodestar_studio_api.py tests/lodestar/test_lodestar_studio_schedule_controls.py`;
then (browser) `tests/lodestar/test_lodestar_studio_browser.py`; then (browser) `tests/lodestar/test_lodestar_frame_browser.py`; the
3.10 archive probe: the server started from the archive, a cross-site image GET refused, a repeated key 400, one form post to each of
the four schedule routes 303. REBUILD NEEDED (`server.py` is an archive member).

## Renders
None: nothing new stands on the page — say so.

## Return adds
The GET rule in one sentence (its page-path table); the two named limits (a header-less client; a navigation to a page shows the
sentence in its own window); the operator's two-minute Windows check.

## Common to every brief of the rest of stage C (part of THIS brief: read it)
B = `/tmp/claude-0/s/422178489013/scratchpad/build`. Read FIRST `$B/COMMON-S8.md`, then `docs/STATE/lodestar-2.4-build/STAGE-RULES.md`,
then the CONTRACT parts named above (`docs/STATE/lodestar-2.4-build/CONTRACT.md`). The plan you belong to, with what stage C's core
already built (its table (a)): `$B/plan8/REST-OF-C-PLAN.md`. Everything there and here is TESTIMONY: the tree is the truth.
- CHECKOUT: `$B/wt/<your id>`, a worktree the LEAD makes, detached at the head the lead names when it launches you (your group's
  predecessors carried in). Absent, or not at that head: STOP and say so. Edit ONLY there, ONLY the files you OWN. A file you find you
  must touch and do not own (a pin included): STOP, say so in your return. Never `git add/commit/push/stash/checkout/reset`.
- IMPORT TRAP: every python / pytest / mypy is `cd $B/wt/<id> || exit 1; PYTHONPATH=$B/wt/<id>/src python …`; prove it once in notes.
- NOTES `$B/notes/<id>.md`, AS YOU GO (done / each red-green pair with command and summary line / in progress / exact next step /
  UNVERIFIED). Scratch `$B/scratch/<id>/`. If your notes already exist a predecessor was stopped: read them, verify by running, continue.
- QC-3 FIRST, before any edit: find every anchor below BY NAME in your worktree; write down the assumptions your part rests on; attack
  each with an executed check on the unchanged worktree; record what fell. A premise that falls changes your build: say so.
- THE PAGE'S RULES (stage C's, kept): no checkbox; a one-button control is a form with HIDDEN field(s) and ONE submit button that carries
  NO name and whose accessible name says what it acts on; no form carries two successful controls of one name; no control uses `form=`;
  a card is a sibling of its slot's upload form; what turns an option ON or SETS it is hidden where it cannot work (ONE plain line,
  `ls-plain` with `data-ls-stands-for`), what turns it OFF or CLEARS it stays wherever a document holds the state; only `action=clear`
  clears a target; `mapping` keeps what a body does not name; every attribute that carries a key, a label or a name is QUOTED and
  escaped (`html.escape(…, quote=True)`; a key holds spaces and `%`); every control you add has a stable `id` and its `data-ls-option`;
  colours only from tokens; no new class declares `visibility` (the print rule hides the rail by it); no new key of `/api/state`, no
  growth of its `loaded` object, no new session attribute; the tour stays 7 steps; archive members stay std-lib only and Python 3.10.
- LAW 1 (marked "LAW 1 — the lead's model checks this" where an item touches it): a log label, a toast and a sentence that leaves carry
  the action, the slot and at most a Unique ID — never a field's alias, a task's name or a value. PAGE-ONLY (never an export, the record,
  a log label or a print): a left-out task's name (G35), the name of a target that is not drawn (G49), a field's label in a picker.
  NEVER anywhere: a standing list of the schedule's tasks; the Title, Subject, Author, Company, Manager, Category, Keywords, Comments,
  the project Name; a task's Notes. LAW 2: a missing value is an em dash on the page and an EMPTY cell in Excel, never 0.
- B11's CENSUS (`tests/lodestar/test_lodestar_schedule_words.py`) reads the SOURCE: a function of a sentence module whose literal holds
  "row", "column", "sheet", "skipped" or "usable" must be typed in its `TABLE`, and a typed function that no longer carries one is red
  too. Write without those words ("tasks", "fields", "the tables", "blank"). A schedule is not "a list" and holds no "rows" (the lead's
  ruling on B11's V3). Only the sub-stage that OWNS the census file may change its `TABLE`.
- AN EXCEL LIST'S WORLD DOES NOT MOVE: `tests/reports/test_record_2_2.py` is the tripwire (red = STOP).
- RED BEFORE GREEN: every test you add or re-pin is SEEN failing in the state where its claim is false (command + summary line in your
  notes). At most 3 mutants of your own, each in a scratch COPY, each red BY NAME. Never skip, delete or loosen a test. A pin moves by
  name, for a stated reason.
- THE GATE (your brief adds its files): ONE pytest process at a time, `python -u -m pytest <files> -q -p no:cacheprovider`, the summary
  line read; whole-tree `python -m ruff check .` and `python -m ruff format --check .`; `python -m mypy src/`; `bandit -q -r src` (only a
  non-zero exit fails); `node --check <file>` for each `.js` you touched. If you touched an archive member: `python tools/lodestar/
  build_lodestar.py` INSIDE YOUR WORKTREE, then `tests/lodestar/test_lodestar_pyz.py` and, with `LODESTAR_PYTHON310=/root/.local/share/uv/
  python/cpython-3.10-linux-x86_64-gnu/bin/python3.10`, `tests/lodestar/test_lodestar_py310.py`; and a std-lib probe under that 3.10
  with `PYTHONPATH=<wt>/lodestar/LODESTAR.pyz` that exercises what you changed. Say "REBUILD NEEDED" all the same (the lead rebuilds).
  The rebuilt `lodestar/LODESTAR.pyz` in your worktree is YOUR TEST ARTIFACT ONLY (attack SK8A-07: every source sub-stage of a group
  rewrites that one tracked file): the lead carries in your `src/` and `tests/` changes, NEVER your `.pyz`, and rebuilds once per group.
  Environment-only reds (red on the pristine tree too): the two `pdfdetach` tests of `tests/reports/test_pdf_export.py`;
  `tests/web/test_onepager_caption_browser.py::…[3]` / `[40]`.
- RENDERS: a browser through `tests/web/browser_chrome.chrome_kwargs()`, ONE at a time; four views (Dark, Bright, High contrast,
  Console) with scripting on, Dark only with scripting off (a no-script page has one view); save under `$B/scratch/<id>/shots/`; LOOK
  (Read tool) only at your brief's budget and write what you saw. No port 8797-8813, not 47931.
- FIXTURES: hand-built MS Project XML in the test (the C-core file's `plan()` is the model: `tests/lodestar/test_lodestar_studio_schedule_
  controls.py`; a test module may import another by bare name — `test_lodestar_py310.py` does). NEVER a new file under `tests/fixtures/`
  (a new `<Project>` there moves the corpus pin `(29, 2141)`). Two day lengths: CURRENT's `<ToTime>17:00:00</ToTime>` → `19:00:00`
  gives per_day 480 / 600 (the planner's probe `$B/scratch/Crest-plan/probes/p1_notbuilt.py`).
- RETURN (under 300 words): status; what was built (names); each red / green pair (command + summary line); pins moved (file::test, old
  → new, why); the tripwire's line; mutants; renders looked at (how many, what you saw); files changed; "REBUILD NEEDED"; the gate's
  lines; what fell in your QC-3; UNVERIFIED; findings for the lead. Your brief may add to it.

## The lead's rulings (2026-12-05 05:39Z) — read `$B/plan8/LEAD-RULINGS-8.md`; for D: L-i is BOTH, and ONE added item
5. **(the lead's) A proof on the real platform.** See LEAD-RULINGS-8.md, L-i: if `tests/lodestar/test_lodestar_py310.py`'s shape lets
   you, ONE test there — no skip, a branch on the platform — that a second bind (made the attacker's way, `SO_REUSEADDR` set) on a
   running LODESTAR's port is REFUSED on Windows (CI's windows-latest job runs that module) and is the Linux control on POSIX. You OWN
   that file for this one test. If its shape does not allow it, say why in your return and leave the file untouched.
