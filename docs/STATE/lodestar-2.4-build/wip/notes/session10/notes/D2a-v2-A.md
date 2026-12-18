# D2a-v2-A running notes (lens A: the rule and the numbers)
- Scratch: tree copy $A/tree (tar of wt/D2a src+tests, diff -rq vs wt showed only the 12 changed + 2 new files), base $A/base (git archive cc165f5).
- Oracle: $A/probes/oracle.py (stdlib ET + Fraction, no product import). Compare: probes/compare_all.py over all 11 golden mspdi files -> TOTAL MISMATCHES 0.
  24h: tasks 142, with done part 73; LTF2: 2125 / 725; LTF: 2126 / 716; LTF_Leveled: 2126 / 716. items (doc via _ssi mapping) mismatches 0.
- Mutants (in-memory, probes/mutants.py): no_L15_raw_fraction 618 mismatches; summary_shaded_at_100 666; trunc_not_halfup 10; float_round 0; days_from_instants 0
  -> the real files cannot tell float round / days-from-instants apart: only hand cases can.
- Instants: 0 fractions, 0 offsets in all golden files; nonzero seconds exist (e.g. LTF2 238).
- Complete summaries LTF: 117, 12 of them milestones.
- Edge cases (probes/edges.py, tree): all hand cases OK (exact ties 0.5->k1 0.25, 2.5->k3 0.75, 1.5->k2 0.5; same-day 12:00 None, 12:30 1.0, 12:29:59 None; k0 None; k=days 1.0; 9/10 0.9; Stop<Start None; Stop==Start None; Stop>Finish 1.0; den 172801 share 1.49999 -> 0.5; summary 100/40 None; milestone None; percent None/0/absent None; 100 no Stop 1.0; 150 clamped 1.0; 99 no Stop None; DST wall clock 0.5; offsets dropped 0.5; 128-day k=1 0.007812).
  MISMATCH 1: fractional seconds .9 past a non-integer tie -> product 0.5 (int() truncation), exact 1.0. Literal ruling; real files carry 0 fractions. finding.
  DEFECT A: Start 23:59:59.7 Finish next day 00:00:00.2 Stop 05:00 at 50 % -> ZeroDivisionError (den = int(0.5 s) = 0, days = 1). probes/zerodiv.py: tree "document RAISED ZeroDivisionError integer division or modulo by zero"; base "document OK items 2".
  DEFECT B: 7000-year bar k=1 -> done_part 0.0. probes/zero_part.py tree: "Build percent 50.0 done_part 0.0"; layout progress_x 112.0 == x0, legend progress True; record row ends '0.0'; restore at json/pptx/pdf/xlsx refused "... carry a done part that is not a number between 0 and 1"; base: restored at every door.
- Layout Timeline (probes/layout_tl.py), every item alone + 3 left-cut windows per in-progress item: 24h ok 172; LTF2 ok 3720; LTF ok 3711; LEV ok 3711; 0 BAD. Mutants: no_whole_branch BAD 47 (LTF2); complete_summary_whole BAD 19/104; show_by_points BAD 112.
- Layout Compare (probes/layout_cmp.py) SSI pair in chunks of 4 (one REMOVED, one ADDED, two MATCHED) + windows: hidden ok 4277, no-current ok 1359, shown ok 1774, legend mismatches 0, matched rows whose PRIOR part differs 290. LTF vs LTF2: 0 BAD, 394 differing. SWAP (expect PRIOR's part): shown BAD 217, hidden BAD 73, legend mismatches 2. mutants red.
- Shapes: Excel items shape {''} percent {None}; SSI items empty shape 0 percent None 0; mixed pairs current_derived == bool(shape) True; restored pair True. Base producers: same four constructors.
- 2.4.0 writer (base) records: 31 files restored by tree, 0 refused, 0 done parts, 0 spans (incl. percents 150, -5, 1e3, NaN, Inf, 4.9e-324, 1e-320, 050, 5E1). Red twin: tree-written records under same probe: BAD 31.
- 12-cell round trip (tree) 24h and LTF2 at json/pptx/pdf/xlsx: parts equal, doc equal, layout equal. Refusals all fire by name; 13 cells refused. Forged: 1.0 on a complete summary row RESTORED (record cannot tell a summary); 0.123457 on 6997 RESTORED (no date check, by design).
- New tests: 130 passed (scratch copy). float_round mutant: 1 failed [exact-half-five-days]; days_from_instants: 2 failed.
