# Lead A194 log (LODESTAR 2.9.0's close-out), started 2026-12-24 04:47Z
- Meter 19 % at the start; `get_session`: 1,000,000 tokens, threshold 901,600. The chat is titled A195 in the app; the operator named the lead A194.
- CI on `85b32b5e` (run 51484628141): red on the installer lockstep test alone (shard 5/6 on both Pythons, floor 3/3) and what waits on it; the macOS job never got a machine (0 steps). Not re-run: the final head runs it.
- Fable's week, the operator, 2026-12-24: "Fable will reset at 12:01" (05:01Z). Started 05:03Z; the agents' own logs show the model asked for.
- Before Fable, in scratch copies only: V3-2 to V3-4, the ADR's draft, the close-out list. **Lead ran** both mutants of V3-2 and V3-3 again: 4 and 4 red by name, 14 green on the clean tree.
- **Fable, two agents, 1 h 33 min** (VERIFY-A194-fable.json): nothing to change in `src/`. So no test 2, and R-A193-27 (V3-1) is disclosed in the README and goes with 2.10.0's first change.

## Rulings (R-A194-N)
- **R-A194-1** A-1 and A-2 hold the merge (ADR-0564: a guard of LAW 1 or LAW 2 with a living mutant); tests only. A-3, B-4 and B-5 are closed in the same patch: a hand case each. V2-7 stays in the backlog.
- **R-A194-2 (B-3)** A stop is drawn from the start of the last day worked: kept. Every bar ends at the start of its finish day, in 2.8.1 too; moving one edge would make a piece longer than a one-day task's bar beside it. Said in
  the README and ADR-0582.
- **R-A194-3 (UID 4136 of File2)** A Stop date inside a drawn stop: the pieces come from the work records, the shading ends with them. What MS Project draws there: UNVERIFIED, said in the README.

## The close-out (2026-12-24)
- **Five test gaps closed, tests only** (TEETH-A194.json): 8 cases. Another agent, which had not written them, planted 50 mutants; one lived that matters: a sheet whose first page prints no header. **Lead** closed it in the shared
  marking helper, red on that mutant (2 cases), green without it.
- **The program is the one the operator passed.** LODESTAR.pyz against test build 1's: 62 members each, one line differs, the version.
- **Two fact checkers on the documents, before the push:** 20 wrong or too wide sentences, all corrected; among them the two-a-row rule (README, USER-GUIDE, DESIGN-SYSTEM), "every earlier export restores" (not 2.0's), and
  "blind", which the last verifier was not: its brief gave it the earlier reports.
- Wheel and nine installers rebuilt last; `tests/installer`, packaging and the version pins 152 passed; documents and guards 689; the touched modules and Python 3.10's 428.
