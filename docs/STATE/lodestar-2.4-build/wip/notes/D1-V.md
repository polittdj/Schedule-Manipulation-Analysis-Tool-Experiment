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
- 02:33Z V1 dumps written: build/D1-V/{mine,pop}-{pristine,off,on}.jsonl (gen.py + dump.py). Next: cmp_off.py

## V1 THE SWITCH - HELD (run by me, 02:29-02:34Z)
Instrument: build/D1-V/gen.py (my 200 lists: 20 each of dense, sparse, one-lane, sixteen-lanes, edges, window,
complete, risks-links, short-bars, mixed; 100 Timeline + 100 Compare; 41 with a date window; 8,607 rows),
build/D1-V/dump.py (layout JSON per case through the product's own session actions; modes pristine/off/on/air0),
build/D1-V/cmp_off.py (key-by-key walk; allowed = one of the ten 2.4 keys on an item, absent in pristine, at
its default in the candidate).
Commands (each from its own tree, PYTHONPATH=<tree>/src):
  python -B build/D1-V/dump.py pristine pop build/D1-V/pop-pristine.jsonl wt-pristine/tests   (648 slides)
  python -B build/D1-V/dump.py off pop build/D1-V/pop-off.jsonl wt-dates/tests
  python -B build/D1-V/dump.py on  pop build/D1-V/pop-on.jsonl  wt-dates/tests
  (same three with `mine`)
  python3 build/D1-V/cmp_off.py pop-pristine.jsonl pop-off.jsonl   -> exit 0
RESULT population: 648 slides, 22,962 items; allowed keys 229,620 (= 10 x 22,962, every one at its default);
  OTHER differences 0 on 0 slides.
RESULT my lists: 200 slides, 8,191 items; allowed 81,910 (= 10 x 8,191); OTHER differences 0 on 0 slides.
RED control (the comparator can fail): pristine vs ON -> population 243,606 other differences on 613 slides;
  my lists 105,306 on 200 slides. (35 population slides are identical to 2.2 with the switch ON - to explain in V2.)
Layout time, the 648 layout calls, one run each on this box: pristine 42.11 s, OFF 43.34 s, ON 45.07 s (+7.0 %
  ON vs pristine; single run, not a benchmark). My 200: 4.25 / 4.60 / 4.83 s.
NOTE (hazard, not a fault): web/onepager_common.cached_layout keys a session's slide on list/window/title/dates/
  links - NOT on DATE_RUNS. A test that flips the switch on ONE session object after a layout was cached gets
  the stale slide. To check against R's switch-off pins in V8.

## Next step
- V2: build/D1-V/rule.py (my own geometry over pop-on.jsonl and mine-on.jsonl).
