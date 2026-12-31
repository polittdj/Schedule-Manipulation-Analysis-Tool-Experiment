# ADR-0601 — The onepager family's 20 routes leave `web/app.py` for `web/routes_onepager.py`

**Status:** Accepted · **Date:** 2026-12-31 · **Operator:** David Politte (the plan of 2026-12-30, `docs/STATE/polaris-split/PLAN.md`) · **Rests on:** ADR-0599, which holds the method, the proof and what they cannot see · **Ships:** v1.0.348

## What moved

20 routes (the One-Pager and its comparison) and the 2 helpers only they use, word for word. `app.py`: 8,918 → 8,729 lines; the new file has 210.

- The only two pairs of routes whose order means anything are here (`/export/pptx/onepager` before `/export/{fmt}/onepager`, and the comparison's): the proof and `tests/web/test_route_families.py` hold it.
- Six test patches are aimed at `routes_onepager`, among them the frozen clock of the deck tests.
- `pyproject.toml` exempts `web/routes_*.py` from E501, one line for all: the routes had `app.py`'s exemption.
- This is the one file that Job 3 (Marco in the One-Pager's place) will replace.

## Proof

`tools/route_move_proof.py`, this pull request's base against its head, at FastAPI 0.141.1 (Python 3.13) and 0.110.2 (Python 3.11): every definition, every name, every helper handed over, the route table, 1,670 answers byte for byte, and every other file under `src/`. HELD. Both commit ids and the tool's last line are in the pull request, because CI cannot run it.

## Not done

The other families follow, in the plan's order. No function got shorter.
