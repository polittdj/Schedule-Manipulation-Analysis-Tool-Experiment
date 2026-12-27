"""DCMA-12 may not say PASS of a test in which nothing moved (ADR-0585).

The check delays one critical activity by 100 days and asks whether the project finish follows. It
rewrote the activity's stored duration to do it, and the engine reads neither a started activity
nor a resource-driven one from that field alone: on ten of the thirty schedules the operator ran
through Fuse the delayed activity did not move, the project did not move, and "both moved by the
same amount" — zero — was reported as PASS.
"""

from __future__ import annotations

import pytest
from tests.parity.test_fuse_invalid_dates_oracle import _LTF, _SCORED, _fixture, pytestmark

from schedule_forensics.engine import cpm
from schedule_forensics.engine.metrics import CheckStatus, compute_dcma14, dcma14

__all__ = ["pytestmark"]

_FIXTURES = sorted({*_SCORED.values(), "golden/evm/EVM2.mspdi.xml"})


@pytest.mark.parametrize("rel", _FIXTURES)
def test_the_delay_reaches_the_activity_it_was_given_to(
    rel: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    sch = _fixture(rel)
    base = cpm.compute_cpm(sch)
    solved: list[cpm.CPMResult] = []

    def spy(*args: object, **kwargs: object) -> cpm.CPMResult:
        solved.append(cpm.compute_cpm(*args, **kwargs))  # type: ignore[arg-type]
        return solved[-1]

    monkeypatch.setattr(dcma14, "compute_cpm", spy)
    result = dcma14._critical_path_test(sch, base)
    assert result.status is not CheckStatus.NOT_APPLICABLE
    moved = {
        uid
        for uid, t in solved[-1].timings.items()
        if t.early_finish > base.timings[uid].early_finish
    }
    assert moved, f"{rel}: {result.status.name}, and nothing in the network moved"


def test_large_test_files_critical_path_is_broken_and_the_check_says_so() -> None:
    """It read PASS on 0 = 0. 100 days on critical UID 5263 leaves the project finish where it is,
    which is what a broken path is. Fuse prints x in two of its four reports of this file and a
    tick in the other two, so the verdict is the engine's own, not a transcription."""
    r = compute_dcma14(_fixture(_LTF), acumen_parity=True)["DCMA12"]
    assert (r.status, r.offender_uids) == (CheckStatus.FAIL, (5263,))
