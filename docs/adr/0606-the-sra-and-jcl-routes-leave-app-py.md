# ADR-0606 — The sra family's 26 routes leave `web/app.py` for `web/routes_sra.py`

**Status:** Accepted · **Date:** 2026-12-31 · **Operator:** David Politte (the plan of 2026-12-30, `docs/STATE/polaris-split/PLAN.md`) · **Rests on:** ADR-0599, which holds the method, the proof and what they cannot see · **Ships:** v1.0.353

## What moved

26 routes (SRA and JCL) and the 27 helpers only they use, word for word. `app.py`: 5,208 → 3,318 lines; the new file has 1,949.

- The largest: 26 routes and 27 helpers. `register_sra` is about 1,250 lines, as it was inside `create_app()`; word for word is what makes the move provable, and shortening it is another job.
- 43 rows of the rounding ledger; five test patches (a simulation counted, the offload's decision, the sweep's cap, the upload's cap, the JCL export's inputs).

## Proof

`tools/route_move_proof.py`, this pull request's base against its head, at FastAPI 0.141.1 (Python 3.13) and 0.110.2 (Python 3.11): every definition, every name, every helper handed over, the route table, 1,670 answers byte for byte, and every other file under `src/`. HELD. Both commit ids and the tool's last line are in the pull request, because CI cannot run it.

## Not done

The other families follow, in the plan's order. No function got shorter.
