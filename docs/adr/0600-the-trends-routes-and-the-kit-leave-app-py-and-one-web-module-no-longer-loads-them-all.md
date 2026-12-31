# ADR-0600 — The trends family's 18 routes leave `web/app.py` for `web/routes_trends.py`

**Status:** Accepted · **Date:** 2026-12-31 · **Operator:** David Politte (the plan of 2026-12-30, `docs/STATE/polaris-split/PLAN.md`) · **Rests on:** ADR-0599, which holds the method, the proof and what they cannot see · **Ships:** v1.0.347

## What moved

18 routes (trend, CEI, S-curve, curves, forecast, volatility) and the 5 helpers only they use, word for word. `app.py`: 9,553 → 8,918 lines; the new file has 533.

- `web/routekit.py` comes with it: the fourteen helpers that two or more families share. Those that read the running app are built once per app by `route_kit(app)` and handed over in a frozen `RouteKit`; the rest are plain module names.
- **`web/__init__.py` looks its six names up when they are asked for** (PEP 562). It imported `web.app`, so importing ANY module of the package built the whole application first, and a routes file would have been loaded by the app it sits below. All 55 web modules load alone now, and only `app` loads `app`. Spelled without `importlib`: the Law 1 census of transport primitives refuses a module named by a variable, and it is right to.

## Proof

`tools/route_move_proof.py`, this pull request's base against its head, at FastAPI 0.141.1 (Python 3.13) and 0.110.2 (Python 3.11): every definition, every name, every helper handed over, the route table, 1,670 answers byte for byte, and every other file under `src/`. HELD. Both commit ids and the tool's last line are in the pull request, because CI cannot run it.

## Not done

The other families follow, in the plan's order. No function got shorter.
