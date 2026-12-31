# ADR-0607 — The ai family's 15 routes leave `web/app.py` for `web/routes_ai.py`

**Status:** Accepted · **Date:** 2026-12-31 · **Operator:** David Politte (the plan of 2026-12-30, `docs/STATE/polaris-split/PLAN.md`) · **Rests on:** ADR-0599, which holds the method, the proof and what they cannot see · **Ships:** v1.0.354

## What moved

15 routes (Ask, settings, briefing, narrative, translation) and the 15 helpers only they use, word for word. `app.py`: 3,318 → 2,071 lines; the new file has 1,286.

- 32 test patches are aimed at `routes_ai`, among them LAW 1's: the approved gateway's catalogue (a stand-in that fails if the real client is ever built) and the gateway of the armed settings page. The second went through a loop variable; left alone it would have stayed green and built the real client.
- Nothing in `ai/` changed: the proof compares every other file under `src/`.

## Proof

`tools/route_move_proof.py`, this pull request's base against its head, at FastAPI 0.141.1 (Python 3.13) and 0.110.2 (Python 3.11): every definition, every name, every helper handed over, the route table, 1,670 answers byte for byte, and every other file under `src/`. HELD. Both commit ids and the tool's last line are in the pull request, because CI cannot run it.

## Not done

The other families follow, in the plan's order. No function got shorter.
