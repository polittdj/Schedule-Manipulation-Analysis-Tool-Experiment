# ADR-0599 — POLARIS's 160 routes move out of `web/app.py` by family, word for word, and every move is proved by a tool that can refute it · pull request 0: the instruments, no route moved

**Status:** Accepted · **Date:** 2026-12-30 · **Operator:** David Politte (the plan of 2026-12-30, approved with all four of its calls: `docs/STATE/polaris-split/PLAN.md`) · **Continues:** ADR-0297, ADR-0349, ADR-0350 to ADR-0390 (the page bodies) · **Closes:** A0923-DOC-001 · **Ships:** nothing (tests, tools and documents; version 1.0.346 stays)

## 1. Context

The operator, 2026-12-27 and 2026-12-30: "split POLARIS into separate modules. One codebase, clean modules, separate front ends, the way Marco has its own … Move the routes out by family, one pull request each, with no change to any number or page."

Measured on `main` @ `d20db743`: `web/app.py` is 9,553 lines, `create_app()` 6,447 of them, and all 160 routes are closures inside it. The page bodies left long ago; the routes never did. Moving 154 of them takes 103 helpers along (measured by doing it, below), and only **18 are shared** by two or more families.

## 2. Decision

1. **Nine families, one file each,** `web/routes_<family>.py`: trends, onepager, quality, changes, schedule, margin, sra, ai, session. Six routes stay with the server (`/api/closing`, `/api/heartbeat`, `/api/whoami`, `/api/system`, `/api/shutdown`, `/healthz`). `tests/web/route_families.tsv` is the cut, route by route.
2. **One function per file,** `register_<family>(app, kit)`, called by `create_app()`. The routes move into it **word for word**, decorators included. That is what makes "nothing changed" a thing that can be checked.
3. **Never an `APIRouter`.** Up to FastAPI 0.136 `include_router` copies the routes into the app; from 0.137 it adds ONE opaque object (read in both sources; 0.141.1 is pinned, 0.110.2 is the floor). Fourteen tests and tools walk `app.routes`: some would go red, five would go on passing over what is left.
4. **Never a sub-folder.** Guards of the web layer read `web/*.py`.
5. **A helper goes down only as far as its readers need.** One family: it moves with it. More: to `web/routekit.py`. A helper nested in `create_app()` is handed over by the kit and bound to its old name inside `register_`, so a route's closure is the same (`tests/web/test_workbook_marking_per_request.py` finds the workbook routes by one of them). A module-level one is imported at the top of the file and stays a global, so a test can still patch it.
6. **What a family owns leaves `web.app`.** A re-export would keep a misplaced test patch alive and useless.
7. **Behind one front end.** This gives clean files, not a program per family; the operator confirmed that POLARIS and Marco are the two front ends.
8. **One short ADR per pull request** of the series (ADR-0564 decision 8), from this one on.

## 3. The proof (`tools/route_move_proof.py`)

It compares the base tree with the new one, each in processes of its own, at both ends of the supported FastAPI range:

| Part | Holds | Catches |
| --- | --- | --- |
| (a) definitions | every function, constant and nested helper exists once, equal by syntax tree; what is left of `create_app()` is equal; nothing is new but the scaffolding of a move | a changed word, default or constant; a route lost or doubled |
| (b) names | every global a definition uses leads to the same definition, import by import | the right name from the wrong module; an import only a type checker sees |
| (c) wiring | every closure cell of the built app holds the function of its own name | two helpers of one type swapped in the kit, which mypy, (a) and (b) let pass |
| (d) route table | the same routes, the same order where two can match one request, the same OpenAPI content | a lost response class, a form field that became a query field |
| (e) pages | 1,670 answers, byte for byte, with the headers a route sets | anything nobody thought of |
| (f) everything else | every other file under `src/` is the same; one edited by hand is named on the command line, and the last line then says so | an edit that no page happens to show |

`/openapi.json` is compared by its content: it lists the routes in the order they were registered, and that order changes when a scattered family is gathered. No page links to it.

**The pages.** `tests/web/oracle_corpus.py` renders every GET at eight session states and is unchanged but for one thing: the headers are kept. It had never sent 47 of the 50 POST routes, and 17 GET routes had only ever refused. `tests/web/oracle_sequences.py` clicks through each family in a fresh session (471 steps): **every one of the 160 routes now gives a real answer**, and a test holds that.

**It was tried before it was trusted.** `main` against itself: 0 differences at both ends, about 100 seconds. All nine families moved in a scratch copy by a script: the only things it refused were four SRA-input helpers the script had deliberately left without a home.

**Its reviewer refuted the first draft.** It said HELD of three trees whose behaviour had been changed: a word gone from the list that stops the AI from accusing (`ai/citations.py`; the draft read the route files and the pages, and no page shows that word), a decorator on `register_trends`, and an imposter inside the kit's class (the draft skipped the scaffolding of a move unread, and knew a helper by its name alone). Part (f) is the answer to the first. For the others the scaffolding has ONE shape, checked whole (`refusals`), a helper is known by what its compiled code does, step by step, with its defaults, and a star import, a `global` and an import no route file had before are refused. A second look by the same reviewer found one more way in, an import beside the definitions a page module takes (`from math import fsum as sum`): refused too. All 14 of the reviewer's changes of behaviour are refuted now, and the two that change nothing still pass. `tests/guards/test_route_move_proof.py` breaks a clean move 29 ways, by name; and of 47 checks taken out of the tool one at a time, each turned one of its tests red (one of them on Python 3.11 alone, which names a call's keywords another way).

**CI cannot run it** (every checkout is one commit deep, and a job has one FastAPI). It is run on the final head of every pull request of the series, and the two commit ids and its last line go into the pull request.

## 4. What the proof cannot see, and what holds it

- **A test's patch that reaches nobody.** 54 `setattr` calls aim at `web.app`. `tests/guards/test_app_patches_reach_their_reader.py` requires the name to be read by the code of the very module it is put on. One of the 54 went through a loop variable, where the draft of that guard could not see it: the approved gateway's test (LAW 1), which would have gone on, green, to the real client. Five tests that assert "never called" got a control that shows their fake IS the one that would be called; two of those are LAW 1's (`/session/wipe`, and the gateway's catalogue, which would have built the real client).
- **A guard that reads a file its subject has left.** `tests/route_layer.py` finds the files; the guards that named `app.py`, and the two lists of 42 modules typed by hand, ask it.
- **A walk over the routes that shrinks.** Five had no floor or a loose one; they have today's count.
- **A module nobody placed.** Every `web/*.py` is in `LAYER_ORDER`, or named as outside it.

## 5. Not done

- No route has moved. The families follow, one pull request each; then a clean-up (the operator's call 4): the import list of `app.py` that only tests still use, and `engine/` importing `importers/`.
- The functions stay as long as they are: `register_sra` will be about 1,250 lines.
- `CLAUDE.md` said that `app.py` has 8,037 lines (A0923-DOC-001). It says no number now.
