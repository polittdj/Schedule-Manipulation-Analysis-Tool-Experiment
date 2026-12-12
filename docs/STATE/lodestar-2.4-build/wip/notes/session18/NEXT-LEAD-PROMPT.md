# NEXT SESSION CARD (ADR-0564 decision 3) — pick these BEFORE you start the session
- MODEL: Opus 5.5 as the lead. EFFORT high. Ultracode ON. FABLE and the WEEKLY LIMIT both reset 2026-12-17 05:00Z (Thu 00:00 ET).
  After the reset: Fable second verifiers again for LAW 1 / NUMBERS stages (ADR-0564); before it, every agent Opus (said in each ADR).
- FIRST: `get_session` — read `context_usage`, `autocompact_state` AND `rate_limit_info` (R-171: "allowed_warning" at 85 % on
  2026-12-12 ~17:45Z). Ask the operator their weekly % before any fan-out while it warns.
- The repo push to #738 works from this cloud session (add_repo "push" answered already_present, R-163); branch DELETES are refused
  by the proxy (R-166). Notes-only pushes during a code CI run carry `[skip ci]` (R-166).

# STATE AT 2026-12-12 (lead A184, session 18) — THIS FILE WINS over session17's card
READ, in order: this file · `session18/LEAD-RULINGS-A184.md` WHOLE (R-163 … ; it wins over every brief) · `session18/S18-lead.md`
from its last entry up · `session17/LEAD-RULINGS-A183.md` (R-137 … R-162) and `session16/LEAD-RULINGS-A182.md` as named.
Everything is testimony; the tree and the API are the truth.

## Where each piece is
- MAIN ad6bfebe (#759, ADR-0568, v1.0.319). #738 (`claude/nice-fermi-vwsjau`): code = 35bb85e (lane RS carried); CI #2258 on it
  ALL GREEN, 12 of 12 (R-167). Later commits are notes only.
- LANE P (print; LAW 1): DESIGN-P-v3 RULED (R-169). BUILT by P-B and FIRST-VERIFIED by P-V1 (0 PRODUCT) — the build is
  `session18/wip/P-B.patch` (16 files; applies clean to ba09ff5; REBUILD the pyz after). OWED, ruled by R-173: P-FIX1 (Sonnet,
  anti-weakening: TEETH-1 force-copy witnesses, TEETH-2 guard-marking witness, CI-1 ci.yml browser job's JDK chmod step, TEXT-1..3)
  -> P-RV1 (Opus) -> P-V2 (FABLE second verifier, LAW 1) -> the lead's carry-in + CI. Brief: `session18/lanes/P-BUILD.md`; notes
  `session18/notes/P-B*.md`, `P-V1*.md`. Disclosed: scripting off + a partial selection + "Selection only" prints one blank
  unmarked sheet (content-free; Q-g). The operator: no 4x6 / postcard printing at 200 % (R-170).
- LANE R (reader / record robustness: E-08-F2, E-11-F1/F2, E-20-F1, R-110 D1/D2/H1/N3): `session18/R-design/DESIGN-R-v2.md`
  (+ ATTACK-R, DESIGN-R, R-proto-v2.patch) — NOT RULED: the lead rules Q1-Q16 (§10). Q8 touches POLARIS product code
  (onepager.py / onepager_risks.py) while POLARIS is paused: rule it explicitly. Order measured: R1 + R2 apply clean on top of
  DD-v3 and P-v3; R3 + R4 conflict with DD in two hunks -> after DD. DD's builder must bound the data date (Q10b).
- DD (the data date starts at the file's status date; Compare: CURRENT's — R-84 (3)): `session18/dd/DESIGN-DD-v3.md`
  (+ ATTACK-DD2, DD-v3.patch) — NOT RULED: the lead rules its §10. Census: 0 of 8,688 shaded / 274 named bars move across 72
  files. A7 / A8 stay the operator's (MS Project's own fallback).
- THE TEST BUILD the operator holds: LODESTAR-2.5.0-TEST-CONV (their Desktop shortcut starts it). OWED (R-165): tell them, in plain
  words with PowerShell steps, when a newer build replaces it. The next TEST build carries lane RS (+ whatever is carried then).

## OWED NEXT (in order)
1. Lane P: finish build + verify loops (above); carry into #738 (the lead rebuilds the pyz, wheel, nine installers); CI.
2. Rule DESIGN-R-v2 and DESIGN-DD-v3; build DD then R (R1 + R2 may go beside DD); carry each in, serialized (shared files:
   server.py, lodestar_studio.py, test_lodestar_pyz.py, README.md, the archive — three-way merges).
3. Stage E's TEETH / TEXT backlog (R-152, R-162 N1/N2, R-110 H2 / P1, …), then stage F (README / ADR sentences of CONV, P, R, DD,
   RS; the named limits), then a TEST build for the operator, then the 2.5.0 close-out and the merge (the lead merges, ADR-0564).
4. POLARIS item after 2.5.0 (R-142, R-156/157): ask each Java its version; setup.sh's Java-21-only class.

## The operator
- Open with "YOU DO:", times in ET, numbered yes / no questions with a default; PowerShell one command per block.
- LODESTAR is the priority; POLARIS is paused. The backup branch `claude/a183-backup` is theirs to delete in the web page (R-166).
