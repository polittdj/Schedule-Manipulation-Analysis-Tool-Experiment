# Brief C1a — the SERVER's doors: four form routes and their landings, a GET from another origin, a repeated JSON field, the Windows bind

(C1 was cut in three in the plan's attack: C1a the server, C1b the script, C1c the page's hygiene. They share no file.)
Read `$B/COMMON-S7.md`, then `$B/plan/briefs/C-COMMON.md`. Then: CONTRACT D5 (its last bullet) and G31 / G46 for the server's habits;
`$B/plan/STAGE-C-PLAN.md` §2.1 (3), (4), (6), §2.4, §3 rows 10, 12, 23, 35, 36; `$B/plan/REVISION-C.md` rows SKC1-04, SKC1-08, SKC3-04;
`$B/maps/C-M1.md` §2, §7.4; `$B/maps/C-M2.md` §4 (the port), §5 (Cache-Control). Group 1.
You build NO control, no markup and no script: you make the doors the forms of C5a, C5b, C6 and C9 will use.

## You OWN
`src/schedule_forensics/lodestar/server.py`, `tests/lodestar/test_lodestar_server.py`.

## Build (anchors by name: `_FORM_ROUTES`, `_LANDING`, `_post`, `_gate`, `_json_body`, `LodestarServer`)
1. **The routes.** `_FORM_ROUTES` gains `/onepager/mapping` (mapping, timeline), `/onepager-compare/mapping`, `/onepager-compare/target`,
   `/onepager-compare/slack` (compare). The actions need no change: executed with the routes put in memory — 404 × 4 before, 303 × 4
   after, four log steps (`$B/scratch/C-plan/q3_forms.out`). Re-run that on your worktree first.
2. **The landings.** A form post lands on its own card, not at the top of the page: `mapping` → `#lsFields` on the Timeline,
   `#lsFieldsPrior` / `#lsFieldsCurrent` by the form's `slot` on Compare; `target` and `slack` → `#lsSlack`; `links` → `#lsLinks` as
   today. The fragment is ONE OF A FIXED TABLE, chosen by the action, the page and a slot that is exactly `prior` or `current` — never
   built from the form's text (it goes into a `Location` header).
3. **`Cache-Control`.** Every answer is `no-store` by the handler's default: add your four routes' answers to the two pins that say so
   (the exports' and the hardening matrix's).
4. **A GET from another origin (SKC1-04; plan L19).** Executed (`$B/scratch/skc-law1/p3_browser.py`, part B — run it first): a page
   served by another loopback port holds `<img src="http://127.0.0.1:<port>/api/state?page=compare">`; the browser may not READ the
   answer, yet the request reaches `_consume` and the one-shot sentence a no-script form post left is gone — a refusal turns silent.
   `_gate` holds a POST to the cross-site rule and a GET to the Host rule alone. Now: a GET that carries `Sec-Fetch-Site: cross-site` or
   `same-site` is answered ONLY when it is a top-level navigation to a document (`Sec-Fetch-Mode: navigate` AND `Sec-Fetch-Dest:
   document` — a link from another page, POLARIS²'s included, still opens LODESTAR); every other such GET is refused as a cross-site
   POST is, before routing, static files included. A request with NO `Sec-Fetch-Site` (an old browser; a client that is no browser) is
   answered as today — that client is the adversary plan §2.1 (4) names, and the README says it can take the sentence.
   Measured by the reviser with this rule in `_gate` in memory (`$B/scratch/C-revise/plug/rev_getgate_plugin.py`): the server, API
   and restore files "215 passed", the two browser files "104 passed"; of 1,855 GETs none was refused — the page's own requests are
   same-origin. Run it on your worktree first; no skeptic has attacked this rule.
5. **A JSON body that names a field twice (SKC1-08).** `title=FIRST&title=LAST` by form sets FIRST; the same by JSON sets LAST
   (`json.loads` keeps the last of equal keys) — `{"show":"off","show":"on"}` turns the switch ON. `_json_body` refuses a repeated key
   by name (an `object_pairs_hook`): 400, "a request field is repeated".
6. **The Windows bind (plan L7; R-L1 (6)).** `LodestarServer` inherits `allow_reuse_address = 1`. Microsoft documents that on Windows a
   second bind to a port so bound SUCCEEDS, from another account too (C-M2 §4). Stop setting it where `os.name == "nt"`, in ONE place,
   with the reason; POSIX keeps it. This is INTENT, not behaviour: nothing here runs Windows — say UNVERIFIED and give the two-minute
   check for the operator's test build (start LODESTAR twice: the second window must print another port).

## Red first — tests BY NAME (`tests/lodestar/test_lodestar_server.py`)
- `test_a_schedule_actions_form_route_redirects_to_its_card[timeline-mapping|prior-mapping|current-mapping|target|slack]` — 303, the
  `Location` with its fragment, `no-store`, the action done, ONE log step. RED today: 404.
- `test_a_form_and_its_api_twin_make_the_same_session_for_a_schedule` — two servers, the same steps (fields on both slots — EVERY field
  in each mapping body —, a target, each switch on and off, the target cleared with `target=` AND `action=clear`, three undos, a redo),
  one through the form routes, one through `/api/*`: every attribute of the session the undo log owns is equal. RED today (no form
  route). Written so that it is right before AND after C2b changes how a mapping keeps and how a clear is said (C-COMMON rule 10).
- `test_a_landing_is_one_of_the_fixed_anchors_whatever_the_form_says` — a `slot` of `prior#x`, of `current\r\nX: y`, of 300 characters:
  the action refuses the slot by name and the redirect carries no fragment.
- `test_a_get_from_another_origin_neither_reads_nor_takes_the_one_shot_sentence[cross-site-image|same-site-image|cross-site-fetch|
  same-site-iframe]` — a form post leaves the sentence; the foreign GET is refused; the analyst's next page still shows it. RED today
  (the sentence is gone). And `test_a_link_from_another_page_still_opens_lodestar[cross-site|same-site]` — navigate + document: 200.
- `test_a_get_with_no_fetch_metadata_is_answered_as_before` — the header-less client: 200, and it DOES take the sentence (pinned as the
  named limit, so nobody later believes it closed).
- `test_a_studio_call_that_names_a_field_twice_is_refused[title|show|target]` — 400 by name, nothing changed, nothing logged. RED today.
- `test_lodestar_does_not_share_its_port_where_a_second_bind_would_succeed` — the choice is a function of the platform's name: `nt` →
  not set, `posix` → set; and, executed here, a second bind to a served port is refused.

## Pins
MOVE: none expected — the cross-site matrix (`_CSRF_CASES`) is of POSTs; a GET case you find pinned to 200 under `cross-site` moves by
name: report it. MUST HOLD, unchanged: all of `test_lodestar_server.py` (`_CSRF_CASES` and its two tests, the hardening matrix,
`test_quit_answers_then_stops_serve_forever`, `test_a_result_whose_slot_changed_meanwhile_is_refused_never_committed[…]`,
`test_every_export_a_loaded_page_offers_is_served`); `tests/lodestar/test_lodestar_studio_api.py`
(`test_the_form_routes_and_the_api_make_the_same_session`, `test_the_form_routes_undo_and_redo_too`,
`test_with_scripting_off_the_pages_own_forms_do_the_whole_job`); (browser) `tests/lodestar/test_lodestar_studio_browser.py` and
`tests/lodestar/test_lodestar_frame_browser.py` — the page's OWN requests are same-origin and must all still be answered.

## Mutants (yours, at most 3)
`/onepager-compare/mapping` routed to the Timeline page; the landing's fragment taken from the form's `slot`; the GET rule refusing on
`cross-site` alone (the same-site image must then be named).

## Gate
The common gate; `tests/lodestar/test_lodestar_server.py`; then `tests/lodestar/test_lodestar_studio_api.py`; then (browser)
`tests/lodestar/test_lodestar_studio_browser.py`; then (browser) `tests/lodestar/test_lodestar_frame_browser.py`; a Python 3.10 probe
that starts the server and posts one form to each new route. REBUILD NEEDED (`server.py` is an archive member).

## Rendered
Nothing new stands on the page: say so. (The anchors `#lsFields…` and `#lsSlack` point nowhere until C5a and C6 land — harmless.)

## Return
C-COMMON's shape, plus: the landing table as built; the GET rule in one sentence and what the header-less client can still do; the
Windows check for the test build. UNVERIFIED to carry: a page from the INTERNET (the browser's own local-network rules); Windows.
