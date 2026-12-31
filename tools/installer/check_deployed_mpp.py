"""Installer smoke (ADR-0550): does the DEPLOYED tool find and use the converter the installer put
beside its venv, and leave nothing of a refused schedule in the system temp folder?

Run with the deployed venv's own python, isolated (``-I``), after a one-file install:

    <root>/venv/{Scripts,bin}/python -I tools/installer/check_deployed_mpp.py <a reference .mpp>

with ``SF_INSTALL_ROOT`` naming ``<root>``. The discovery check is unconditional — it is the one a
wrong layout rule would break, and with it every native ``.mpp`` import on the operator's machine.
The conversion check needs Java 17+ (the converter's bytecode); a runner whose default Java is
older says so as a warning instead of failing for its own reason.
"""

from __future__ import annotations

import glob
import os
import re
import subprocess  # nosec B404  # `java -version` only, a fixed argv
import sys
import tempfile
from pathlib import Path

from schedule_forensics.importers import mpp_mpxj
from schedule_forensics.model.source_values import ImporterError


def _java_major(java: str) -> int:
    shown = subprocess.run(  # nosec B603  # a fixed argv against the runner's own java
        [java, "-version"],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        errors="replace",
        timeout=60,
        check=False,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    ).stderr
    found = re.search(r'version "(\d+)(?:\.(\d+))?', shown)
    if not found:
        return 0
    major = int(found.group(1))
    return int(found.group(2) or 0) if major == 1 else major  # "1.8.0" is Java 8


def main() -> int:
    root = Path(os.environ["SF_INSTALL_ROOT"]).resolve()
    reference = Path(sys.argv[1]).resolve()
    os.environ.pop("SF_MPXJ_HOME", None)
    want = root / "tools" / "mpxj"

    home = mpp_mpxj._mpxj_home()
    cap = mpp_mpxj.probe_mpp_capability()
    print(f"deployed module: {mpp_mpxj.__file__}\nconverter found: {home}")
    if home.resolve() != want or cap.mpxj_home.resolve() != want:
        print(f"::error::the deployed tool looks for its converter at {home}, not at {want}")
        return 1
    # the no-Java reason may end by naming a relative setting it passed over (ADR-0556)
    if not cap.available and not cap.reason.startswith(mpp_mpxj._NO_JAVA_REASON):
        print(f"::error::the deployed tool refuses its own converter: {cap.reason}")
        return 1
    if not cap.available or cap.java is None:
        print("::warning::no Java here — discovery checked, conversion not run")
        return 0
    major = _java_major(cap.java)
    if major < 17:
        print(f"::warning::the Java found ({cap.java}) is {major}; conversion not run")
        return 0

    schedule = mpp_mpxj.parse_mpp(reference)
    print(f"converted {reference.name}: {len(schedule.tasks)} tasks (Java {major})")
    temp = tempfile.gettempdir()  # the JVM's own default (TEMP on Windows, /tmp on Linux)
    before = set(glob.glob(os.path.join(temp, "mpxj*.dat")))
    with tempfile.TemporaryDirectory(prefix="sf-check-") as scratch:  # this check leaves no copy
        truncated = Path(scratch) / "truncated.mpp"
        truncated.write_bytes(reference.read_bytes()[: reference.stat().st_size // 3])
        try:
            mpp_mpxj.parse_mpp(truncated)
        except ImporterError as exc:
            print(f"refused as expected: {str(exc)[:120]}")
        else:
            print("::error::a truncated .mpp was read")
            return 1
    left = sorted(set(glob.glob(os.path.join(temp, "mpxj*.dat"))) - before)
    if left:
        print(f"::error::MPXJ left a copy of the refused schedule in {temp}: {left}")
        return 1
    print(f"no MPXJ working copy left in {temp}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
