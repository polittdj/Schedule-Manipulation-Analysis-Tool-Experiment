# ADR-0549 — The windowless-subprocess guard reads NAMES and judges its whole class: an aliased, from-imported or `getattr` spawn without `creationflags` / `stdin` is named, `asyncio`'s spawners carry the same two keywords, and a spawn that cannot carry `creationflags` at all is an offender wherever it appears

**Status:** Accepted · **Date:** 2026-12-02 · **Extends:** ADR-0149 (the guard) and ADR-0547 (the resolver it now
uses, `tests/ast_reach.py`) · **Ships:** tests only — no `src/` change, v1.0.301 unchanged · **Asked by:** the
operator, 2026-12-02 (a task ADR-0547 had counted and left open)

## Context

`tests/test_windowless_subprocess.py` (ADR-0149) requires every runtime spawn to pass an explicit `creationflags`
(Windows' `CREATE_NO_WINDOW`; 0 elsewhere) and `stdin` — on the windowless (`pythonw`) deployment a console child
without them flashes a window, and one inheriting an invalid console handle can hang. It found spawns by ONE
spelling: an `ast.Attribute` call `subprocess.<run|Popen|check_output|check_call|call>` whose value is the bare name
`subprocess` — the census's old blind spot (ADR-0547). Measured on `main`: it saw all 12 spawns, so nothing had
escaped; the gap was latent.

## Decision

The guard resolves each call's target through `ast_reach.Names` (imports, aliases, `getattr`, assignment aliases)
and judges the class, not the spelling:

| target (resolved) | rule |
| --- | --- |
| `subprocess.run` / `Popen` / `check_output` / `check_call` / `call`; `asyncio.create_subprocess_exec` / `_shell` | must pass `creationflags` AND `stdin` by name |
| `os.system`, `os.popen`, `os.spawn*` (8), `subprocess.getoutput` / `getstatusoutput` | an offender wherever it appears: none can take `creationflags` |

`spawn_offenders(source, rel)` is the guard's one function; the tree test and the twins call it.

## Red first

Ten unsafe spellings (an alias, a from-import with and without a rename, `getattr`, an assignment alias, an `asyncio`
spawn, `os.system`, a from-imported `os.popen`, `os.spawnv`, `subprocess.getoutput`): **the guard as it stood named
0 of 10; the new one names 10 of 10.** Four safe ones — an alias carrying both keywords, an `asyncio` spawn carrying
both, a local function named `run`, a method named `run` — are named by neither. On the tree the guard counts the same
**12** spawns, none an offender. Reverting the matcher to the old spelling (a scratch copy, the WHOLE module run):
**9 failed, 6 passed** — the nine spellings only names can see; `subprocess.getoutput` written literally stays caught
by the class widening alone, as it should.

## Deliberately NOT done

- `os.exec*` (it replaces the running process rather than adding a child; whether a console flashes on Windows
  is UNVERIFIED here), `os.startfile` and `webbrowser` (no console child) and the
  process pool (`pythonw` children have no console) are outside this guard's class; ADR-0547's census pins them.
- A splat (`subprocess.run(argv, **opts)`) stays an offender: the keywords cannot be read, as before.
