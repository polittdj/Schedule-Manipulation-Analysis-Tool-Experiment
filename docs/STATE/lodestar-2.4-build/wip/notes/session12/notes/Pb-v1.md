# Pb-v1 notes Mon Dec  7 15:07:22 UTC 2026
- 15:10Z read: COMMON-R3, rulings A178/A177/A176(head), brief Pb, ATK-Pb/Pq/critic returns, Pb.md, Pb-RETURN.md. WT HEAD d20f393d OK; 9 M + 2 ?? files, all in Pb OWNS (page_space_browser via R-34; studio files; server.py).
- Builder status PARTLY: R-32 STOPPED (model.prov != export source).
- 15:12Z copies: scratch/Pb-v1/h (git archive d20f393d: src tests tools pyproject lodestar) and scratch/Pb-v1/b (same + Pb diff + 2 new tests; diff -r vs wt src/tests clean). Import in wt prints wt path.
- 15:20Z GATE (wt): ruff "All checks passed!"; format "1974 files already formatted"; mypy "no issues found in 195"; bandit exit 0; node --check exit 0.
- Lens A nA.py (wt): own counts from doc view items + pages JSON == shown: timeline-006 K2 lanes 38 ms29 act40 HUD 38; t3 K29 816/86/783 HUD 816; s120-3-6 K4 3/20/100; cap130 K3 1/0/130 ("1 swimlanes" plural: pre-existing, H too, Pa's sentence).
- Lens A nB.py: links own undrawn from pages JSON: timeline+compare cap130 "1 of 3" [F,T,T] rail match; every population case with "links" in ident: own == shown (no DIFF).
- 15:30Z hdig.py on H copy: H_DIGESTS 100/100 match my own H digests; NOTED 09f7d9dfdf301b49 == literal (doc note present in assumed).
- 15:45Z new tests RED on H copy by name: deck_studio '13 failed in 100.05s' (K=1: pages keys; headline 35/one slide; links [F,T,F]; KeyError pages/continued); deck_browser '11 failed in 280.55s' (K=1 census KeyError pages; rest #lsPager timeout). Build wt: '13 passed in 95.58s', '11 passed in 16.23s'.
- 15:55Z K=1 DOM census literals verified H's (H copy, pages assert removed in a scratch copy): 2 passed.
- wt: surface_uid 26 passed; schedule_card 24; schedule_words 110; schedule_page 539; studio_api 27; change_log_complete 6; record_2_2 22 (tripwire OK).
- re-pins on H copy (build test files): 12 failed by name (surface_uid x3, card, page, words: typed, names_by_uid, deck-sentence, panel-and-deck-sentence, left_off_sentences[timeline|compare], excel_session). census_sees control: H passes (it is a ⊇ loosening forced by the build: check H's test on build).
- 16:10Z H's tests on build code (b): census_sees control RED (named set), page_space_browser [compare-dense] [timeline-dense] RED (critic GAP1 confirmed); restored. R-32 STOP verified: prov 'SOURCE: long.xlsx · DATA DATE 2027-05-01' vs producer onepager_actions.py:1099 'Source: {doc.source} · {n} items · generated {made} by {generator}' (not byte-equal; compare 'PRIOR: … · CURRENT: …' too).
- 16:25Z MUTANTS (scratch b, probes/mutate.py, restored True each):
  Ma (view.at never reset: apply page change, loadPage, act example/clear/swap, upload) -> deck_browser "11 passed" SURVIVES; my probe test_v1_a_program_page_change_shows_slide_1 (b/tests/lodestar/test_v1_probe.py): build "Slide 1 of 3", Ma "'Slide 3 of 3' == 'Slide 1 of 3'" RED => visible.
  Mb (preview paints shown()) -> deck_browser 11 passed + studio scrub test 1 passed SURVIVES. Mb2 (only at K>=2: pages()? shown(): pageOf(res.data)) -> deck_browser + scrub "12 passed" SURVIVES; probe test_v1_preview_paints_the_previews_page: build DD x1 805.333 == preview p2 today_x 805.333 (state p2 773.192); Mb2 "('773.1920529801324', 805.3333333333334)" RED => visible.
- 16:35Z Mc (keys during tour/demo) and Md (keys with Ctrl/Meta) SURVIVE deck_browser '11 passed'; probes: build 'Slide 1 of 3' after Ctrl+/Meta+ArrowRight and ArrowRight in tour; Md RED 'Slide 3 of 3', Mc RED 'Slide 2 of 3' => visible. LAW1: sentinel not in session docs (importer drops it), 0 in state; marks 4 in pages JSON.
- 16:55Z wt must-hold (mh.out): all green (26 files listed there); studio_browser 80 (K=1 print pins unmoved); pyz 2 failed (lockstep, REBUILD NEEDED); web/audit/guards censuses green.
- 17:15Z more wt runs: installer lockstep 1 failed (expected, REBUILD NEEDED); server 197 passed; schedule_page_browser 162 passed; py310 11 passed; 3.10 probe (scratch pyz from b): keys tail [pages,continued,more,regions] K3 "on 3 slides", lsState has no pages.
- WEIGHT record (weight.py, untraced, load ~2): page 1,067,777 B; /api/state 2,291,470 B (K 15, pages 1,230,733 B) — builder printed 1,998,050; form swap 0.065 s.
- R-28 record "print from the browser's own menu in the first instant of the boot UNVERIFIED" absent from Pb notes/RETURN (grep: none).
- VERDICT: FIX-NEEDED (4 surviving visible mutants + 1 missing record); R-32 STOP verified legit -> lead rules.
- (clock correction: my stamps above were estimates; real date -u at verdict = 15:46Z)
