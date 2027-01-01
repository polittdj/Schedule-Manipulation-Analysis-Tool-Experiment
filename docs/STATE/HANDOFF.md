# Handoff — 2026-12-31 (after the split) (two gaps in the LAW 1 tests are closed; Job 3 is next · ADR-0610 · v1.0.356)

> **Next-session card:** Job 3, Marco in the One-Pager's place inside POLARIS while it stays a program of its own → model **Opus 5.6**, effort **extra high**, in **PLAN MODE** first: the operator asked for its own plan and approves it before anything changes.
> Moving tasks by hand stays queued, as **Marco 3.2.0** (`docs/STATE/lodestar-2.4-build/wip/notes/session28/NEXT-LEAD-PROMPT.md`); do not run it beside Job 3: both change Marco.

> Written on `claude/youthful-planck-jyeddw`; the pull request is found by that branch. CI's result and the merge are read off the pull request, never off this file.

STATUS (current) — Highest ADR on disk **ADR-0610**. Version **1.0.356** (this pull request ships nothing). The standalone program is **Marco 3.1.1**. It stands on `main` @ `93401345` (#798, merged 2026-12-31 21:13Z), whose own runs were in progress when this was written (CI #2455, java-lookup-windows #15, installer-smoke #1078). QC-1 / QC-2 / QC-3 bind every session.

## What this did (ADR-0610 is the record)

- **`create_app()`'s two first checks are held more tightly** (the redacting log handler, the refusal to build with a library that can send data): their order, with a session given and without, and before anything is built. That they are there at all was tested already.
- **What `src/` imports is tested:** `fastapi`, `jinja2`, `pydantic`, `uvicorn`, the optional `psutil`, and nothing else from outside. The egress guard reads only what is declared.

## Where things are now (the split, ADR-0599 to ADR-0609)

- 154 routes in nine files, `web/routes_<family>.py`; what several families share in `web/routekit.py`; `tests/web/route_families.tsv` says which route is whose. `app.py` keeps the server and six routes (closing, heartbeat, whoami, system, shutdown, healthz).
- A new route goes into its family's file and into that table; a test refuses one that is not there.
- `python tools/route_move_proof.py --base origin/main --python <pinned> --python <floor>` compares every page of two trees: use it for any change that should not alter a page.

## What Job 3 starts from

- `web/routes_onepager.py` is the one file to replace. Marco's own front end is `src/schedule_forensics/lodestar/` and `web/lodestar_shell.py`.
- Both programs must then show one CUI marking (LAW 1).

## NOT done — and where each is recorded

- The egress guard does not walk the libraries our libraries bring with them (`pyproject.toml`, at the FastAPI ceiling; ADR-0563); the census of transport primitives misses some doors of the standard library (ADR-0610 names three).
- ADR-0564's decision 10 (the installers as release assets instead of in git) is overdue: each rebuild leaves about 8 MB in the repository for good.
- `Marco.bat` and `packaging/*.bat` start Python by its bare name (ADR-0561's limits).
- What the archive's section "2026-12-30 (Job 1)" lists under "NOT done" stands: the two questions before Marco's kit goes to others, Marco's UTF-16 files and .exe.

---

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
