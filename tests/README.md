# tests/

Test suite for the schedule-forensics tool. Built test-first (TDD) across Phase 2
milestones; see `docs/PLAN/RTM.md` for the requirement → test mapping.

## Hard rule — fixtures are synthetic; a real schedule never enters the repo (CUI)

Every schedule-format file under `tests/fixtures/` MUST be **synthetic /
hand-authored** with no real NASA or CUI content. `.gitignore` blocks all
schedule formats repo-wide and re-allows them *only* under `tests/fixtures/`.

The **reference intake IS committed**, under `00_REFERENCE_INTAKE/` (ADR-0151 /
ADR-0152): the build/reference inputs — `Large_Test_File.mpp`, the SSI and
Acumen exports, the NASA `.aft` metric library, the golden inputs — are
**not CUI** (operator-confirmed) and were uploaded through the GitHub web UI;
`docs/INTAKE-MANIFEST.md` inventories them. A **real production schedule** (CUI)
is never copied into the repo, by any route — per LAW 1, and the pre-commit
guard blocks a new or modified one outside `tests/fixtures/` and
`src/schedule_forensics/web/examples/` (CLAUDE.md, Law 1).

## Planned structure (filled during Phase 2)

- `tests/fixtures/` — synthetic schedules + expected-value tables.
- `tests/unit/` — engine units (CPM, float, driving slack, metrics).
- `tests/parity/` — parity suite vs. Acumen Fuse v8.11.0 and SSI golden numbers.
- `tests/guards/` — CUI/egress guard tests (e.g. fail if a forbidden network
  client library is importable).
