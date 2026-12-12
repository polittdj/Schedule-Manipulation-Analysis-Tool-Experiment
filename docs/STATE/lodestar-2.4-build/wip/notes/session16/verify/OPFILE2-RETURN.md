# OPFILE2 RETURN — (A), with a caveat the deck cannot settle (lead A182)
Python 3.10 -I; TEST archive 64c53c6b; drive.py's sequence; MPXJ pinned to b738's tools/mpxj (testbuild/ has no mpxj folder:
likely why your quick driver got "No list loaded").
- HASH: run2/file.mpp is c30e1e44…; 9de3e59b… is run2/list.xlsx.
- (A): TEST on file.mpp draws 6997/5541/5540/5543 UNSHADED (done_part None) + notice naming those four; the same with data date
  2026-11-30 and upload name "Large Test File.mpp".
- file.mpp vs e3a4845b: 10 OLE bytes differ; converted XML differs ONLY in <CurrentDate>.
- Deck comparison: the operator's deck == TEST's own export except the 8 Done part/Done mark shapes of the four and their 12th value
  cell (list.xlsx likewise: sheet6 L2/L12-L14). Prepared line, format 4, shape set otherwise identical: NOTHING else tells builds apart.
- Exactly reproduced (every member and zip header; only create_system 0=Windows vs 3): (1) pre-C' base archive on file.mpp;
  (2) TEST + a converter writing NO TimephasedData (setWriteTimephasedData off = before ADR-0491/v1.0.259) — silent, no notice;
  (3) TEST restoring the operator's deck. The operator's installed ab48e3e is EXCLUDED: it draws no done part at all.
- For the lead: route (2) means TEST shades a split silently when the converter omits time-phased data.
UNVERIFIED: which converter/build the operator used (ask for their mpxj/classes/MpxjToMspdi.class sha256; b738's is db634566…);
the real pre-v1.0.259 jars were not rebuilt (shallow clone).
Notes: notes/OPFILE2.md. No tracked file edited.
