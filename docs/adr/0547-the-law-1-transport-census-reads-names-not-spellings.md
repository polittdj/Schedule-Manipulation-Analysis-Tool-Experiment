# ADR-0547 — The Law-1 transport census reads NAMES, not spellings: an AST walk resolves imports, aliases, `getattr` and dynamic imports and follows re-exports and private machinery across modules — on the tree where the grep pinned seven transport sites it finds twelve (five local-only features no token ever matched), now pinned primitive by primitive

**Status:** Accepted · **Date:** 2026-12-02 · **Extends:** ADR-0469 (the census, WP7) and ADR-0541 (its seventh
entry) · **Ships:** tests only — no `src/` change, v1.0.301 and LODESTAR 2.2.1 unchanged · **Companion:**
ADR-0548 (LODESTAR's Python 3.10 floor, executed) — the two share `tests/ast_reach.py`

## Context — what was reported, what was verified, and the class beside it

During the LODESTAR 2.4 build (pull request 738) an attack agent reported that
`tests/ai/test_txlog_law1.py::test_every_transport_primitive_lives_in_a_pinned_module` — whose docstring
promised "a new module that can reach a socket or spawn a process goes red by name" — grepped twelve literal
spellings (`TRANSPORT_TOKENS`: `subprocess.run(`, `socket.socket(`, `HTTPConnection(`, …) and named nothing
spelled otherwise. **Verified by reading:** the tuple names no `os.system(`, `os.popen(` or `os.exec*`.
**Testimony until executed:** that `from subprocess import run`, `os.system(`, `os.popen(`, `os.execv(` and
`import urllib.request as u; u.urlopen(` go unnamed in a scratch tree.

**Executed (pristine `main` @ `78685917`, a scratch copy of `src/` — never the working tree).** 39 spellings
that reach a primitive and 10 that only touch a transport module, each written as a new module:

| | the grep census (as shipped) | the AST census (this ADR) |
| --- | --- | --- |
| 39 reaching spellings | **2** named (`HTTPSConnection(` / `HTTPConnection(` — its two tokens without a module prefix) | **39** named, by module and primitive |
| the attack agent's five | **0** named — the report CONFIRMED | 5 named |
| 10 that reach nothing (`subprocess.DEVNULL`, `socket.timeout`, an annotation, `pathname2url`, `freeze_support`, a public door, …) | 0 named | 0 named |

**The class beside the case (QC-3: count the class, not only the case).** The docstring's own criterion is "can
reach a socket or spawn a process". Measured on the same tree, four candidate rules:

| rule | runtime modules named |
| --- | --- |
| the grep, as shipped | 7 — exactly `TRANSPORT_SITES` |
| the REPORTED primitives (subprocess, `os.system/popen/exec*/spawn*`, `pty.spawn`, `socket`, `http.client`, `urllib.request`, `ftplib`, `smtplib`), names resolved | **7** — the same seven, the same primitives each |
| + the std-lib's other socket and process primitives (`webbrowser`, `http.server` / `socketserver`, process pools, `asyncio` subprocesses and streams, the logging handlers that send, `poplib` / `imaplib` / `xmlrpc` / `wsgiref`, …) | 10 |
| + the runtime closure's own (`uvicorn`, and `anyio` / `click` which arrive with it) | 11 |
| + another module's private machinery (a module reaching `ollama._urllib_header_opener`) | **12** |

So the operator's expectation — "confirm the existing pinned set is unchanged" — **holds for the reported list
and is refuted by the docstring's own criterion**. The five modules on `main` that reached a socket or a process
with no token for it, each a reviewed, local-only feature its own ADR describes:

| module | what it reaches | the feature | why no token matched |
| --- | --- | --- | --- |
| `web/app.py` | `uvicorn.Server` | `serve()` binds the server POLARIS runs on; refuses a non-loopback host first | a third-party server; no std-lib token |
| `web/offload.py` | `concurrent.futures.ProcessPoolExecutor` | a one-worker pool for the CPU-bound SRA offload (local child, local pipes) | a process pool is not `subprocess.*(` |
| `lodestar/server.py` | `http.server.ThreadingHTTPServer`, `socketserver.TCPServer` | LODESTAR's std-lib server, bound to 127.0.0.1 (ADR-0539) | a listening server is not a client token |
| `lodestar/__main__.py` | `webbrowser.open` | opens `http://127.0.0.1:<port>/launch` | a browser launch is not `subprocess.*(` |
| `ai/openai_compat.py` | `schedule_forensics.ai.ollama._urllib_header_opener` | the loopback OpenAI-compatible client; its default opener is ollama's PRIVATE function | **no primitive appears in its text at all** — it reaches the socket through another module's machinery |

The last row is the one no spelling-based or alias-resolving census can see: the reach crosses a module boundary.
`ai/gateway.py` does the same with `ollama._NO_REDIRECT_OPENER` (it was pinned for its own
`urllib.request.Request`, so the grep never had to see it).

**Also counted, not changed (out of this ADR's scope):** `tests/test_windowless_subprocess.py` (ADR-0149) shares
the blind spot — it matches `subprocess.<fn>(` only when `subprocess` is a bare name — but on `main` it sees all
12 spawn calls the resolver sees, so nothing escapes it today. `ctypes` (in `__main__.py`, `ai/config_store.py`,
`web/system.py`) reaches whatever it calls and is beyond any walk of Python source.

## Decision

1. **`tests/ast_reach.py` (new, shared with ADR-0548)** — `Names` binds every name a module gives to a module
   or an attribute (imports, relative ones against the module's package, star imports, assignment aliases to a
   fixpoint); `resolve` turns `Name` / `Attribute` / `getattr(m, "x")` / `importlib.import_module("m")` /
   `__import__("m")` into a dotted path — a COMPUTED name is reported as `<module>.<dynamic>` /
   `<dynamic import>`, never dropped; `reaches` yields every path read (not stored, not inside an annotation),
   every import's binding and every star import.
2. **The census** (`transport_sites`) reaches through two more doors: **re-exports** (`schedule_forensics.x.run`
   is whatever `run` is bound to in `x`, followed until it stops changing) and **carriers** — a module-level
   binding that is not a public `def` / `class` (a private function or class, or ANY assignment) whose
   definition reaches a primitive or another carrier, to a fixpoint. A pinned module's PUBLIC functions and
   classes are its doors, where its policy runs; reaching past the door is a site.
3. **`TRANSPORT_PRIMITIVES`** — the table of callables and classes that open a connection, create or bind a
   socket, resolve a name over the network, or start a process, for the std-lib and the three runtime-closure
   packages that carry one. Constants, exceptions and annotations are not primitives.
4. **`TRANSPORT_SITES` becomes `{module: the exact primitives it reaches}`** — twelve entries, each with its
   reason. A new module, or a new primitive in a pinned module (the gateway reaching a raw socket), goes red by
   name; the old set-level pin could not see the second.
5. **Guards on the guard:** `NOT_EVERYWHERE` declares the eight table names some interpreter lacks (Windows-only
   `os.startfile` / `socket.fromshare`; 3.12's two `ForkingUnix*Server`s; 3.13's removed `nntplib` /
   `telnetlib`; 3.14's removed `URLopener` / `FancyURLopener` — measured on CPython 3.10–3.14, Linux) and every
   other name must exist here, so a misspelled primitive is red, not a silent hole; and
   `REVIEWED_RUNTIME_DEPENDENCIES` pins the declared runtime the third-party rows were written against, so a new
   dependency reddens the census until its entry points are reviewed.

## Red first

The twins live in the module: 41 reaching spellings (the 39 above less `os.fork`, plus `getattr` with a default
and two re-export forms) each named exactly; 10 controls named by none; a pinned module gaining a primitive named.
Then each part was broken in a scratch copy (pristine `main` + the two new files), the WHOLE module run:

| break | result |
| --- | --- |
| pristine (control) | 63 passed |
| tree: a new module, `from subprocess import run` | **1** failed — the census: `NEW transport site zz_planted.py: ['subprocess.run']` |
| tree: `ai/gateway.py` gains `socket.create_connection` | **1** — `ai/gateway.py: reaches ['socket.create_connection'] it is not pinned for` |
| tree: a new module reaches `launcher._LOOPBACK_OPENER` | **1** — named as that carrier |
| tree: `pyproject.toml` gains a runtime dependency | **1** — the dependency pin |
| instrument: carriers switched off | **5** — the census (gateway and openai_compat move) and the four carrier twins |
| instrument: re-export following switched off | **2** — the two re-export twins |
| instrument: annotations judged | **2** — the annotation control, and the census (`ai/ollama.py`'s `-> urllib.request.OpenerDirector` became a reach) |
| table: `check_output` misspelled | **1** — the table-exists check |
| table: a stale exemption (`os.system` "Windows only") | **1** — the table-exists check |
| instrument: the old grep swapped back in | 52 of 63 |

## What fell, and what held (QC-3)

- **FELL:** "the pinned set is unchanged" — true only under the reported list; five on `main` under the
  docstring's criterion. **FELL:** "spelling is the whole gap" — `ai/openai_compat.py` has no primitive in its
  text. **FELL:** "the docstring says six" — seven since ADR-0541 (stale by one before this ADR).
- **HELD:** the attack agent's five spellings are invisible to the grep (executed); every hit on `main` is a true
  site (each module read); the census is cheap (the whole module, 63 tests, ~5.7 s); pull request 738 composes
  — measured on its head twice (`f04dbe42`, then `8d37378b` after it moved mid-session), its tree adds exactly
  one site, `lodestar/mpp_bridge.py: {subprocess.Popen, subprocess.run}`, which its own new assertion pins too,
  and its new reader modules reach nothing.

## Consequences

- **The pinned set is a Law-1 record that moved from 7 to 12 by recording five reviewed local-only features.**
  The alternative — narrowing the docstring to the reported spellings — would leave a new module calling
  `webbrowser.open("https://…?" + data)`, `uvicorn.run(app, host="0.0.0.0")` or another module's private opener
  green. Which meaning the census carries is the operator's to rule on; this ADR records the measured one.
- **Pull request 738** (draft, LODESTAR 2.4) conflicts in `tests/ai/test_txlog_law1.py` only. Resolution,
  measured on a trial merge with its head `8d37378b` (`109 passed` across this file, `test_lodestar_pyz.py`
  and `test_lodestar_py310.py`, the 3.10 checks on 738's own archive): keep this ADR's census and add
  `"lodestar/mpp_bridge.py": frozenset({"subprocess.Popen", "subprocess.run"})` with its reason — the
  per-primitive pin 738's own new assertion already makes, now carried by the dict. `test_lodestar_pyz.py`
  auto-merges.
- A new runtime dependency now reddens this module until its transport entry points are reviewed — on purpose.

## Deliberately NOT done

- **No `src/` change.** No transport site changed; the census changed what it can see.
- **`tests/test_windowless_subprocess.py` was not converted here** (same blind spot, no current miss); the
  operator asked for it the same day, and ADR-0549 does it.
- **`net_guard`'s scope is not changed.** Found while measuring the runtime closure: an unbounded install today
  resolves fastapi 0.165.0, which requires `opentelemetry-api>=1.44.0` unconditionally (0.141.1, the
  known-good pin, does not); `net_guard.FORBIDDEN_RUNTIME_DISTRIBUTIONS` lists `opentelemetry-api`, but its check
  reads the DECLARED runtime dependencies only, so a transitive one passes. The API alone has no exporter and
  sends nothing; the policy gap is real. Reported to the operator, not fixed here.
- **The AUDIT-2026-09-23 campaign's open findings are untouched.**

## UNVERIFIED

- The two Windows-only primitives (`os.startfile`, `socket.fromshare`) are in the table from the std-lib's
  documented API; no Windows interpreter ran here.
- Third-party code past the entry points in the table, `ctypes`, `exec` of a string and C extensions are out of
  reach of any walk of this repository's Python source.
