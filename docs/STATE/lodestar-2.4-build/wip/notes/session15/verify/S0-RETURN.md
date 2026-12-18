# S0-RETURN (oracles) — RED AS DESIGNED: 29 tests (all `AttributeError: 'SchedTask' object has no attribute 'segments'`)
BUILT (new, T=build/wt/SPL): tests/reports/GapSplits.java (MPXJ 16.2.0 getWorkSplits on the .mpp, gaps merged where MPXJ's own
calendar finds no working day; R-a withhold list from MPXJ's raw blocks; java source launcher, nothing written in the tree);
tests/reports/splits_oracle.py (MPXJ_W: 12 split-bearing .mpp under intake/mpp, 295 tasks; NO_SPLIT: the other 13; TWIN;
SCREEN = MS Project's 10 drawn segments, hand-typed, my own pixel re-read agrees to the day; provenance header);
tests/reports/test_schedule_splits.py (56 tests).
HEAD: `29 failed, 27 passed in 49.14s` — reds: twin XML, 12 bridge files, four bars, 14 hand-written cases, done point. Greens by
nature: 25 sha, screen-vs-table, regeneration (6.8 s; Java present).
PROTOTYPE of §3 in a copy: 56 passed. MUTANTS red by name: every-hole-splits (151 split on the twin, 25 red), per-booking (1),
project-calendar (2), no-withhold (3 + 24Hour bridge), four table/generator/screen mutants (each red by name).
QC-3 FELL: withheld set also holds Hard_File_updated2 UID 210 (MPXJ); the suite has no slow marker (needs_java skip used).
Operator file and twin: MPXJ_W equal on all 27 (scratch).
GATE: ruff check . clean; ruff format --check . clean; mypy src/ Success; src untouched; no REBUILD.
CI Java: yes (check job JDKs + parity no-skip gate); jdk.compiler on it UNVERIFIED (test skips by name without it).
LEAD RULING: how S1 exposes WITHHELD (R-a/R-c) apart from "no split" — L3/C' need it, §4 S1 names only `segments`; my tests pin
withheld -> `()`. Also: SCREEN's 10 date pairs come from the operator's screenshot (brief orders them in; common brief says
nothing of the operator's file enters T).
