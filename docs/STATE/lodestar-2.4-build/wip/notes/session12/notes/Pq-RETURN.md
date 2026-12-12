# Pq RETURN (14:26Z): BUILT. wt/Pq @ d20f393d, nothing committed.

**What was built.** Both POLARIS² bodies lay out the deck. `#opData`/`#opcData` hold page 1. `#opPages`/`#opcPages` hold the whole `deck_json`/`compare_deck_json`, at K>=2 only (R-28). Left-off block gone; read-me "one slide of the K:" at K>=2. The headline uses `slides=K, lanes=deck_lanes` (R-27). `links_list` counts LINKS not drawn and takes `slides=` for its label (R-29/31). K>=2 notice `DECK_PAGE_NOTE` (`opDeckNote`/`opcDeckNote`, R-33). `links_form` words reworded, true at every K. `left_off_block` is kept but dead (R-30).

**QC-3.** A1–A6, A9 held (`q1_census`, `q2_a1_a5`); at K=1 only the five AT_THE_FLOOR lists (and compare-030's notes) differ, as R-25 said. Fell: my first `links_form` words said "not drawn" (a `links_resume` guard went red); reworded.

**Red / green.**
- New `tests/web/test_onepager_deck_page.py`: H copy "10 failed, 2 passed" (the 2 = the K=1 control, green on H by design); build "12 passed".
- `surface_uid`: H "3 failed, 26 passed"; build 29 passed.
- `change_log_complete`: H "2 failed, 10 passed"; build 12 passed.
- `page_space_browser` dense: H "2 failed, 6 passed" (4.2 / 4.09 pt); build file 42 passed.

**Pins moved.** Three `surface_uid` tests renamed (old names no longer held); their mutation re-aimed to `onepager_deck`. In `change_log_complete`, `over_capacity` now reads boxes per part (R-35 comment) and the mutation was re-aimed to `build_compare_deck`. The browser dense branch gains a 5.0-pt floor. Ink case `-var(--panel)-5` → `-var(--ink)-4` (hue 5 is on slide 2).

**Mutants M1–M6.** Each red by name (notes).

**Gate.** ruff/format/mypy/bandit clean. The twelve POLARIS² files: 313 passed. Tripwire "22 passed". Deck tests, painters, schedule_words 111, lodestar_server 197, guards: green. caption [3]/[40] failed here and on the H copy (environment only). REBUILD NEEDED: `test_lodestar_pyz` (2) and the installer wheel test. Python 3.10 probe OK.

**NUMBERS / LAW 1.** K, the headline's L/M/A, "N of M", `#opPages == deck_json`, the K in the notice and read-me, each split part's box counting its whole swimlane (R-35); blob escape, sentinel absent, b count 22.

**UNVERIFIED.** Notice and read-me words: the operator decides.

**Findings.** Pj: bring back the amber/panel G19 ink check on slide 2. Interim: a link listed as drawn may sit on slide 2 (ATK-Pq-09).
