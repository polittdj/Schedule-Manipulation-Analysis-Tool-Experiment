# ADR-0610 — What `create_app()` checks first, and what the source imports, are tested

**Status:** Accepted · **Date:** 2026-12-31 · **Operator:** David Politte ("Close the gaps", 2026-12-31) · **Rests on:** ADR-0609, whose reviewers found both · **Ships:** nothing (tests and documents)

## The two gaps

Both are older than the module split, and both were in the tests: the program did, and does, the right thing.

1. **`create_app()` starts by putting the redacting log handler on and by refusing to build when a library that can send data is declared.** Deleting either call was caught (`tests/web/test_startup_guards.py`, audit M6 and L3). Four other faults were not: the two calls swapped, either one made only when no session is given, and the refusal coming after the app was already built.
2. **The egress guard reads what `pyproject.toml` declares.** `import requests` in a module of `src/`, undeclared, passed the guard: on a clean machine it fails, and on a machine where something else has installed it, it works and nobody is told.

## What holds them now

- `tests/web/test_startup_guards.py`, made stricter where it stands: both checks with a session given and without one; nothing of the app exists when it refuses; the handler is on before the egress check speaks.
- `tests/guards/test_egress.py`: every Python file of `src/` is read, and the libraries it imports from outside the standard library must be exactly `fastapi`, `jinja2`, `pydantic`, `uvicorn` and the optional `psutil`, also inside a function or a `try`. A name chosen while the program runs is refused, since nobody can read it. `fastapi.testclient` is refused by name: it loads `httpx`, the only one of the four libraries' 192 parts that loads a forbidden client. A new library is a decision: it goes into that list, into `pyproject.toml` and into the table of transport primitives.

**What this record first said, and was wrong.** That no test noticed when `create_app()` lost its checks: said by a reviewer of ADR-0609 and repeated by this session, which had both run the launcher's, the egress and the logging tests, and not the one file whose name is start-up guards. The reviewer of this change ran it. A survivor is "not caught by what I ran" until the whole suite, or a search for the name, says otherwise.

## Not done

Someone who wants to hide an import still can (`exec`, `runpy`, a spec loaded by hand): this reads honest code. The census of transport primitives (`tests/ai/test_txlog_law1.py`) does not know every door of the standard library either; the reviewer lists some it misses, `loop.create_connection`, `ssl.create_connection` and `logging.config.listen` among them. None is used in `src/`.

The guard still does not walk the libraries that our libraries bring with them. `pyproject.toml` says so at the FastAPI ceiling (ADR-0563): that walk must come before the ceiling is raised.
