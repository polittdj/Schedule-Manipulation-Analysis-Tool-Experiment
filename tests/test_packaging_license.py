"""The package's license metadata is a PEP 639 SPDX expression (ADR-0551; operator's request).

setuptools deprecated ``project.license`` as a TOML table and stops building it after 2027-02-18; it
warned on every wheel build. The license itself does not change: LICENSE reserves all rights and
says it is a placeholder until one is chosen, and ``LicenseRef-Proprietary`` is SPDX's form for a
license it does not list. Measured when this landed: the built wheel's METADATA carries
``License-Expression: LicenseRef-Proprietary`` and ``License-File: LICENSE``, with the same LICENSE
under ``dist-info/licenses/``; setuptools 77.0.1 builds it with no warning, and 76.1.0 refuses it.
"""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYPROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))


def test_the_license_is_an_spdx_expression_that_names_its_file() -> None:
    """Seen red on ``main``: ``project.license`` was the table ``{text = …}``. Pinned to the
    exact identifier on purpose — choosing a real license should change this line deliberately."""
    project = PYPROJECT["project"]
    assert project["license"] == "LicenseRef-Proprietary"
    assert project["license-files"] == ["LICENSE"]
    assert "All rights reserved" in (ROOT / "LICENSE").read_text(encoding="utf-8")
    # PEP 639: a license expression and a License :: classifier together are an error
    assert not [c for c in project.get("classifiers", []) if c.startswith("License ::")]


def test_the_build_backend_floor_is_one_that_reads_the_expression() -> None:
    """The floor is measured, not recalled: setuptools 76.1.0 refuses the string ("must be valid
    exactly by one definition"), 77.0.1 — the first 77 the index offers — builds it. Seen red on
    ``main`` (``setuptools>=68``)."""
    (setuptools,) = [r for r in PYPROJECT["build-system"]["requires"] if r.startswith("setuptools")]
    found = re.fullmatch(r"setuptools>=(\d+)\.(\d+)\.(\d+)", setuptools)
    assert found, setuptools
    assert tuple(int(part) for part in found.groups()) >= (77, 0, 1)
