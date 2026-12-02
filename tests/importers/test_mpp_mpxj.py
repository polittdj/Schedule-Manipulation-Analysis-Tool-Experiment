"""MPXJ native-.mpp wrapper tests.

Real-.mpp conversions run only where the (gitignored, non-CUI) sample files and a
JVM are present — they skip in CI. The wrapper's orchestration and every error path
are covered without a JVM by faking the subprocess, so CI exercises the logic.
"""

from __future__ import annotations

import shutil
import types
from pathlib import Path

import pytest

from schedule_forensics.importers import ImporterError, mpp_mpxj, parse_mpp

REPO = Path(__file__).resolve().parents[2]
MPP_DIR = REPO / "00_REFERENCE_INTAKE" / "mpp"
PROJECT2 = MPP_DIR / "Project2.mpp"
PROJECT5 = MPP_DIR / "Project5.mpp"

needs_java = pytest.mark.skipif(
    shutil.which("java") is None,
    reason="Java runtime not available in this environment",
)

_MINIMAL_MSPDI = (
    '<Project xmlns="http://schemas.microsoft.com/project">'
    "<StartDate>2025-01-06T08:00:00</StartDate>"
    "<Tasks><Task><UID>1</UID><Name>Solo</Name><Duration>PT8H0M0S</Duration></Task></Tasks>"
    "</Project>"
)


#: A stand-in ``java`` for the lookup to find: a real 0755 file in a folder only this test run can
#: change. Since ADR-0550's amendment (C5) the probe JUDGES the Java it finds (and never runs it
#: here), so a bare ``/usr/bin/java`` would make the outcome depend on the machine that runs it.
_STANDIN: list[str] = []


@pytest.fixture(autouse=True, scope="module")
def _standin_java(tmp_path_factory: pytest.TempPathFactory) -> None:
    folder = tmp_path_factory.mktemp("standin-jre") / "bin"
    folder.mkdir(mode=0o755)
    java = folder / "java"
    java.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    java.chmod(0o755)
    _STANDIN[:] = [str(java)]


def _java() -> str:
    """The stand-in's path (what the faked lookup returns)."""
    return _STANDIN[0]


@pytest.fixture(autouse=True)
def _no_host_java_pins(monkeypatch: pytest.MonkeyPatch) -> None:
    """The host's own Java pins never decide a test here. ``_find_java`` reads ``SF_JAVA`` and
    ``JAVA_HOME`` BEFORE ``PATH``, so a runner's ``JAVA_HOME`` (CI sets one) bypassed every faked
    ``PATH`` below — and, since ADR-0550's amendment judges the Java it finds, the runner's JDK
    decided the test (measured on CI: its ``temurin-25`` ``bin/java`` is ``-rwxrwxrwx``, refused).
    A test that wants a pin sets its own after this runs."""
    monkeypatch.delenv("SF_JAVA", raising=False)
    monkeypatch.delenv("JAVA_HOME", raising=False)


def _fake_java(_name: str) -> str:
    return _java()  # pretend a JVM is on PATH (subprocess is also faked)


def _writer_run(mspdi_text: str):
    """A fake ``subprocess.run`` that writes ``mspdi_text`` to the output argv slot."""

    def _run(cmd, *_args, **_kwargs):
        Path(cmd[-1]).write_text(mspdi_text, encoding="utf-8")  # the output is the last argv
        return types.SimpleNamespace(returncode=0, stderr="")

    return _run


# --- real-file integration (skipped without the sample .mpp + a JVM) --------------


@needs_java
@pytest.mark.parametrize(
    ("path", "name"),
    [
        pytest.param(
            PROJECT2,
            "Project2.mpp",
            marks=pytest.mark.skipif(
                not PROJECT2.is_file(),
                reason="Project2.mpp not present (git-ignored CUI intake)",
            ),
        ),
        pytest.param(
            PROJECT5,
            "Project5.mpp",
            marks=pytest.mark.skipif(
                not PROJECT5.is_file(),
                reason="Project5.mpp not present (git-ignored CUI intake)",
            ),
        ),
    ],
)
def test_parse_real_mpp(path: Path, name: str) -> None:
    s = parse_mpp(path)
    assert s.source_file == name
    assert s.name == "Commercial Construction"
    # 145 rows = the UID-0 project summary + 144 activities (UID 2..145); UID 1 absent.
    assert set(s.tasks_by_id) == {0} | set(range(2, 146))
    activities = [t for t in s.tasks if t.unique_id != 0]
    assert len(activities) == 144


UPDATED3 = PROJECT2.parent / "Hard_File_updated3.mpp"


@needs_java
@pytest.mark.skipif(not UPDATED3.is_file(), reason="Hard_File_updated3.mpp not present")
def test_the_converter_writes_the_timephased_data_a_leveling_split_lives_in() -> None:
    """ADR-0491 (R-60): the vendored converter writes the MSPDI ``TimephasedData``
    (``MSPDIWriter.setWriteTimephasedData``), so a resource-leveling split — recorded only there
    — reaches the model. The intake save (Revision 5) books UID 403's Customer Service Lead as
    two pieces, 10-19 15:00 → 10-21 12:00 and 10-28 13:00 → 10-30 15:00, seven days apart; a
    converter that omits the series (the default) yields no pieces at all."""
    import datetime as dt

    (booking,) = parse_mpp(UPDATED3).task_by_id(403).resource_assignments
    assert len(booking.work_pieces) == 2
    first, second = booking.work_pieces
    assert (first.start, first.finish) == (
        dt.datetime(2026, 10, 19, 15, 0),
        dt.datetime(2026, 10, 21, 12, 0),
    )
    assert (second.start, second.finish) == (
        dt.datetime(2026, 10, 28, 13, 0),
        dt.datetime(2026, 10, 30, 15, 0),
    )
    assert first.work_minutes + second.work_minutes == booking.work_minutes == 1920


# --- error paths (no JVM needed) --------------------------------------------------


def test_nonexistent_file_raises() -> None:
    with pytest.raises(ImporterError, match=r"cannot read \.mpp"):
        parse_mpp("/no/such/file.mpp")


def test_missing_mpxj_runner_raises(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    sample = tmp_path / "x.mpp"
    sample.write_bytes(b"dummy")
    monkeypatch.setenv("SF_MPXJ_HOME", str(tmp_path))  # no classes/ here
    with pytest.raises(ImporterError, match="MPXJ runner not found"):
        parse_mpp(sample)


def _no_java_anywhere(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Blind every Java-discovery channel (the test host may genuinely have a JDK)."""
    monkeypatch.delenv("SF_JAVA", raising=False)
    monkeypatch.delenv("JAVA_HOME", raising=False)
    monkeypatch.delenv("LOCALAPPDATA", raising=False)
    monkeypatch.setattr(mpp_mpxj.shutil, "which", lambda _name: None)
    monkeypatch.setattr(mpp_mpxj, "_WINDOWS_JAVA_ROOTS", ())
    monkeypatch.setattr(mpp_mpxj, "_POSIX_JAVA_GLOBS", ())
    monkeypatch.setattr(mpp_mpxj, "_portable_jre_dir", lambda: tmp_path / "no-jre-here")


def test_java_not_found_raises_with_install_help(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    sample = tmp_path / "x.mpp"
    sample.write_bytes(b"dummy")
    _no_java_anywhere(monkeypatch, tmp_path)
    with pytest.raises(ImporterError, match="Java runtime not found") as exc:
        parse_mpp(sample)
    # the message tells the user exactly how to fix it
    assert "winget" in str(exc.value) and "JAVA_HOME" in str(exc.value)


def test_find_java_prefers_sf_java_then_java_home(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _no_java_anywhere(monkeypatch, tmp_path)
    jdk_bin = tmp_path / "jdk" / "bin"
    jdk_bin.mkdir(parents=True)
    java_home_java = jdk_bin / "java"
    java_home_java.write_text("")
    monkeypatch.setenv("JAVA_HOME", str(tmp_path / "jdk"))
    assert mpp_mpxj._find_java() == str(java_home_java)
    # an explicit SF_JAVA outranks JAVA_HOME
    pinned = tmp_path / "pinned-java"
    pinned.write_text("")
    monkeypatch.setenv("SF_JAVA", str(pinned))
    assert mpp_mpxj._find_java() == str(pinned)


def test_find_java_scans_windows_roots_and_picks_newest(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Windows installers often do NOT update PATH; the importer must still find the JVM.
    _no_java_anywhere(monkeypatch, tmp_path)
    for version in ("jdk-9.0.4", "jdk-21.0.4+7", "jdk-17.0.2"):
        exe = tmp_path / version / "bin" / "java.exe"
        exe.parent.mkdir(parents=True)
        exe.write_text("")
    monkeypatch.setattr(mpp_mpxj, "_WINDOWS_JAVA_ROOTS", (tmp_path,))
    found = mpp_mpxj._find_java()
    # numeric version ordering: 21 beats 17 beats 9 (lexicographic would pick jdk-9)
    assert found is not None and "jdk-21.0.4+7" in found


def test_find_java_uses_a_portable_jre_dropped_into_tools_jre(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # No-admin machines: extracting a JRE zip into tools/jre must be enough — no env vars.
    _no_java_anywhere(monkeypatch, tmp_path)
    jre = tmp_path / "jre"
    nested = jre / "jdk-21.0.11+10-jre" / "bin" / "java.exe"  # the zip's own top folder kept
    nested.parent.mkdir(parents=True)
    nested.write_text("")
    monkeypatch.setattr(mpp_mpxj, "_portable_jre_dir", lambda: jre)
    assert mpp_mpxj._find_java() == str(nested)
    # a flat extraction (bin/ directly under tools/jre) is also found on its own
    flat = jre / "bin" / "java.exe"
    flat.parent.mkdir(parents=True)
    flat.write_text("")
    found = mpp_mpxj._find_java()
    assert found in (str(nested), str(flat))  # both layouts discoverable; versioned dir wins
    assert found == str(nested)


def test_conversion_failure_raises(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    sample = tmp_path / "x.mpp"
    sample.write_bytes(b"dummy")
    monkeypatch.setattr(mpp_mpxj.shutil, "which", _fake_java)

    def _run(cmd, *_a, **_k):
        return types.SimpleNamespace(returncode=2, stderr="MPXJ could not recognize the file")

    monkeypatch.setattr(mpp_mpxj.subprocess, "run", _run)
    with pytest.raises(ImporterError, match="exit 2"):
        parse_mpp(sample)


def test_no_output_raises(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    sample = tmp_path / "x.mpp"
    sample.write_bytes(b"dummy")
    monkeypatch.setattr(mpp_mpxj.shutil, "which", _fake_java)
    monkeypatch.setattr(
        mpp_mpxj.subprocess,
        "run",
        lambda *_a, **_k: types.SimpleNamespace(returncode=0, stderr=""),
    )
    with pytest.raises(ImporterError, match="produced no output"):
        parse_mpp(sample)


def test_runner_fails_to_start_raises(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    sample = tmp_path / "x.mpp"
    sample.write_bytes(b"dummy")
    monkeypatch.setattr(mpp_mpxj.shutil, "which", _fake_java)

    def _boom(*_a, **_k):
        raise OSError("cannot exec")

    monkeypatch.setattr(mpp_mpxj.subprocess, "run", _boom)
    with pytest.raises(ImporterError, match="failed to start"):
        parse_mpp(sample)


def test_happy_path_orchestration(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # Fakes a JVM + MPXJ run that writes MSPDI; proves convert->parse->rename wiring
    # (the default repo MPXJ runner is present, so the runner-found check passes).
    sample = tmp_path / "sample.mpp"
    sample.write_bytes(b"dummy")
    monkeypatch.setattr(mpp_mpxj.shutil, "which", _fake_java)
    monkeypatch.setattr(mpp_mpxj.subprocess, "run", _writer_run(_MINIMAL_MSPDI))
    s = parse_mpp(sample)
    assert s.source_file == "sample.mpp"  # original name, not the temp MSPDI
    assert s.task_by_id(1).name == "Solo"


def test_conversion_spawns_headless_unblocked_subprocess(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The desktop app runs windowless (pythonw, no console). The JVM must be spawned with no
    # console window and a DEVNULL stdin, or spawning java.exe can flash a console AND hang the
    # conversion on an inherited/invalid stdin handle (the operator saw .mpp loads "spin forever").
    sample = tmp_path / "sample.mpp"
    sample.write_bytes(b"dummy")
    monkeypatch.setattr(mpp_mpxj.shutil, "which", _fake_java)
    seen: dict[str, object] = {}

    def _run(cmd, *_a, **kwargs):
        seen.update(kwargs)
        Path(cmd[-1]).write_text(_MINIMAL_MSPDI, encoding="utf-8")
        return types.SimpleNamespace(returncode=0, stderr="")

    monkeypatch.setattr(mpp_mpxj.subprocess, "run", _run)
    parse_mpp(sample)
    assert seen["stdin"] is mpp_mpxj.subprocess.DEVNULL  # never inherit a console stdin handle
    assert seen["creationflags"] == mpp_mpxj._NO_WINDOW  # CREATE_NO_WINDOW on Windows, 0 on POSIX


def test_mpxj_home_env_override(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SF_MPXJ_HOME", "/custom/mpxj/home")
    assert mpp_mpxj._mpxj_home() == Path("/custom/mpxj/home")
    monkeypatch.delenv("SF_MPXJ_HOME", raising=False)
    # Default points at the repo's vendored runner.
    assert mpp_mpxj._mpxj_home().name == "mpxj"


def test_mpxj_home_finds_the_installers_layout(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Operator regression 2026-07-10 (ADR-0193): the deployed venv reported "MPXJ runner
    not found under ...venv\\Lib\\tools\\mpxj" — the wheel is pure Python and parents[3]
    lands inside the venv. The installer copies tools/mpxj BESIDE the venv
    (…/ScheduleForensics/tools/mpxj), and discovery finds it with zero configuration — since
    ADR-0550 by recognising the installer's own layout (its venv, with the ``pyvenv.cfg`` every
    venv has), no longer by walking every enclosing folder."""
    monkeypatch.delenv("SF_MPXJ_HOME", raising=False)
    root = tmp_path / "ScheduleForensics"
    fake_module = root / "venv" / "Lib" / "site-packages" / "schedule_forensics" / "importers"
    fake_module.mkdir(parents=True)
    (root / "venv" / "pyvenv.cfg").write_text("home = C:\\Python313\n", encoding="utf-8")
    runner = root / "tools" / "mpxj" / "classes"
    runner.mkdir(parents=True)
    (runner / "MpxjToMspdi.class").write_bytes(b"\xca\xfe\xba\xbe")
    monkeypatch.setattr(mpp_mpxj, "__file__", str(fake_module / "mpp_mpxj.py"))
    assert mpp_mpxj._mpxj_home() == root / "tools" / "mpxj"


# --- persistent batch JVM (v4 Feature 2 scale) ------------------------------------


def test_batch_falls_back_to_one_shot_when_the_server_is_disabled(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # a batch session is open but the persistent JVM is disabled → each .mpp must still convert,
    # transparently, via the one-shot subprocess (faked here). The result is identical.
    monkeypatch.setenv("SF_MPXJ_NO_SERVER", "1")
    monkeypatch.setattr(mpp_mpxj.shutil, "which", _fake_java)
    monkeypatch.setattr(mpp_mpxj.subprocess, "run", _writer_run(_MINIMAL_MSPDI))
    sample = tmp_path / "s.mpp"
    sample.write_bytes(b"dummy")
    with mpp_mpxj.mpxj_batch_session():
        s = parse_mpp(sample)
    assert s.task_by_id(1).name == "Solo"  # produced by the one-shot fallback


@needs_java
@pytest.mark.skipif(
    not (PROJECT2.is_file() and PROJECT5.is_file()),
    reason="sample .mpp files not present (git-ignored CUI intake)",
)
def test_batch_session_reuses_one_jvm_for_many_mpp(monkeypatch: pytest.MonkeyPatch) -> None:
    starts = {"n": 0}
    real_start = mpp_mpxj._try_start_server

    def counting(home: Path) -> object:
        starts["n"] += 1
        return real_start(home)

    monkeypatch.setattr(mpp_mpxj, "_try_start_server", counting)
    with mpp_mpxj.mpxj_batch_session():
        s2 = parse_mpp(PROJECT2)
        s5 = parse_mpp(PROJECT5)
    assert s2.name == "Commercial Construction"
    assert s5.name == "Commercial Construction"
    assert starts["n"] == 1  # ONE heap-capped JVM booted for both files, not one per file
    # the batch result equals the one-shot result (same parser, same output)
    assert set(s2.tasks_by_id) == {0} | set(range(2, 146))


@needs_java
def test_batch_reports_an_unreadable_file_without_hanging(tmp_path: Path) -> None:
    bad = tmp_path / "bad.mpp"
    bad.write_bytes(b"not a real mpp file")
    with mpp_mpxj.mpxj_batch_session(), pytest.raises(ImporterError, match="could not"):
        parse_mpp(bad)
