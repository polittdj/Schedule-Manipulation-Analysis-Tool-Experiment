# Brief P6a — the studio's page MODEL: the slides in `PageModel`, `/api/state` `"slides"`, the notices, the drawn-link rail, the tour's words (PLAN 10; P6 SPLIT by [P10B-09]; no browser)

Your id: `P6a`. Group G6 with D2b' and D2c (no shared file); after G5 (P5, D2a2) is carried in. Read `$B/plan10/briefs/_COMMON-10.txt`
(part of this brief) WHOLE first. Design: `$B/plan10/PLAN-10.md` b.6, b.8. Never end your turn on a run.

## You OWN
`src/schedule_forensics/web/lodestar_studio.py`; `tests/lodestar/test_lodestar_surface_uid.py`, `tests/lodestar/test_lodestar_schedule_words.py`,
`tests/lodestar/test_lodestar_schedule_card.py`, `tests/lodestar/test_lodestar_schedule_page.py` (P5 moved their left-off pins in G5;
you own them now for the page's words); NEW `tests/lodestar/test_lodestar_slides_page.py`.

## IN (anchors by name: `PageModel`, `_left_off_notices`, `_left_off_titled`, `_layout_blob`, `_panel`, `TOUR`, `DEMOS` (its "window" demo
## reads "Two dates scope the slide; items left off are named." — REVISED [P10B-10]: that line is in DEMOS, NOT in TOUR), the `/api/state`
## builder that writes `"layout": _layout_blob(model)`, the links rail and the links API that compute `drawn = {(d.pred, d.succ, d.kind) for
## d in (model.layout.links …)}` (slide 1 only today, READ), `Notice`; P1c/P2's `onepager_slides`, `onepager_compare_slides`)
1. `PageModel` holds the slides; `/api/state` keeps `"layout"` = slide 1 and gains `"slides"` (every slide's JSON) ONLY when n > 1 —
   in the boot JSON (`<script type=application/json id=lsState>`) AND in `/api/state` (the same dict). LAW 1 / R-L1 — the lead's model
   checks this.
2. "Drawn" for a link = drawn on ANY slide (REVISED [P10B-04]: today `drawn` reads `model.layout.links` — slide 1 — so a link drawn on
   slide 2 would read "not drawn"); a cross-slide link reads "on two slides — named in the notes" (b.5 words).
3. The notices: `_left_off_notices` / `_left_off_titled` give way, when paged, to ONE notice with `slides_note`, the cross-slide link
   notes and the no-Stop sentence (S's) as the document's notes; the "Rows left off the slide — N" notice never appears for a LODESTAR
   document (dead code on the paged path: remove it there, keep it for nothing else — LODESTAR is its only user; grep first).
4. The words: DEMOS' "window" line drops "items left off are named" (a list too big for one slide continues on the next); TOUR stays
   7 steps — its `window` step says nothing of left-off today (READ); its LINKS step's promise of DRAG holds only once P6b makes every
   host draggable — leave its words, and say so in your return. Tasks for a schedule, rows for an Excel list (F's rule).

## OUT
The script and the CSS (P6b, P6c); every per-item drawing (D2p); the server and actions (P5); POLARIS²'s page (unpaged).

## Red first
- `test_lodestar_slides_page.py` (no browser): `/api/state` and the boot JSON carry `"slides"` only when n > 1 (180-row Excel list → 3;
  4-row → key set equal to today's); a link drawn on slide 2 reads drawn; the notice words; DEMOS' new line; TOUR has 7 steps. RED on
  the unchanged tree.
- The four owned files: run each FIRST on the unchanged worktree; move only what your change turns red, BY NAME, for a stated reason.
- Tripwire: `tests/reports/test_record_2_2.py`.

## Gate
Your files; `test_record_2_2.py`; `tests/lodestar/test_lodestar_studio_api.py`, `test_lodestar_page_hygiene.py`; ruff, format, mypy,
bandit. REBUILD NEEDED.
