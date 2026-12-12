# OPFILE2 — probe: does the TEST archive (64c53c6b) shade 6997/5541/5540/5543 on the operator's run2 file.mpp? (lead A182)
Started 2026-12-11T14:50:36Z. Read-only on operator files (python -I); outputs only under scratch/opfile2/. No tracked file edited.
- HASHES (sha256sum, run): run2/file.mpp = c30e1e44…; run2/list.xlsx = 9de3e59b… (the brief's "file.mpp 9de3e59b" is the XLSX's hash);
  run2/deck.pptx = 630df915…; mpp/Large_Test_File.mpp = e3a4845b…; testbuild/LODESTAR.pyz = 64c53c6b….
- file.mpp vs Large_Test_File.mpp: same size (10,608,640), cmp -l: 10 bytes differ (offset 1913, and 9068745..9068776) — OLE container bytes.
- Operator deck customXml/item1.xml: format 4, source "Large Test File.mpp", today 2026-11-30, done parts 6997 0.736842, 5541 0.767857,
  5540 0.767857, 5543 0.892857 (== C-OPFILE's BASE/pre-C' values), 6530 1.0, 6531 0.446809, 5542 0.892857, 6998 0.771429.
- Driver: scratch/opfile2/scripts/{srv2.py (srv.py + extra env), drive2.py}; MPXJ via LODESTAR_MPXJ=/home/user/wt/b738/tools/mpxj
  (testbuild/ carries no mpxj folder beside the archive -> likely why the lead's quick driver got "No list loaded").

## Runs (2026-12-11T14:53:38Z), all Python 3.10 -I, --no-browser --no-shortcut, HOME/TMPDIR under scratch/opfile2
1. TEST archive (64c53c6b) on run2/file.mpp (c30e1e44), drive.py's sequence (upload, mapping lane ext:188743740 / include
   ext:188743974), no data date: upload 200, mapping 200, page says "LODESTAR 2.5.0 TEST 2026-12-11 22614e1".
   done_part 6997 None, 5541 None, 5540 None, 5543 None, 6530 1.0, 6531 0.446809, 5542 0.892857, 6998 0.771429;
   notice "Bars drawn without shading" items 6997, 5541, 5540, 5543.  => (A): the TEST archive draws the four UNSHADED on file.mpp.
2. Same + data date 2026-11-30 (the operator deck's) + upload name "Large Test File.mpp": identical done parts + notice.
   Its PPTX vs the operator's deck.pptx (scripts/deckresidual.py): remove from the operator's slide the 8 shapes Done part/Done mark
   of 6997/5541/5540/5543 -> slide XML EQUAL (shape ids renumbered); customXml equal except the 12th value cell of those four
   (operator 0.736842 / 0.767857 / 0.767857 / 0.892857; TEST none). Its XLSX vs list.xlsx: only sheet6 L2/L12/L13/L14 (the same four).
   Prepared line, format 4, 11/12 cell rows, shape set otherwise: identical -> NOTHING ELSE in the deck tells the builds apart.
3. RESTORE the operator's deck.pptx into a fresh TEST server: done parts 6997 0.736842, 5541 0.767857, 5540 0.767857, 5543 0.892857
   (SHADED), no notice, data date 2026-11-30 chosen. Re-export pptx 14,415 B / xlsx 8,275 B: every member and zip entry equal to
   the operator's deck.pptx / list.xlsx; the only differing bytes are the central directory's create_system (0 = Windows in the
   operator's, 3 = Unix here). So a TEST build that RESTORES a carrier holding those done parts makes this exact deck.
4. Built ab48e3ec (memory: the operator's installed dev build, prints 2.4.0) in scratch/opfile2/ab48: 1,725,242 B sha 22e13190….
5. ab48e3ec archive on file.mpp, same inputs: page "LODESTAR 2.4.0"; done_part None on ALL EIGHT (no Done part / Done mark shapes,
   Legend 5 shapes not 7, every value row 11 cells, 133 shapes). => the operator's installed ab48e3e build CANNOT have made run2/deck.pptx.
6. Pre-C' BASE archive (scratch/C-OPFILE/base, sha da5aeb8b…, prints "LODESTAR 2.4.0") on file.mpp, same inputs: done parts 6997 0.736842,
   5541 0.767857, 5540 0.767857, 5543 0.892857 + the kept four; no notice; pptx sha bb7a0db9… / xlsx 38924650… == the TEST-restore
   re-export byte for byte, and == the operator's deck.pptx / list.xlsx in every member and zip header except create_system.
7. XML (MPXJ of b738, timephased ON): run2.xml vs e3a4.xml differ ONLY in <CurrentDate> (conversion clock) -> the 10 .mpp bytes do
   not reach LODESTAR. Reader (TEST's schedule_read) on run2.xml: 6997 2 segments, 5541 3, 5540 3, 5543 2 (== C-OPFILE's), withheld ''.
8. Converter WITHOUT timephased data (b738's MpxjToMspdi.java with setWriteTimephasedData(false) — the pre-ADR-0491 / pre-v1.0.259
   behaviour; same jars; compiled in scratch/opfile2/oldmpxj): XML has 0 <TimephasedData> (run2.xml 5,158); reader: no segments on all
   eight, withheld ''. TEST archive + that converter on file.mpp, same inputs: done parts = the operator's (four SHADED), NO notice of
   any kind (page has no "drawn without shading", nothing about time-phased data); pptx sha bb7a0db9… / xlsx 38924650… == base == the
   operator's deck/list except create_system.
## Verdict: (A) on this machine's converter. The deck cannot tell the builds apart: three routes make it byte-exact — pre-C' build;
   TEST + a converter writing no TimephasedData; TEST restoring a carrier holding those done parts. ab48e3e is excluded.
LAW 1: operator files read only; 0 of 18 task names in 6 server logs; HOME/TMPDIR empty; b738 status clean. NOTE: JVM /tmp/hsperfdata_root.
UNVERIFIED: which converter the operator's TEST used (their mpxj folder: b738 classes/MpxjToMspdi.class sha256 db634566…); old jars not rebuilt.
Finished 2026-12-11T14:56:15Z.
