# ADR-0603 — The changes family's 14 routes leave `web/app.py` for `web/routes_changes.py`

**Status:** Accepted · **Date:** 2026-12-31 · **Operator:** David Politte (the plan of 2026-12-30, `docs/STATE/polaris-split/PLAN.md`) · **Rests on:** ADR-0599, which holds the method, the proof and what they cannot see · **Ships:** v1.0.350

## What moved

14 routes (compare, integrity, evolution, driving path, path, what-if) and the 2 helpers only they use, word for word. `app.py`: 8,022 → 7,163 lines; the new file has 918.

- Two rows of the rounding ledger follow their `round()` calls, each with its classification.

## Proof

`tools/route_move_proof.py`, this pull request's base against its head, at FastAPI 0.141.1 (Python 3.13) and 0.110.2 (Python 3.11): every definition, every name, every helper handed over, the route table, 1,670 answers byte for byte, and every other file under `src/`. HELD. Both commit ids and the tool's last line are in the pull request, because CI cannot run it.

## Not done

The other families follow, in the plan's order. No function got shorter.
