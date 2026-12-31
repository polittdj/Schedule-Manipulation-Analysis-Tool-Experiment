# ADR-0604 — The schedule family's 18 routes leave `web/app.py` for `web/routes_schedule.py`

**Status:** Accepted · **Date:** 2026-12-31 · **Operator:** David Politte (the plan of 2026-12-30, `docs/STATE/polaris-split/PLAN.md`) · **Rests on:** ADR-0599, which holds the method, the proof and what they cannot see · **Ships:** v1.0.351

## What moved

18 routes (analysis, card, WBS, standards, portfolio, mission, risks, groups) and the 12 helpers only they use, word for word. `app.py`: 7,163 → 5,937 lines; the new file has 1,287.

- `/groups` had been kept back while work on it was queued (ADR-0383, ADR-0390, "stays fenced"); its routes and its page body move together here.
- One row of the rounding ledger, and two tests that imported a moved helper by name.

## Proof

`tools/route_move_proof.py`, this pull request's base against its head, at FastAPI 0.141.1 (Python 3.13) and 0.110.2 (Python 3.11): every definition, every name, every helper handed over, the route table, 1,670 answers byte for byte, and every other file under `src/`. HELD. Both commit ids and the tool's last line are in the pull request, because CI cannot run it.

## Not done

The other families follow, in the plan's order. No function got shorter.
