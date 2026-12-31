"""What every LODESTAR test starts from: a native ``.mpp`` bridge of its own (B7, contract G33).

Quit calls ``mpp_bridge.stop()`` in the server's own process (G47), and ``stop()`` leaves the
bridge stopping for good — ``_STOPPED`` is never cleared, by design: no conversion may start once
LODESTAR is stopping. So an in-process ``/quit`` in one test made every LATER test's conversion in
the same pytest process answer "LODESTAR is stopping" (seen red:
``test_lodestar_server.py::test_a_quit_in_this_process_does_not_stop_a_later_tests_conversion``).
The bridge's own ``machine`` fixture resets its part of this for the tests that use it; this
fixture does it for EVERY test under ``tests/lodestar``, before the test and back after it.
"""

from __future__ import annotations

import threading

import pytest

from schedule_forensics.lodestar import mpp_bridge


@pytest.fixture(autouse=True)
def _a_bridge_of_its_own(monkeypatch: pytest.MonkeyPatch) -> None:
    """A fresh stop flag, table of live conversions, memory of folders left behind, lock and memory
    of the ``PATH`` that was written — the bridge's whole state — for this test alone; the process's
    own come back afterwards."""
    monkeypatch.setattr(mpp_bridge, "_STOPPED", threading.Event())
    monkeypatch.setattr(mpp_bridge, "_LIVE", {})
    monkeypatch.setattr(mpp_bridge, "_LEFT", {})
    monkeypatch.setattr(mpp_bridge, "_CONVERTING", threading.Lock())
    monkeypatch.setattr(mpp_bridge, "_path_written", None)
