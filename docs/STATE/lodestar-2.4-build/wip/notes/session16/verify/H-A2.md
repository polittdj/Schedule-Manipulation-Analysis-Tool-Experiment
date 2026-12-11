# H-A2 — second plan attacker on DESIGN-H-v2 (v4), POLARIS R-104 hotfix. Started 2026-12-11 02:14Z.
The detail lives in hot/ATTACK-H2.md (written as I go). Probes: hot/probes/H-A2/.
- Own tools: rdC.py (reader: pdftotext -bbox + pdftoppm ink), wtC.py (cheap witness), drvC.py (= H-A1 drvA + model scale,
  zoom, hf 'leave'), srvC.py (= H-A1 srvA), anaC.py (tab / words / faith), mkmut.py (10 mutants of v4) + mClone.
- Servers mine: 8871-8880 (main cui/unc/empty, v4 cui/unc/empty, LODESTAR b738/m738, POLARIS K=3 b738/m738).
- H-A1's leftover servers (srvA 8863-8865, srvL 8866-8867, srvP7 8868-8869; timeout 10000 s from ~01:34Z) were NOT
  killed by me: the auto-mode rule lets an agent stop only processes it started unless the USER asks. They are idle.
- wt/HOT untouched (only `git archive`).
- DONE 05:00Z: see hot/ATTACK-H2.md and notes/H-A2-RETURN.md. Finding Z (UI zoom 175 % truncates the v4 bar, lifted and
  guarded) is the one premise that fell; everything else on v4 survived by measurement.
