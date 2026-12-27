# VERSION-PLAN — every place LODESTAR's and the package's version lives, what changes for 2.5.0, and what pins it (draft, 2026-12-18)

Tree: `/home/user/b738` @ 781091f. Each line was found by grep on that tree; "measured" lines were run by the drafter.

## A. LODESTAR's version — today "2.4.0"

**Measured:** `python3 -I lodestar/LODESTAR.pyz --version` (run from /tmp) printed `LODESTAR 2.4.0`. The record agrees
(R-80 (iii): "every archive, the head's too, says 'LODESTAR 2.4.0'", and "NO archive goes to the operator before it says
2.5.0").

| Where | Line | Today | 2.5.0 | Notes |
| --- | --- | --- | --- | --- |
| `src/schedule_forensics/web/lodestar_shell.py` | :34 | `VERSION = "2.4.0"` | `VERSION = "2.5.0"` | THE source. Read by `lodestar/__main__.py` :47 (console banner), :122 (argparse description), :132 (`--version`); `lodestar_shell.py` :256 (page footer), :397 (credit); `web/lodestar_launch.py` :32 / :190 (launch page's boot-version chip) |
| `lodestar/README.md` | :224 | "Version 2.4.0." | "Version 2.5.0." | lockstep test below |
| `lodestar/LODESTAR.pyz` | — | built from the above | rebuild: `python tools/lodestar/build_lodestar.py` (`--check` to verify) | the archive carries `lodestar_shell.py`; `tests/lodestar/test_lodestar_pyz.py` holds it byte-identical to `src/` |

**Tests that pin it:**
- `tests/lodestar/test_lodestar_pyz.py::test_the_readme_states_the_version_the_program_reports` (:1246-1252):
  `f"Version {VERSION}." in readme` — lockstep only (no literal); moves with both edits. Its RE-DERIVED comments get a
  2.5.0 line (house style: "RE-DERIVED <date> (ADR-0xxx; was 2.4.0): …").
- `tests/lodestar/test_lodestar_surface_uid.py` :669 `assert lodestar_shell.VERSION == "2.4.0"` and :671
  `assert "Version 2.4.0." in readme` — LITERALS: re-pin BY NAME to "2.5.0" with the RE-DERIVED comment (anti-weakening:
  the old value kept in the comment). :672 also forbids "2.2.2", "2.2.1", "2.2.0", "2.1.0" anywhere in the README — a
  STAGEF-007 / -008 compatibility sentence ("what 2.2.x and 2.4.0 do with a 2.5 export") must not spell any of those
  four numbers (write "2.2" / "2.1" as the README already does at :69-83).
- `tests/lodestar/test_lodestar_launch.py` :98 `assert "LODESTAR 2.4.0" in page` — LITERAL: re-pin to "LODESTAR 2.5.0".
- `tests/lodestar/test_lodestar_py310.py` :216-229: `proc.stdout.strip() == f"LODESTAR {VERSION}"` — lockstep, under
  Python 3.10 (CI `lodestar-py310`).
- Not a pin: `tests/reports/test_session_payload_schedule.py` :57 and `tests/reports/test_deck_fallback_schedule.py` :57
  `GEN = "LODESTAR 2.5.0"` are test-local program strings passed in (no change).

**Exports do not carry the version**: the server passes `NAME` ("LODESTAR") as the program string to every PPTX / PDF /
workbook export (`lodestar/server.py` :982-1009), so the bump moves no export byte (consistent with R-131: no export
carries a build identity).

**Prose that names LODESTAR versions (judge each; not pinned):** `lodestar/README.md` :69-83 ("LODESTAR 2.2 or 2.4", "2.4
records a slide in the same two formats…") and :175 ("measured … with LODESTAR 2.2 and 2.4") — STAGEF-007 / -008 owe
what 2.2.x / 2.4.0 do with a 2.5 export, MEASURED on the released archives (not drafted here); `docs/USER-GUIDE.md` :367
"**LODESTAR 2.4** (ADR-0555 …)"; `docs/DESIGN-SYSTEM.md` :251, :324 (historical "LODESTAR 2.4 added" — true as history).

## B. The package's version — today "1.0.320"

| Where | Line | Today | Change | Notes |
| --- | --- | --- | --- | --- |
| `pyproject.toml` | :23 | `version = "1.0.320"` | **{{PKG_VERSION}}** — recommended `1.0.321` | the version above every version `main` holds that day (A173-KICKOFF stage F); `main` is 1.0.320 (#760, 16368b22). Re-read `main`'s pyproject at the merge: if `main` moved, go above it |
| `installer/install-tier{1,2,3}.{sh,ps1,command}` (9 files) | e.g. tier1.ps1 :81-82, :139, :146, :524 | "v1.0.320", `schedule_forensics-1.0.320-py3-none-any.whl` + the embedded wheel | regenerate, never hand-edit: the wheel and nine installers rebuilt from the merged tree with `SF_MPXJ_REF=163d1942030851cae63bbf6cb50e8ed37795bb5a` (R-183, R-191: 9 of 9 pin 163d1942, 0 the graft) | needs `git fetch --depth 2` (not `--depth 1`) of 163d1942 in a shallow clone — the guard fires correctly on a depth-1 graft (R-191) |
| `src/schedule_forensics/__init__.py` | :15-21 | `importlib.metadata.version(...)` | none | runtime read |
| `src/schedule_forensics/web/chrome.py` | :38 | `_ASSET_VERSION = importlib.metadata.version(...)` | none | the static `?v=` cache key moves by itself |
| `docs/STATE/HANDOFF.md` | top section | "Version **1.0.320**" | the new version in the NEW top section | `tests/test_state_docs.py::test_handoff_top_section_pins_the_current_pyproject_version` (:110-137) |
| `docs/STATE/NEXT-SESSION-PROMPT.md` | :870-871 | "Highest ADR 0568. Version 1.0.320." | "Highest ADR {{0574 or the last stage-F ADR}}. Version {{PKG_VERSION}}." | `tests/audit/test_audit_20260923_doc.py::test_a0923_doc_014_next_session_prompt_version_and_pointers_are_the_trees` (:990-1031): EVERY "Highest ADR N. Version V." in that file must equal (max ADR on disk, pyproject version) — R-179 records it going red first on #760 |
| `docs/STATE/SESSION-LOG.md` | new entry | — | names the highest ADR | `tests/test_state_docs.py::test_session_log_references_latest_adr` |
| `src/schedule_forensics.egg-info/PKG-INFO` | :3 | 1.0.320 | none | NOT tracked (`git ls-files` empty) |

**Tests that read the package version:** `tests/installer/test_installers.py` :88-89 (the embedded wheel's version ==
pyproject's) and :834 (`{{WHEEL_VERSION}}` stamped in the macOS plist); `tests/test_state_docs.py` :110-137; the DOC-014
pin above.

## C. The ADR number (same pins)

`tests/test_state_docs.py`: the highest ADR on disk must appear in BOTH `HANDOFF.md` and `SESSION-LOG.md`
(`test_handoff_references_latest_adr`, `test_session_log_references_latest_adr`), numbers unique
(`test_adr_numbers_are_unique`), HANDOFF <= 64 KB with exactly one `# (prior)` heading. DOC-014 pins "Highest ADR N" in
NEXT-SESSION-PROMPT. With the six drafts the highest would be **ADR-0574** (0569-0574; 0558 / 0560 / 0561 / 0562 stay
reserved by open POLARIS PRs #748 / #751 / #752 / #753 — `test_adr_numbers_are_unique` would fail at THEIR merge if
reused).

## D. Order (STAGEF-017, ADR-0564)

versions (A + B) -> `build_lodestar.py` -> wheel + nine installers LAST, from a clean tree with `SF_MPXJ_REF` -> README /
USER-GUIDE / ADRs -> state docs (HANDOFF rotated, SESSION-LOG, LESSONS, NEXT-SESSION-PROMPT closing line) -> the gate in
chunks -> CI 12 / 12 on the head. The delivery's check: `py -3 LODESTAR.pyz` prints the 2.5.0 version line
(PLAN-APPROVED, Verification).
