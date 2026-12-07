# Pq-v1 RETURN (verifier, 15:02Z) — FIX-NEEDED (tests only; the product held every check)
Tree wt/Pq @ d20f393d (5 M + 1 new test, all owned; links_form words per R-31). Every changed line read. Imports printed under each tree.

**Lens A (my own code, all 648 population cases through the routes, `probes/census.py`)** — build: faults {}; K {1:531, 2:97, 3:20}. Checked: blob == page 1, `#opPages` only at K>=2, union of pages == RAW rows each once, no left-off, DeckNote/read-me K, subtitles "slide n of K", headline L/M/A + "on K slides" from raw rows, export words, "N of M" by my both-ends-on-one-page rule (== blob's drawn set: links_form words true), aria, notes once. Same census on H: union 37, left-off 37, headline 18 (teeth). K=1 page bytes (`dump.py`, links_form sentence cut) equal H on 526; the 5 that differ = AT_THE_FLOOR exactly. LAW 1 (`law1.py`, marks in a page-3 row + lane, sentinel col G, cross-slide link): both programs — tag counts == benign twin, sentinel nowhere, names whole.

**Lens B.** deck_page H "10 failed, 2 passed"; surface_uid H 3 failed, change_log H 2 failed, dense browser H 2 failed (4.2/4.09 pt) — all by name. My mutants: V4 (drop doc.notes) killed; V1, V2, V3 SURVIVE.

**Re-runs:** twelve POLARIS² 313 passed; tripwire 22; links_resume 29; schedule_words 111; monolith 88; page_space_browser 42; browser 4/9/45; pyz 2 failed = REBUILD NEEDED. ruff/format/mypy(195)/bandit 0 clean.

DEFECTS:
1. Compare's link listing over the deck has no test | V1 (compare `lay.links, lay.link_notes`) and V2 (no `k`): deck_page 12 passed, links_page 41, compare_page 18, change_log 12, surface_uid 29; census on V1 -> compare-053-capacity+links+renames "Logic links not drawn — 4 of 5" (deck: 2), marked 4 vs 2 | add a compare K>=2 case (compare-053) asserting N of M with N computed from `#opcPages`, marks == N, each note once, aria "these slides"; red under V1 and V2.
2. LAW 1 test covers `#opPages` only | V3 (compare blob unescaped) passes all; law1.py -> compare 'b' 48->59, raw `</script><b>` True, JSONDecodeError | parametrize `test_law_1_the_pages_blob_is_text` over compare (`#opcPages`); red under V3.

Recorded: ink twin now `-var(--ink)-4` (amber/panel G19 check returns with Pj); left_off_block dead (R-30).
