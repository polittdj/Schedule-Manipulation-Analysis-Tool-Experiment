# CONV-D RETURN (designer, lane CONV; Opus 5.5; 2026-12-11 ~16:11Z) — status DONE (design only; nothing built)
Design: notes/CONV-DESIGN.md. Detail: notes/CONV-D.md.

MEASURED
- RED on #738's head (archive built from T = tracked pyz 31b29c4d…, 3.10 -I and 3.13): the July converter in a POLARIS install
  root -> twin's 6997/5541/5540/5543 SHADED (9 Done parts), no notice, no converter named; vendored -> 4 unshaded + notice (5).
- Five converters ever committed; only 163d1942 (db634566…) writes TimephasedData; lib/ identical at all five. Installers keep
  an installed converter on upgrade.
- Signal: July XML == vendored XML minus every <TimephasedData> (byte for byte). Vendored: TPD>0 on 29/29 .mpp; July: 0/29;
  committed population: 170 bar-instances shaded silently by July. Per-booking signal FELL (vendored also has work without
  blocks). 24 of 42 tracked MSPDI carry progress and no TPD (the (4) class on the .xml door).
- Restore: pre-C' (f258dcdc) and July-made decks restore shaded, no notice; records carry no provenance -> not closable by the
  bridge (separate item).
- POLARIS same class: its importer reads 0 split pieces / 0 baseline-cost series / 0 performed-work records from July XML.

RECOMMENDED: strict sha256 PIN on the 25 files the JVM loads (literals in mpp_bridge.py + lockstep test); mismatched pin
refused, mismatched unpinned candidate passed over; page file card + console name the converter (path + class sha). Prototype:
July/older/swapped/extra/.JAR all refused, vendored matches; ~20 ms.

QUESTIONS for the lead: Q1-Q9 in CONV-DESIGN §7 (pin strictness, search skip, naming surfaces, restore-route page sentence,
.xml door deferred, POLARIS item, no output-check).
UNVERIFIED: Windows; the operator's file; POLARIS's CPM/EVM figures under July; MS Project's own XML.
