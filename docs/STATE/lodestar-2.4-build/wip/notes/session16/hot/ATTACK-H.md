# ATTACK-H — H-A1 (plan attacker on DESIGN-H). INTERIM: returned on the harness's demand at 01:43Z with the batteries still running.
Probes: hot/probes/H-A1/ (OWN driver drvA.py + xt.py, OWN reader rdA.py, OWN server srvA.py). Notes: notes/H-A1.md.
STILL RUNNING in the background (results land on disk; NOT read, NOT claimed): chain.sh (census 44 runs at None on proto,
mx 48 runs = papers incl. Legal x 4 margins, scales, landscape, bg, themes, hf on at Minimum/Custom18, guard noUAD + nojs,
main2 21 runs = main vs proto content compare at Default), chain2.sh (own witness wit.py on main/proto/6 mutants; H-D1's
scratch witness on the same; every print test file in proto), chain3.sh (merge-ahead dialog: #738 deck K=3 b738 vs b738P,
guarded deck portrait/landscape, LODESTAR studio), chain4.sh (hostile page rules; screen diff 4 pages x 2 widths x 4 themes).

## Re-measured: the defect on main (MY driver, real dialog, ticket read back) — SAME table as DESIGN-H s2
/help Letter D 32 all | None 23, 2..22 no marking on the sheet | Minimum = None | Custom4 = None.
/help A4 30 / 21 (2..20) / = / = ; A5 48 / 40 (2..39) / = ; A5 Custom4: driver start-up race (NOT RE-RUN).
/analysis TP5 Letter 10 / 11 (2..9 AND 11) / = . Crop LOOKED AT: crops/main-s2-default-vs-none.png.
Remedy in the dialog: only cen-home (proto, / at None) read so far: marked top+bottom, 0 words in the bands. Everything else UNDECIDED.

## Premises
| # | command | printed line | verdict |
| H1 | drvA census on proto | 1 of 44 runs read | UNDECIDED |
| H2 | wit.py on mC/mR mutants | not yet run | UNDECIDED |
| H3 | rdA heights across mx scales | not yet read | UNDECIDED |
| H4 | wit.py main vs dialog main None | not yet run | UNDECIDED |
| H5 | census cov_other | 1 of 44 read (0) | UNDECIDED |
| H6 | mx guard runs | not yet read | UNDECIDED |
| H7 | scr.py | not yet run | UNDECIDED |
| H8 | pin runs proto | not yet run; audit test proto == main copy (7f/3p/1s/1x, env) | UNDECIDED |
| H9 | mx theme runs | not yet read | UNDECIDED |
| H10 | ma runs | not yet run; LODESTAR: 24 responses sha1-equal b738 vs b738P, base.css 404 both | UNDECIDED (LODESTAR part SURVIVED) |
| H11 | no printer | — | UNDECIDED (UNVERIFIED) |
| H12 | only Chromium 158 on the machine (/opt/pw-browsers) | — | UNDECIDED (UNVERIFIED) |
| H13 | dialog code isHeaderFooterAvailable_.toString() | NO_MARGINS false; MINIMUM TRUE; else margins top/bottom>0; /help reports document margins {0,0,0,0} | FELL as worded: hf is AVAILABLE at Minimum (readback hfAvail true at Minimum on /help and TP5); "on" was never measured by the design |
| H14 | — | — | UNDECIDED |
(g) CSP header byte-equal main vs proto; test_airgap 5 passed, test_sec_hardening 9 passed on proto.
CI: ci.yml check needs [test, floor, cui-guard, lodestar-py310] — browser NOT in needs (confirms Q4).
Design gap to test (queued, hostile.py): the remedy does not FORCE display/position of the bars when the guard is lifted.
