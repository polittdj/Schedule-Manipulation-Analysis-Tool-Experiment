# Px-builder RETURN — PARTLY (worktree wt/Px @ 524351421257, uptime 03:34Z load 3.96)
CHANGED: pptx.py `_package_deck` (K slides/notes, sldIds 256.., rels appended, `<Slides>K`), painters `_timeline_slide`/`_compare_slide`
(`carrying` apart from `settings`; alt-text lane BARE via `bare_lane_names`), `cross_slide_notes`, `render_onepager[_compare]_deck_pptx`;
pdf.py `_timeline_page`/`_compare_page`, `LINKS_ANNEX_HEAD` annex (marking+source), deck renderers; onepager_actions.py six actions on
the deck, `_compare_facts(st, items)` all pages, workbook Notes = K-slides sentence, R-21 `held`. Old renderers byte-unchanged.
TESTS: NEW test_onepager_deck_exports.py 18 green; HEAD copy 11 red by name. Re-pins (HEAD red): schedule_words 4 (+2 census
floors 30→5, twin M8), schedule_page :1673, surface_uid 2, change_log 1; deck_fallback (R-21, red by M7: 7; spy re-aimed).
session_payload_uid: no move.
F3: 35 K=1 cases (incl. LTF Plng Pkg/Honeycutt) == HEAD digests (pptx d703f5a0, pdf a529da54, xlsx 95d4c459). FELL: shared
`_package_deck` hid M0 until the digests were pinned.
MUTANTS M0-M9 each red by name (notes).
RUNS: record_2_2 22 passed; reports+lodestar 10 failed/4808 passed; POLARIS² 313; guards+installer 1 failed (wheel); browsers ok.
REBUILD NEEDED (pyz ×2, wheel).
OWNS-CHANGE REQUESTED: tests/reports/test_onepager_painters_render.py because 8 red ("assert 57 == 330"; LibreOffice "2 == 1");
HEAD 46 passed.
RELEASED: 2.2.2/2.4.0 restore K=3 list/pair pptx, noxml, pdf (130 items, lane Flight); schedule refused "format 4". 3.10 OK.
NUMBERS/LAW 1 (stage E): `<Slides>K`; sldIds; /Count K+annex; K-slides sentence; F3 digests; marking+source per slide/page/annex;
record once; settings slide 1; bare lane; sentinel absent; cross-slide notes both ends; R-21 held; links concat.
UNVERIFIED: PowerPoint; dev decks pre-Px; s120 page 3 holds 1 item.
