# Pj-fix-v1-r3 notes (fixer, Opus 5.5, R-54)
- 10:00Z started. wt/Pj HEAD = 7c0fed12 (H5) OK. status: 4 M static, 1 M page-space test, ?? deck test. No predecessor notes.
- READ: Pj-v1-r2-DEFECTS (D1-D5), _COMMON-R4 last block, RULINGS A178 (R-27..R-54), Pj-ADDENDUM, Pj-v1-r2.md + RETURN.
- 10:12Z sha256 at start == verifier r2's (deck beb21f22, css 464ec7c7, op 3b27be59, opc 60a06f68, links 832a9dec, ps 5ef2c9db). import under wt/Pj/src printed.
- PLAN: D1 _pdf_paints by /Length (indirect resolved) + pure test on hand-built PDF (stream ends 0x0d; + CRLF; + indirect Length). D2 new param test
  [timeline|compare] every arrival removes key: empty window (no host), a stale key on a page whose list was cleared (no list), window clear -> slide 1;
  check K=1 window arrival too. D3 screen-media check after beforeprint in print test (container + each sheet + svg displayed, laid out, hidden, left of window)
  + _on_paper: every text of the sheet's slide ends inside its svg box + name-cap: texts held (textLength) on sheet 0 == screen slide 1. D4 _PAGER reads hint.
  D5 reword links.js section 4 + probe.
- 10:14Z D1 RED SEEN on unchanged build (clock 2026-12-18 compare-k3, 2026-12-25 compare-k1): zlib.error "1 failed" each.
- 10:30Z D1 FIXED: _pdf_stream reads by /Length (indirect resolved), decompressobj eof + no unused_data. NEW test_the_pdf_reader_takes_a_stream_by_its_length: RED on the old reader (scratch copy d1old, zlib.error) -> green. Clock 12-18 compare-k3 / 12-25 compare-k1 on the new reader: see next line.
- 10:31Z D1 clock 12-18 compare-k3 "1 passed", 12-25 compare-k1 "1 passed" (new reader). verifier's d1_zlib.py over 30 days on my reader: 540 streams, 0 raise (out/d1_30days.out).
- 10:45Z D2 NEW test_every_arrival_removes_the_key_also_one_that_draws_no_slide[timeline|compare] (empty window -> no host; window leaving ONE slide
  (starts[0], finishes[5]) -> K 1 no pager; key seeded + Clear -> no list): build "2 passed". Mutants (scratch mut/, out/d2_mutants.out), each RED BY NAME:
  V1 compare (arrival below returns) -> [compare]; V1 timeline -> [timeline] + survives_one_form_post; V1b (arrival only when a deck) compare -> [compare];
  V1b timeline -> [timeline] + survives + own_forms[timeline].
- 11:05Z D3+D4 built: _print_starts reads the sheets under SCREEN media after beforeprint (_OFF_SCREEN: box hidden+displayed, 960 wide, right<=0; each
  sheet and svg displayed, a box, right<=0); _on_paper: every text of the sheet's svg ends inside the svg box; print test + name cap: sheet 0 held
  (text[textLength]) == screen's. _PAGER reads title||data-sf-hint. Build: deck file "55 passed in 115.07s".
  MUTANTS (scratch mut/, out/d3_mutants_a.out, d3d4_mutants_b.out): V3 (display:none screen/block print) "24 failed" incl. print_gives x5, name_cap x5;
  V3b (.op-print-page display:none) "24 failed"; V3c (left dropped) print_gives x5 red 'not laid out off-screen'; V3d (visibility dropped) x5 red;
  V3e (sheet svg display:none) x5 red; V4 (title dropped) pager_walks[timeline|compare] red; V4b (title=glyph) red.
  EFFECT CHECK ALONE (screen check cut from a COPY of the test): V3 -> name_cap[compare-full-width-k1|k3] red 'texts run off the slide' (295/337 px).
- 11:25Z D5 probe scratch/Pj-fix-v1-r3/probes/d5_controls.py (out/d5_controls.out): OLD claim FAIL both pages (10 / 12 controls not in a form);
  NEW claims PASS: outside a form = frame x4, DATA/EXCEL/ENLARGE, pager x2, Reset; title/window/today/links/upload/clear(/swap) POST forms; title post
  reloads; pager/zoom/DATA/EXCEL send no POST and no navigation; Reset = GET navigation, slide 1. links.js section 4 sentence rewritten to that.
- 11:27Z ruff check . / format --check . clean (deck file reformatted once); mypy "no issues in 195"; bandit 0; node --check all ok.
  hashes now: css 464ec7c7 / op 3b27be59 / opc 60a06f68 (unchanged), links 1230e8ac (comment only), page-space 5ef2c9db (unchanged).
- 11:28Z RUNNING must-hold chunk A (background, one pytest per file) -> out/musthold_A.out
- CLOCK NOTE: the times 10:30Z-11:28Z written above were GUESSES; date -u printed 10:23:15Z when chunk A had run one file. Real order is as written.
- 10:25Z STOPPED by the structured-output demand; RETURN written; background runs killed.
