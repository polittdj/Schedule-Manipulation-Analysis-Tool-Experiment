# Handoff — 2026-12-02 (the two guards an attack agent reported during LODESTAR 2.4: the Law-1 transport census reads NAMES and finds twelve transport sites where the grep pinned seven — ADR-0547; LODESTAR's Python 3.10 floor is executed in CI on Linux, Windows and macOS — ADR-0548; the windowless-subprocess guard reads names — ADR-0549; tests and CI only · highest ADR-0549 · **v1.0.301**)

> **A guard-hardening session, outside the AUDIT-2026-09-23 campaign.** Branch `claude/amazing-cori-snuepf` from
> `main` @ `78685917` (#737). The campaign's open disclosures (A0923-CPM-048 / 049 / 050 / 051, A0923-CPM-040's
> demo instance, A0923-IMP-005 and A0923-DOC-003 strict-xfail) are carried UNCHANGED in the archived 2026-10-01
> handoff and `docs/STATE/AUDIT-2026-09-23.md`; this session touched none.

STATUS (current) — a **draft pull request on `claude/amazing-cori-snuepf`** (find it by the branch name); the
OPERATOR merges. It changes tests, CI and these documents only: `tests/ast_reach.py` (NEW, the resolver both
guards share), `tests/ai/test_txlog_law1.py` (the census), `tests/lodestar/test_lodestar_pyz.py`,
`tests/lodestar/test_lodestar_py310.py` (NEW), `.github/workflows/ci.yml` (a `lodestar-py310` job, in `check`'s
`needs`). No `src/` change: version **1.0.301**, LODESTAR **2.2.1**, no archive re-pack, no installer rebuild.
Highest ADR on disk **0549**. Whether any of this is on `main` is read off `main`'s TREE, never off this sentence.
QC-1 / QC-2 / QC-3 bind every session.

**Recorded from the session before (read through the API this session):** #737 squash-merged as `78685917` at
2026-12-01 18:58:02Z, its tree `164fd2da` identical to its head `73e85d77` (whose check suite was green); `main`'s
own runs **#2062** (46691343237, `aaea250e`) and **#2064** (46720873372, `78685917`) both concluded **success**.

## What this pull request did (operator task 2026-12-02: tighten the two guards pull request 738's attack agent reported)

- **ADR-0547 — the transport census reads names.** The grep (`TRANSPORT_TOKENS`) named 2 of 39 spellings that
  reach a primitive in a scratch tree — 0 of the attack agent's five (`from subprocess import run`, `os.system`,
  `os.popen`, `os.execv`, `import urllib.request as u; u.urlopen`): the report CONFIRMED. `tests/ast_reach.py`
  resolves imports, aliases, `getattr`, `import_module` / `__import__` (a computed name is reported, never
  dropped); the census follows re-exports and **carriers** (another module's private machinery). The pin is now
  `{module: its exact primitives}` — **twelve modules on the same tree**: the seven, plus five reviewed local-only
  features no token matched — `web/app.py` (uvicorn), `web/offload.py` (a process pool), `lodestar/server.py`
  (its std-lib server), `lodestar/__main__.py` (the browser) and **`ai/openai_compat.py`, which reaches the
  socket through `ollama._urllib_header_opener` with no primitive in its own text**.
- **ADR-0548 — LODESTAR on a real Python 3.10.** `tests/lodestar/test_lodestar_py310.py` (10): the interpreter
  is a 3.10; `--version`; every member imported under `-I -S`; every std-lib name any member reaches asked of the
  3.10 itself (no hand-typed 3.11+ list); the import scan against 3.10's std-lib; the end-to-end job. The import
  scan now reads dynamic imports. CI job `lodestar on Python 3.10 (<os>)` — Linux, Windows and macOS: 3.10 from
  `setup-python`'s `python-path`, the whole module, a skip is a FAILURE.

- **Added at the operator's word, same day (two of the three tasks this session had queued):** the 3.10 job became a
  matrix over **Linux, Windows and macOS** (ADR-0548's addendum) — macOS GREEN on its first run (`macos-26-arm64`;
  `setup-python` serves **3.10.11** there, python.org's last 3.10 with installers: `10 passed`); Windows' first run
  died in `actions/checkout`, **"Filename too long"** — three ADR file names pass Windows' 260-character limit, so no
  Windows job could ever have checked this repository out; `installer-smoke.yml`'s fix (`core.longpaths` in the
  SYSTEM gitconfig) is reused. A cp1252-console decode in the end-to-end helper was found and fixed red-first
  before Windows ran. And **ADR-0549**: `tests/test_windowless_subprocess.py` resolves names through
  `tests/ast_reach.py` and judges its whole class — the old guard named 0 of 10 unsafe spellings, the new one 10.
  The third task (`net_guard`'s transitive gap) is NOT in this pull request — see "For the operator".

## Measured (pristine tree first; the tables and red-first matrices are the ADRs')

| | before | after |
| --- | --- | --- |
| census, spellings named (39 in a scratch tree) | 2 | 39 · 10 controls named by none |
| census, transport sites on `main` | 7 (set) | **12** (per primitive) |
| archive 2.2.1 on CPython 3.10.20 | never run | `--version` · 33 of 33 modules · 137 names · end-to-end 1.03 s — all pass |
| CI price of the job (run history) | — | critical path `test (3.11)` 86.5 min; a small job 21 s: **no wall-clock added**; public repo |

**The gate.** Statics green; the three changed test modules **63 + 36 + 10 passed**; the whole suite: see the
session log's entry (it says what was run and what was not). Pull request 738 composes: trial merge with its head
`8d37378b` (it moved mid-session) — **one conflict**, in `tests/ai/test_txlog_law1.py`; **109 passed** across the
three modules on the merged tree, the 3.10 checks on 738's own archive.

## QC-3 — what the plan assumed, and what fell

FELL: "the pinned set is unchanged" (true under the reported list — 7 = 7 — false under the docstring's own
criterion) · "spelling is the whole gap" (`openai_compat`) · a naive 3.10 name check (it flagged
`getattr(sys, "_stdlib_dir", None)` — a deliberate fallback, carried through an assignment — and `winreg`) · the
behaviour twin as first written (it accepted ANY failure; a 3.11 posing as 3.10 "passed" it on Ubuntu's broken
`distutils-precedence.pth` stderr) · "run the 3.10 tests with `-k`" · my own "no 3.10" probe (`uv`'s shim was on
the PATH) · the census docstring's "six" (seven since ADR-0541). HELD: the attack agent's five are invisible to the
grep · every one of the twelve is a true site (each read) · the archive runs on 3.10 today · 738 composes · no other
branch claims 0547/0548.

## For the operator — yours to rule on

1. **What the census means.** It now pins 12 (the docstring's own "can reach a socket or spawn a process"). The
   alternative is narrowing it to the reported spellings (7) — which leaves `webbrowser.open`, a `0.0.0.0` server,
   a process pool, `uvicorn.run` and another module's private opener green in a NEW module.
2. **Python 3.10 reached end of life on 2026-10-01** (final release 3.10.22, source-only; the last with installers
   is 3.10.11). The README's promise is now PROVED in CI; keep it, or raise it to 3.11 (the package's own floor).
3. **Observed, not fixed (Law 1, out of scope):** an unbounded install today resolves fastapi 0.165.0, which
   requires `opentelemetry-api` unconditionally (0.141.1, the known-good pin, does not); `net_guard` lists that
   distribution as forbidden but checks DECLARED dependencies only. The API alone sends nothing; the policy gap is
   real.
4. **Carried, unchanged:** ADR-0545's F1–F6, the header price, R3, D8; ADR-0546's "byte for byte" wording.

## For pull request 738 (in flight, draft)

Resolve `tests/ai/test_txlog_law1.py` to this pull request's census and add
`"lodestar/mpp_bridge.py": frozenset({"subprocess.Popen", "subprocess.run"})` with its reason;
`test_lodestar_pyz.py` auto-merges. Its draft 3.10 replay reads the same variable (`LODESTAR_PYTHON310`) but sits
in another module, so it SKIPS in CI unless it moves into `test_lodestar_py310.py` or the job runs its file. 738
will also need ADR numbers above 0548.

## Open · UNVERIFIED · deferred

- **UNVERIFIED:** `setup-python` serving 3.10 on `ubuntu-latest` after its end of life (this pull request's own run
  is the first measurement) · Windows- / macOS-only names and paths on a 3.10 (the matrix's first Windows and macOS runs decide) · LODESTAR's Compare, PDF, Excel and
  restore paths on 3.10 beyond names and imports · the two Windows-only primitives in the census table (from the
  documented API).
- **Counted, not changed:** `tests/test_windowless_subprocess.py` (ADR-0149) has the census's old blind spot; it
  sees all 12 spawns on `main` today. `ctypes` (three modules) is beyond any walk of source.
- **Moved, still open:** A0923-TST-004's counts go from 8 and 6 to 9 and 7 (the new job); the strict xfail holds.
- **Carried unchanged:** ADR-0545's open items 1–17; ADR-0543's ruling; ADR-0544's deferred list; the campaign.

## Traps this session paid for, by name

- **A "no interpreter" run that had one.** `uv python install` put `python3.10` on the PATH; prove the skip on a
  PATH without it.
- **A twin that accepted any failure.** Pin a twin to the mutation's own fingerprint (`RemoteDisconnected`), never
  to "something raised".
- **A guarded fallback carried by an assignment.** `x = getattr(m, "n", None)` makes every later `x` look like
  `m.n` to a resolver; guarded BINDINGS must not be recorded either.
- **The case held and the class did not.** "The pinned set is unchanged" was true of the reported list; count the
  class the docstring names before believing the case.
- **The in-flight pull request moved under the compose check** (`f04dbe42` → `8d37378b`): re-measure before
  writing the recipe down.

## Next

1. Steward this pull request to green on its FINAL head; read the new job's log first (its `setup-python` 3.10
   step is the end-of-life measurement). The OPERATOR merges.
2. After it merges: record its squash SHA, the tree comparison and `main`'s run, in the next work commit.
3. The audit campaign is where the kickoff prompt's resume line says (default next lane: WP-MET); untouched here.
# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
