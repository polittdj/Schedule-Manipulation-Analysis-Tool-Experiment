# Z-verify notes (independent verifier of Z) — started 11:26Z
- built copy: /tmp/claude-0/s/422178489013/scratchpad/build/scratch/Z-verify/built (cp of wt/Z); pristine: /tmp/claude-0/s/422178489013/scratchpad/build/scratch/Z-verify/pristine (archive 56179b23)
## Done
- GREEN built no-browser file + resolver: 2 failed, 508 passed in 32.52s
- (the 2 fails were my copy lacking .github; copied) resolver alone: see next
- resolver with .github: 5 passed; so no-browser file 505 passed + 5 = 510 GREEN
- ownership: git status of wt/Z = only the 3 new test files; src identical to pristine (diff -rq); pyz same.
- registry: all 31 states the brief names are present (read schedule_page.py STATES); fixtures hold 9 properties, Notes, inactive/undated/reversed/nameless/twice/elapsed, 10h variant, no-fields, marks.
- mutants made by scratch/Z-verify/make_mut.py (N1-N7 = brief's named, re-made; V1-V6 mine)
## In progress: browser green run (green_browser.log), then mutant runs (mutants.log)
- GREEN built browser file: 162 passed in 201.07s (green_browser.log)
## Mutants (no-browser; scratch/Z-verify/mutants.log, per-mutant logs mut/<M>.log)
- N1 15 failed (census c-sched-empty-*/c-sched-excel-* target-set/show-on/change-on) | N2 8 failed (census show-off/change-off + ways_out) | N3 20 failed (walk) | N4 1 failed (doors[compare]) | N5 11 failed (passive c-*) | N7 2 failed (census c-mixed-held-target-clear, ways_out[c-mixed-held])
- V1 (two-day refusal of change ON dropped) 1 failed census[c-two-days-change-on] | V2 (CURRENT mapping lands #lsFieldsPrior) 14 failed walk | V3 (form door keeps LAST) 1 failed field_named_twice | V5 (undrawn target's name stored) 1 failed what_a_client
- V4 first form (left_out_listed un-withholds task 0) = EQUIVALENT (studio's _left_out_block also withholds; TITLE not on page, probe p_v4.py); V4 with both guards dropped -> passive red (t-crowded, c-sched-* ...)
- N6 (brief's literal .ls-sched{visibility:visible}) 62 passed = equivalent (body.ls-app * outranks), as Z-b said | V6 (print hides only .ls-main *) 38 failed print test
- ZF reproducers re-run on built (zf_a.log): ZF-01..06 printed lines as Z-a said; ZF-09 printed; wording pair printed (p_wording.py)
- browser probes (p_nojs.py): ZF-05 data-ls-pick buttons visible no-js, click -> no file chooser, no navigation (t-empty, c-empty, c-sched-empty-prior); data-ls-pick pre-exists at 7d8b0170 (3 hits). ZF-10: #lsSlide 0 children, height 0, no noscript/line, for t-mapped AND t-excel (Excel half of Z-b's UNVERIFIED now run).
- ZF-08: q8.py prints "['lsToday', 'none', '3px', 'none']" (4th stop); zf_date_ring.py prints only first stops WITH rings (attribution note).
- ruff check / format on the 3 files: All checks passed / 3 files already formatted.
- NOT reached: 7b weight re-measure (p_weight.py), session-7 rows 26-55 individually, Windows, regression re-run, pictures.
## DONE 11:35Z — verdict PASS-WITH-ISSUES (notes only; no test that cannot fail found; no survivor that is not equivalent)
