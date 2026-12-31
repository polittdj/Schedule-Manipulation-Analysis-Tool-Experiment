# ADR-0605 — The margin family's 12 routes leave `web/app.py` for `web/routes_margin.py`

**Status:** Accepted · **Date:** 2026-12-31 · **Operator:** David Politte (the plan of 2026-12-30, `docs/STATE/polaris-split/PLAN.md`) · **Rests on:** ADR-0599, which holds the method, the proof and what they cannot see · **Ships:** v1.0.352

## What moved

12 routes (margin, EVM, resources) and the 2 helpers only they use, word for word. `app.py`: 5,937 → 5,208 lines; the new file has 740.

- Four helpers that turn the session into SRA inputs (`_ssi_three_point`, `_schedule_branches`, `_schedule_conditionals`, `_correlation_spec`) are used by this family and by SRA. They need the engine's SRA types and no route, so they went down to `web/ssi.py`, beside the run they feed, and not into the kit.
- Six rows of the rounding ledger.

## Proof

`tools/route_move_proof.py`, this pull request's base against its head, at FastAPI 0.141.1 (Python 3.13) and 0.110.2 (Python 3.11): every definition, every name, every helper handed over, the route table, 1,670 answers byte for byte, and every other file under `src/`. HELD. Both commit ids and the tool's last line are in the pull request, because CI cannot run it.

## Not done

The other families follow, in the plan's order. No function got shorter.
