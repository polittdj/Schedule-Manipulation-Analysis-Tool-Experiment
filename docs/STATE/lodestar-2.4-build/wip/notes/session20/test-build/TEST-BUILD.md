# LODESTAR 2.5.0 — the hand-over for the operator's test (lead A186, 2026-12-18)
The zip is the whole hand-over: `LODESTAR.pyz` (the FROZEN archive of commit 419c1e0, byte for byte the committed
lodestar/LODESTAR.pyz; it answers "LODESTAR 2.5.0") and `mpxj/` (the 28 tracked files of tools/mpxj). sha256 in SHA256.txt.
KEEP THE mpxj FOLDER BESIDE LODESTAR.pyz. Java 17+ is needed for a .mpp.
Handed over at the operator's word ("Yes, hand me the zip and PowerShell steps now", ~16:25Z) WHILE CI on 419c1e0 was still
running (7 of 11 jobs green then, print marking among them; test 3.11 / 3.13, browser and floor running). Local gate on the
frozen head: statics clean, 3,958 passed, 2 skipped.
KNOWN ISSUES told to the operator (DELIVERY-PROBE; (1) is also in the released 2.4.0, measured; for (2) one spelling
was measured on 2.4.0 and two were not — corrected 2026-12-18 17:30Z): (1) a data date TYPED digit by digit
commits a wrong date (use the calendar button or the slider); (2) a list cell whose year is typed 0026 is drawn as year 26
with labels that read like 2026. NOT probed on the operator's own file: no tracked Large Test File carries Text4 / Flag13.
