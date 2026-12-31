# ADR-0608 — The session family's 16 routes leave `web/app.py` for `web/routes_session.py`

**Status:** Accepted · **Date:** 2026-12-31 · **Operator:** David Politte (the plan of 2026-12-30, `docs/STATE/polaris-split/PLAN.md`) · **Rests on:** ADR-0599, which holds the method, the proof and what they cannot see · **Ships:** v1.0.355

## What moved

16 routes (home, upload, example, target, role, language, wipe) and the 13 helpers only they use, word for word. `app.py`: 2,071 → 1,133 lines; the new file has 963.

- The last family. What is left in `app.py` is the server: six routes (closing, heartbeat, whoami, system, shutdown, healthz), the watchdog, `serve()` and `run()`, and an import list that only old tests read.
- LAW 1's wipe test hands the wipe a cache of its own; its patch is aimed at `routes_session`, and its control proves that the wipe takes it.
- Two rows of the rounding ledger.

## Proof

`tools/route_move_proof.py`, this pull request's base against its head, at FastAPI 0.141.1 (Python 3.13) and 0.110.2 (Python 3.11): every definition, every name, every helper handed over, the route table, 1,670 answers byte for byte, and every other file under `src/`. HELD. Both commit ids and the tool's last line are in the pull request, because CI cannot run it.

## Not done

The clean-up: the import list, the comments that still say where a name used to be, and `engine/` importing `importers/`. No function got shorter.
