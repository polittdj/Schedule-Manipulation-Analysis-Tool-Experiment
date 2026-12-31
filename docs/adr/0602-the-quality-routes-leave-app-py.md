# ADR-0602 — The quality family's 15 routes leave `web/app.py` for `web/routes_quality.py`

**Status:** Accepted · **Date:** 2026-12-31 · **Operator:** David Politte (the plan of 2026-12-30, `docs/STATE/polaris-split/PLAN.md`) · **Rests on:** ADR-0599, which holds the method, the proof and what they cannot see · **Ships:** v1.0.349

## What moved

15 routes (ribbon, workbench, scorecards, drill, performance) and the 7 helpers only they use, word for word. `app.py`: 8,729 → 8,022 lines; the new file has 752.

- The patch guard named a reader the plan had not: `/api/scorecards/buffer` calls `compute_sra` too, as `/api/sra` does, whose runs a speed test counts. That test is right as it is until the SRA routes move, and the guard's list says so.

## Proof

`tools/route_move_proof.py`, this pull request's base against its head, at FastAPI 0.141.1 (Python 3.13) and 0.110.2 (Python 3.11): every definition, every name, every helper handed over, the route table, 1,670 answers byte for byte, and every other file under `src/`. HELD. Both commit ids and the tool's last line are in the pull request, because CI cannot run it.

## Not done

The other families follow, in the plan's order. No function got shorter.
