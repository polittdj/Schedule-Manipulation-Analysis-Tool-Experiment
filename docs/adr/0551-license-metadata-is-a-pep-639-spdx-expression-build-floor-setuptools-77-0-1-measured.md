# ADR-0551 — The package's license metadata is a PEP 639 SPDX expression (`LicenseRef-Proprietary` + `license-files`), not the TOML table setuptools deprecated; the build floor rises to setuptools 77.0.1, the lowest MEASURED to build it

**Status:** Accepted · **Date:** 2026-12-02 · **Requested by:** the operator, mid-session (2026-12-02), from a
task this session had queued · **Ships with:** ADR-0550 in the same pull request, v1.0.304 (1.0.302 until #740 took 1.0.303)

## Context

Every wheel build printed, twice, a setuptools deprecation (setuptools 84.2.1, observed 2026-12-02): "`project.license`
as a TOML table is deprecated … By 2027-Feb-18, you need to update your project and remove deprecated calls or
your builds will no longer be supported." The value was `license = { text = "Proprietary — see LICENSE
(placeholder)" }`. LICENSE (1,053 bytes) says it is a placeholder until a license is chosen, that all rights are
reserved and that no rights are granted. The build backend floor was `setuptools>=68`.

Before the change, the built wheel's METADATA (version 2.4) carried `License: Proprietary — see LICENSE
(placeholder)` and `License-File: LICENSE`, with LICENSE at `dist-info/licenses/LICENSE`. No code reads the
license metadata at run time, no test or tool read it, and there is no `License ::` classifier (PEP 639 makes one
an error beside an expression).

## Decision

- `license = "LicenseRef-Proprietary"` — SPDX's form for a license it does not list — and
  `license-files = ["LICENSE"]`. The SAME license: all rights reserved, its text and its placeholder status in
  the file that ships beside it. Choosing a real license changes this line deliberately; the test pins it.
- `[build-system] requires = ["setuptools>=77.0.1", "wheel"]`. Measured, not recalled: in fresh venvs building
  this tree without isolation, **setuptools 77.0.1 builds it (exit 0, no deprecation line)** and **76.1.0 refuses
  it** ("`project.license` must be valid exactly by one definition", exit 1). 77.0.1 is the first 77 the package
  index offers (77.0.0 and 77.0.2 are not listed).

## Verification

- After: the wheel built under 84.2.1 (isolated) and under 77.0.1 both carry `License-Expression:
  LicenseRef-Proprietary` and `License-File: LICENSE`, the same 1,053-byte LICENSE at `dist-info/licenses/`,
  and no `License:` field; the build log has zero deprecation lines. A tier-1 install from the rebuilt installer
  reports `License-Expression: LicenseRef-Proprietary` through `importlib.metadata`.
- `tests/test_packaging_license.py` (2 tests): red on `main` (the table; `setuptools>=68`), green here.
- `tests/test_dependency_bounds.py` unchanged and green: the build-system requirement is outside the bounds it
  polices (setuptools as a DEV tool stays `>=83.0.0` there, and `constraints/known-good.txt` pins 83.0.0, both
  above the new floor).

## Deliberately NOT done

- No license was chosen or changed — that is the operator's decision; LICENSE is untouched.
- The `Private :: Do Not Upload` classifier stays (it is what keeps the package off a public index).

## Consequences

- Wheel builds keep working past 2027-02-18, and print no deprecation.
- A build backend older than setuptools 77.0.1 can no longer build the package (none of this repository's
  paths uses one: isolated builds take the newest, and the dev floor is 83.0.0).
