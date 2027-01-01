# Handoff — 2027-01-01 (Job 3, pull request 1) (what Marco does with a request is one file both programs can call; the swap is next · ADR-0611 · v1.0.357 · Marco 3.1.2)

> **Next-session card:** Job 3 goes on: pull request 2, the swap, as `docs/STATE/job3/PLAN.md` says → model **Opus 5.6**, effort **high** or more. The operator approved that plan on 2027-01-01 with all five of its calls: build it as written. **The swap waits for the operator's PASS** on pictures and a test install before it is merged.
> Moving tasks by hand stays queued, as **Marco 3.2.0** (`docs/STATE/lodestar-2.4-build/wip/notes/session28/NEXT-LEAD-PROMPT.md`), until Job 3 is done: both change Marco.

> Written on `claude/gifted-meitner-jtpp1m`; the pull request is found by that branch. CI's result and the merge are read off the pull request, never off this file.

STATUS (current) — Highest ADR on disk **ADR-0611**. Version **1.0.357**. The standalone program is **Marco 3.1.2**. It stands on `main` @ `836cf021` (#799, merged 2027-01-01 00:20Z), whose CI run #2457 is green, all 25 jobs. QC-1 / QC-2 / QC-3 bind every session.

## What this did (ADR-0611 is the record)

- **`web/lodestar_desk.py`** decides what a request is answered with: pages, actions, exports, uploads, refusals. **`lodestar/server.py`** keeps the wire (socket, gates, size checks, headers, launch page, Quit). Nobody can see a difference.
- **Proof:** the released Marco 3.1.1 against the new one, 1,840 requests, none answered differently. The script is in `docs/STATE/job3/proof/`; use it again after any change that should not alter Marco.

## What the swap starts from (all measured)

- **The page needs `heartbeat.js`.** Without it a real POLARIS server stopped 6 s after Marco's page opened; with it, it stayed.
- **Marco's page runs under POLARIS's security headers** in Chromium with nothing blocked.
- **`no-store` does not stop an old marking.** With the browser's page cache on, as people have it, Back shows the page as it was left, Unclassified bar and all. A repaint when the page is shown again closes it (tried). Playwright switches that cache off: pass `ignore_default_args=["--disable-back-forward-cache"]` and go back with `history.back()`.
- **Today's POLARIS has the same hole on its ordinary pages** (`/help`, `/onepager`): LAW 1, older than Job 3, not repaired. The operator is asked whether the swap's repaint shall cover every page.

## Where things are now

- 154 POLARIS routes in nine files, `web/routes_<family>.py`; what several families share in `web/routekit.py`; `tests/web/route_families.tsv` says which route is whose; a test refuses a route that is not there.
- `python tools/route_move_proof.py --base origin/main --python <pinned> --python <floor>` compares every POLARIS page of two trees.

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
