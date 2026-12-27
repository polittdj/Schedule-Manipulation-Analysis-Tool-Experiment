# CI-v RETURN (A177 G2): status PASS (nits only; one carry-in dependency)
RAN (scripts/results under scratch/CI-v/):
- (a) HEAD e3c2e81 archive: `4 failed in 3.70s`. The four FAILED names and their E lines match CI job 145999705245/155 word for word: `(332, 334)`, `At index 0 diff: ('reports/session_payload.py', 'round(part, 6)', 1)`, `STALE vs source`. G2ci: `4 passed in 4.22s`.
- (b) My own AST walk (probes/census.py). Parent cc165f5: 332 sites outside metrics, in 46 files. HEAD and G2ci: 334 outside, 48 files, 42 inside, 376 total. G2ci matches HEAD file by file and segment by segment, so G2 adds no round(). G1 added exactly the two sites. FAMILIES has 13 entries. probes/tie.py checked every pair with days up to 100000 (4,999,950,000 pairs). It found 49,984 ties and the family's predicate missed 0 of them. For days up to 3000 there are 1472 ties, the report's figure. Every tie is half-even and recovers k. A separate Decimal oracle over days up to 1200 found 0 mismatches. 2M random pairs all recovered k. Two predicate mutants went red (1280 and 630 mismatches). The reader check accepts all 4,498,500 writer texts and refuses every 7-place text.
- (c) All nine installers embed the same wheel (08d8cad7853a). Its 287 packaged files are byte-identical to G2ci/src, none is missing, and RECORD is consistent. Outside the payload, all nine are identical to HEAD (MPXJ_REF 163d194). Pyz `--check` is current. tests/installer and the pyz tests in G2ci: `108 passed, 3 skipped` (pin not reachable in the shallow clone).
- (d) Mutants, each red by name. Ledger row dropped: `unclassified [('web/lodestar_schedule.py','round(k / days, 6)',1)]` plus wp8 `(376, 375)`. Site put in the wrong family: wp8 `value_dp (117, 118), done_part (2, 1)`. Census set to 332: `(332, 334)`. One src byte changed: `lodestar_schedule.py (content drifted)`.
- (e) I re-ran each of the 9 failures alone. In G2ci all 9 are red. On the HEAD copy the 4 schedule_words tests pass and the other 5 fail the same way. Triage confirmed.

DEFECTS / NITS:
1. Testimony is wrong: "r10 jarvis green on CI". CI log: `SKIPPED ... test_r10_performance_contract.py:322: playwright not installed`. The caption_browser and pdfdetach tests are skipped on CI too.
2. Testimony is wrong: "19 files drifted". The old wheel differs from G2ci/src in 21 files.
3. Wording nit: "the export reader's check that a stored part is exactly that 6-place figure". The reader only checks that the text equals `repr(round(part, 6))`. It never checks the part against k/days.
4. Carry-in dependency: G2ci still has the 4 schedule_words reds (JOIN's R-12 lines). Without them CI stays red.

UNVERIFIED: why 131 more tests are collected here than on CI.
