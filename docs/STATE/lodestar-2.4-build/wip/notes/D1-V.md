# D1-V — the attack on the date-run layout (stage V of unit D1)

Notes file of stage V. Scratch: build/D1-V/. I edit NO file of wt-dates.

## Status log (newest last)
- 02:25Z agent started (label "V attack on the layout", wf_9594fc3f-d61). NO predecessor: `agent_tail.py --list`
  shows only this agent under that label (the other "V attack", wf_55eff3b1-445, is unit A's attack, notes
  build/V.md, still running at 02:26Z - not mine). build/D1-V.md and build/D1-V/ did not exist. Stage done from
  the beginning.
- container uptime at 02:26Z: 1h01 (booted ~01:25Z).

## Next step
- read contract D1 + the diff of the two layout modules, then write build/D1-V/gen.py (my own list generator).
- 02:31Z read: STAGE-RULES, CONTRACT D1 + G1/G2/G3/G9, the full diff of onepager.py and onepager_compare.py
  (wt-dates vs HEAD). `diff -rq wt-dates/src wt-pristine/src` names ONLY those two modules (run by me).
  tests/reports/page_space_population.py is byte-identical in both trees (run by me: diff -q).
  wt-dates working tree: M the two src modules + 10 test files (R's pins) + ?? test_onepager_date_runs.py (L)
  + ?? test_onepager_date_run_rules.py (O). Nothing staged.

## Plan (each step writes its result here before the next starts)
- V1 switch: build/D1-V/dump.py dumps layout JSON per case under either tree (population 648 + my 200 lists);
  build/D1-V/cmp_off.py compares pristine vs wt-dates(DATE_RUNS=False) key by key.
- V2 rule: build/D1-V/rule.py - my own geometry over the ON JSON.
- V3 oracle teeth: mutants of place_runs in a scratch copy of src, O's oracle run on them.
- V4 capacity; V5 links + data-date line; V6 Compare statuses; V7 py3.10 parity; V8 R's pins.

## Next step
- read Placed / PlacedCompare / Layout fields + session actions for window; write build/D1-V/gen.py + dump.py.
