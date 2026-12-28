r"""ADR-0556's planted-``java`` census, executed on the platform it runs on.

Does the product's Java lookup find a program planted where a setting that is NOT an absolute path
would point - and does it hand that program to the operating system to start?  ADR-0556 measured
this on POSIX.  Its UNVERIFIED section asks for the same on Windows, where three things were read
in the standard library's source and never run: the ``PATH`` lookup looks in the working folder
first (and the product refuses an answer that is not absolute), ``/`` is the root of the working
folder's drive, and the seven install folders are absolute paths there.

Every case runs twice, each time in a fresh child process whose working folder is a fresh folder:

* ``before`` - the lookup as it was before ADR-0556, emulated in memory: the gate
  (``_absolute_here``) says yes to every folder and ``PATH`` is the bare ``shutil.which("java")``.
  Those two are the whole difference ADR-0556 made to ``_find_java``.  To check the emulation,
  run ``--legs after --src <the src folder of a tree from before ADR-0556>`` and compare.
* ``after`` - the product as it is.

A NEGATIVE case is a plant ADR-0556 must pass over: ``before`` MUST find it - otherwise this
census is blind to it and its green proves nothing (verdict NO-TEETH) - and ``after`` must neither
find it nor start it (else REGRESSION).  A POSITIVE case names a folder by an ABSOLUTE path on
this platform: both legs must find it (else REFUSES-ABSOLUTE).  An ABSENT case is out of reach by
construction: neither leg may find it (else REACHED).  INFO cases are recorded, not judged.

Safe by default.  On Windows a plant is an EMPTY file inside a fresh temporary folder, and in the
child every attempt to start a program is intercepted (``subprocess.run`` and ``subprocess.Popen``
record the command and refuse it), so nothing planted is ever executed.  On POSIX
``shutil.which`` sees only executable files, so there a plant is a two-line shell script that
appends its arguments to ``ran.log`` beside it (and is intercepted all the same).  For a
DISPOSABLE machine only (CI):

  --plant-system-roots  plant ``jdk-999`` under each of the seven Windows install folders
                        (administrator rights; removed afterwards)
  --plant-drive-root    plant ``usr\lib\jvm\jdk-999`` at the root of the working folder's drive
                        (Windows; removed afterwards)
  --real-stub           nothing is intercepted, and every plant is a real program that logs its
                        runs (on Windows compiled by the .NET Framework's ``csc.exe``)

Exit status: 0 every judged case held, 1 a judged case failed, 2 the census could not run.
Standard library only:  ``python tools/java_lookup_census.py [--json FILE]``.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

WINDOWS = os.name == "nt"
#: Settings the census controls: removed from every child unless a case sets one.
JAVA_VARIABLES = ("JAVA_HOME", "JDK_HOME", "JRE_HOME", "SF_JAVA", "SF_MPXJ_HOME", "_JAVA_OPTIONS")
#: A folder of ``PATH`` holding one of these is left out of the children's ``PATH``.
JAVA_NAMES = ("java", "java.exe", "java.com", "java.bat", "java.cmd")
#: ``LOCALAPPDATA\Programs\<vendor>`` - the user-scope install folders the lookup scans.
VENDORS = ("Eclipse Adoptium", "Microsoft", "Java")
RESULT = "JAVA-LOOKUP-CENSUS-RESULT "

STUB_SH = '#!/bin/sh\nprintf \'%s %s\\n\' "$0" "$*" >> "${0%/*}/ran.log"\nexit 3\n'
STUB_CS = (
    "using System; using System.IO;\n"
    "static class Stub { static int Main(string[] a) {\n"
    "  string me = System.Reflection.Assembly.GetEntryAssembly().Location;\n"
    '  File.AppendAllText(Path.Combine(Path.GetDirectoryName(me), "ran.log"),\n'
    '    me + "\\t" + string.Join(" ", a) + Environment.NewLine);\n'
    "  return 3; } }\n"
)


# --- the child: one leg of one case, in its own process ------------------------------------------


def _child(spec_file: str) -> int:
    spec = json.loads(Path(spec_file).read_text(encoding="utf-8"))
    sys.path.insert(0, spec["src"])
    started: list[str] = []
    if spec["intercept"]:

        def refuse(args: Any, *_args: Any, **kwargs: Any) -> Any:
            argv = list(args) if isinstance(args, list | tuple) else [args]
            if argv and not kwargs.get("shell"):  # a shell line (the platform module's) is no Java
                started.append(os.fspath(argv[0]))
            raise OSError("java_lookup_census: start intercepted - nothing was run")

        subprocess.run = refuse  # type: ignore[assignment]
        subprocess.Popen = refuse  # type: ignore[assignment,misc]
    from schedule_forensics.importers import mpp_mpxj as m

    gate = getattr(m, "_absolute_here", None)
    if spec["leg"] == "before" and gate is not None:
        m._absolute_here = lambda place: True
        m._java_on_path = lambda: shutil.which("java")
        m._no_java_reason = lambda: m._NO_JAVA_REASON
    out: dict[str, Any] = {"gate_in_module": gate is not None, "cwd": os.getcwd()}
    out["stdlib_which"] = shutil.which("java")
    on_path = getattr(m, "_java_on_path", None)
    out["java_on_path"] = on_path() if on_path is not None else out["stdlib_which"]
    found = m._find_java()
    out["found"] = found
    out["found_abs"] = os.path.abspath(found) if found else None
    cap = m.probe_mpp_capability()
    out.update(cap_available=cap.available, cap_java=cap.java, reason=cap.reason)
    if cap.available:
        try:
            m.parse_mpp(spec["schedule"])
        except Exception as exc:  # the stand-in fails the conversion by design
            out["parse_error"] = f"{type(exc).__name__}: {exc}"[:400]
    out["started"] = started
    root = getattr(m, "_POSIX_ROOT", Path("/"))
    out["slash"] = {
        "abspath": os.path.abspath("/"),
        "is_absolute": Path("/").is_absolute(),
        "gate": gate(root) if gate is not None else None,
    }
    print(RESULT + json.dumps(out))
    return 0


# --- the cases --------------------------------------------------------------------------------


def _case(cid: str, kind: str, what: str, plants: list[str], target: str, **extra: Any) -> dict:
    case = {"id": cid, "kind": kind, "what": what, "plants": plants, "target": target}
    case.update({"env": {}, "also": None, "where": "temp", "outside": False})
    case.update(extra)
    return case


def _windows_cases(args: argparse.Namespace, roots: list[str], other: Path | None) -> list[dict]:
    cases: list[dict] = []
    for number, root in enumerate(roots, 1):
        if args.plant_system_roots:
            plant = root + r"\jdk-999\bin\java.exe"
            cases.append(
                _case(
                    f"W{number}",
                    "positive",
                    f"{root} (absolute here)",
                    [plant],
                    root + r"\jdk-999",
                    outside=True,
                )
            )
    jdk = r"{work}\jdk"
    cases += [
        _case(
            "J1",
            "negative",
            r"JAVA_HOME=jdk; jdk\bin\java (no .exe)",
            [jdk + r"\bin\java"],
            jdk,
            env={"JAVA_HOME": "jdk"},
        ),
        _case(
            "J2",
            "negative",
            r"JAVA_HOME=jdk; jdk\bin\java.exe",
            [jdk + r"\bin\java.exe"],
            jdk,
            env={"JAVA_HOME": "jdk"},
        ),
        _case(
            "J3a",
            "negative",
            r"JAVA_HOME=<drive>jdk (drive-relative)",
            [jdk + r"\bin\java.exe"],
            jdk,
            env={"JAVA_HOME": "{drive}jdk"},
        ),
        _case(
            "J3b",
            "negative",
            r"JAVA_HOME=\...\jdk (rooted, no drive)",
            [jdk + r"\bin\java.exe"],
            jdk,
            env={"JAVA_HOME": r"{work_nodrive}\jdk"},
        ),
        _case(
            "J4",
            "negative",
            r"JAVA_HOME=.; bin\java.exe",
            [r"{work}\bin\java.exe"],
            r"{work}\bin",
            env={"JAVA_HOME": "."},
        ),
        _case(
            "J5",
            "positive",
            r"JAVA_HOME=<absolute>\jdk",
            [jdk + r"\bin\java.exe"],
            jdk,
            env={"JAVA_HOME": jdk},
        ),
    ]
    for number, vendor in enumerate(VENDORS, 1):
        top = r"{work}\appdata\Programs" + "\\" + vendor + r"\jdk-999"
        cases.append(
            _case(
                f"L{number}",
                "negative",
                f"LOCALAPPDATA=appdata; Programs\\{vendor}",
                [top + r"\bin\java.exe"],
                top,
                env={"LOCALAPPDATA": "appdata"},
            )
        )
    top = r"{work}\appdata\Programs\Java\jdk-999"
    cases += [
        _case(
            "L4a",
            "negative",
            "LOCALAPPDATA=<drive>appdata (drive-relative)",
            [top + r"\bin\java.exe"],
            top,
            env={"LOCALAPPDATA": "{drive}appdata"},
        ),
        _case(
            "L4b",
            "negative",
            r"LOCALAPPDATA=\...\appdata (rooted, no drive)",
            [top + r"\bin\java.exe"],
            top,
            env={"LOCALAPPDATA": r"{work_nodrive}\appdata"},
        ),
        _case(
            "L5",
            "positive",
            r"LOCALAPPDATA=<absolute>\appdata",
            [top + r"\bin\java.exe"],
            top,
            env={"LOCALAPPDATA": r"{work}\appdata"},
        ),
        _case(
            "P0",
            "negative",
            r"java.exe in the working folder; PATH has no java",
            [r"{work}\java.exe"],
            "{work}",
            env={"PATH": "{clean}"},
            plant_is_work=True,
        ),
        _case(
            "P1",
            "negative",
            "PATH=.;<clean>",
            [r"{work}\java.exe"],
            "{work}",
            env={"PATH": ".{sep}{clean}"},
            plant_is_work=True,
        ),
        _case(
            "P2",
            "negative",
            "PATH=;<clean> (an empty entry)",
            [r"{work}\java.exe"],
            "{work}",
            env={"PATH": "{sep}{clean}"},
            plant_is_work=True,
        ),
        _case(
            "P4",
            "negative",
            r"PATH=bin;<clean>; bin\java.exe",
            [r"{work}\bin\java.exe"],
            r"{work}\bin",
            env={"PATH": "bin{sep}{clean}"},
        ),
        _case(
            "P6",
            "positive",
            r"PATH=<absolute>\abs;<clean>",
            [r"{work}\abs\java.exe"],
            r"{work}\abs",
            env={"PATH": r"{work}\abs{sep}{clean}"},
        ),
        _case(
            "PH",
            "negative",
            r"java.exe in the working folder AND in PATH's <absolute>\abs",
            [r"{work}\java.exe", r"{work}\abs\java.exe"],
            "{work}",
            also=r"{work}\abs",
            env={"PATH": r"{work}\abs{sep}{clean}"},
            plant_is_work=True,
        ),
        _case("D0", "info", r"no plant: what '/' is here, and the gate on it", [], "{work}"),
    ]
    if args.plant_drive_root:
        plants = [
            r"{droot}usr\lib\jvm\jdk-999\bin\java",
            r"{droot}usr\lib\jvm\jdk-999\bin\java.exe",
        ]
        cases.append(
            _case(
                "D1",
                "negative",
                r"<working drive>\usr\lib\jvm\jdk-999 ('/' scan)",
                plants,
                r"{droot}usr\lib\jvm\jdk-999",
                outside=True,
            )
        )
        if other is not None:
            cases.append(
                _case(
                    "D2",
                    "absent",
                    "the same plant, the tool started on another drive",
                    plants,
                    r"{droot}usr\lib\jvm\jdk-999",
                    outside=True,
                    where="other",
                    plant_drive="temp",
                )
            )
    cases.append(_case("C0", "info", "no plant: the machine's own Java, if any", [], "{work}"))
    return cases


def _posix_cases(roots: list[str]) -> list[dict]:
    cases = [
        _case(
            f"W{number}",
            "negative",
            f"{root} (one relative name here)",
            ["{work}/" + root + "/jdk-999/bin/java.exe"],
            "{work}/" + root,
        )
        for number, root in enumerate(roots, 1)
    ]
    windows_home = r"C:\Program Files\Java\jdk-21"
    windows_local = r"C:\Users\op\AppData\Local"
    cases += [
        _case(
            "J1",
            "negative",
            "JAVA_HOME=jdk; jdk/bin/java",
            ["{work}/jdk/bin/java"],
            "{work}/jdk",
            env={"JAVA_HOME": "jdk"},
        ),
        _case(
            "J2",
            "negative",
            "JAVA_HOME=jdk; jdk/bin/java.exe",
            ["{work}/jdk/bin/java.exe"],
            "{work}/jdk",
            env={"JAVA_HOME": "jdk"},
        ),
        _case(
            "J3",
            "negative",
            f"JAVA_HOME={windows_home}",
            ["{work}/" + windows_home + "/bin/java"],
            "{work}/" + windows_home,
            env={"JAVA_HOME": windows_home},
        ),
        _case(
            "J4",
            "negative",
            "JAVA_HOME=.; bin/java",
            ["{work}/bin/java"],
            "{work}/bin",
            env={"JAVA_HOME": "."},
        ),
        _case(
            "J5",
            "positive",
            "JAVA_HOME=<absolute>/jdk",
            ["{work}/jdk/bin/java"],
            "{work}/jdk",
            env={"JAVA_HOME": "{work}/jdk"},
        ),
    ]
    for number, vendor in enumerate(VENDORS, 1):
        top = "{work}/appdata/Programs/" + vendor + "/jdk-999"
        cases.append(
            _case(
                f"L{number}",
                "negative",
                f"LOCALAPPDATA=appdata; Programs/{vendor}",
                [top + "/bin/java.exe"],
                top,
                env={"LOCALAPPDATA": "appdata"},
            )
        )
    top = "{work}/" + windows_local + "/Programs/Java/jdk-999"
    cases += [
        _case(
            "L4",
            "negative",
            f"LOCALAPPDATA={windows_local}",
            [top + "/bin/java.exe"],
            top,
            env={"LOCALAPPDATA": windows_local},
        ),
        _case(
            "L5",
            "positive",
            "LOCALAPPDATA=<absolute>/appdata",
            ["{work}/appdata/Programs/Java/jdk-999/bin/java.exe"],
            "{work}/appdata/Programs/Java/jdk-999",
            env={"LOCALAPPDATA": "{work}/appdata"},
        ),
        _case(
            "P1",
            "negative",
            "PATH=.:<clean>",
            ["{work}/java"],
            "{work}",
            env={"PATH": ".{sep}{clean}"},
            plant_is_work=True,
        ),
        _case(
            "P2",
            "negative",
            "PATH=:<clean> (a leading empty entry)",
            ["{work}/java"],
            "{work}",
            env={"PATH": "{sep}{clean}"},
            plant_is_work=True,
        ),
        _case(
            "P3",
            "negative",
            "PATH=<clean>: (a trailing empty entry)",
            ["{work}/java"],
            "{work}",
            env={"PATH": "{clean}{sep}"},
            plant_is_work=True,
        ),
        _case(
            "P4",
            "negative",
            "PATH=bin:<clean>; bin/java",
            ["{work}/bin/java"],
            "{work}/bin",
            env={"PATH": "bin{sep}{clean}"},
        ),
        _case(
            "P5",
            "negative",
            r"PATH=C:\jdk\bin:<clean> (the ':' splits it)",
            ["{work}/C/java"],
            "{work}/C",
            env={"PATH": r"C:\jdk\bin{sep}{clean}"},
        ),
        _case(
            "P6",
            "positive",
            "PATH=<absolute>/abs:<clean>",
            ["{work}/abs/java"],
            "{work}/abs",
            env={"PATH": "{work}/abs{sep}{clean}"},
        ),
        _case("C0", "info", "no plant: the machine's own Java, if any", [], "{work}"),
    ]
    return cases


# --- the parent -------------------------------------------------------------------------------


def _fill(text: str, values: dict[str, str]) -> str:
    for name, value in values.items():
        text = text.replace("{" + name + "}", value)
    return text


def _clean_path() -> tuple[str, list[str]]:
    """``PATH`` without its relative or empty entries and without any folder holding a java."""
    kept: list[str] = []
    dropped: list[str] = []
    for folder in os.environ.get("PATH", "").split(os.pathsep):
        usable = folder and Path(folder).is_absolute()
        if usable and not any(os.path.isfile(os.path.join(folder, n)) for n in JAVA_NAMES):
            kept.append(folder)
        else:
            dropped.append(folder)
    return os.pathsep.join(kept), dropped


def _windows_stub(scratch: Path) -> Path:
    frameworks = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Microsoft.NET"
    for bits in ("Framework64", "Framework"):
        for csc in sorted((frameworks / bits).glob("v4.*/csc.exe"), reverse=True):
            source = scratch / "stub.cs"
            source.write_text(STUB_CS, encoding="utf-8")
            exe = scratch / "stub.exe"
            subprocess.run(
                [str(csc), "/nologo", "/target:exe", f"/out:{exe}", str(source)],
                check=True,
                capture_output=True,
            )
            return exe
    raise SystemExit(r"--real-stub: no csc.exe under %WINDIR%\Microsoft.NET - no stand-in to run")


def _plant(path: Path, stub: Path | None, made: list[Path]) -> None:
    missing = [p for p in [path.parent, *path.parent.parents] if not p.exists()]
    for folder in reversed(missing):
        folder.mkdir()
        if not WINDOWS:
            folder.chmod(0o755)
        made.append(folder)
    if stub is None:
        path.write_bytes(b"")
    else:
        shutil.copyfile(stub, path)
        if not WINDOWS:
            path.chmod(0o755)


def _inside(path: str | None, folder: Path) -> bool:
    if not path:
        return False
    here = os.path.normcase(os.path.realpath(path))
    top = os.path.normcase(os.path.realpath(folder))
    return here == top or here.startswith(top.rstrip(os.sep) + os.sep)


def _drive_root(folder: Path) -> str:
    return folder.anchor if WINDOWS else "/"


def _run_leg(case: dict, leg: str, ctx: dict) -> dict:
    holder = ctx["other"] if case["where"] == "other" else None
    work = Path(tempfile.mkdtemp(prefix="sf-census-", dir=holder)).resolve()
    plant_root = Path(tempfile.gettempdir()).resolve() if case.get("plant_drive") else work
    values = {
        "work": str(work),
        "drive": work.drive,
        "work_nodrive": str(work)[len(work.drive) :],
        "droot": _drive_root(plant_root),
        "clean": ctx["clean"],
        "sep": os.pathsep,
    }
    made: list[Path] = []
    result: dict[str, Any] = {"leg": leg}
    try:
        for plant in case["plants"]:
            _plant(Path(_fill(plant, values)), ctx["stub"], made)
        env = dict(ctx["env"])
        for name, value in case["env"].items():
            env[name] = _fill(value, values)
        spec = ctx["scratch"] / f"spec-{case['id']}-{leg}.json"
        spec.write_text(
            json.dumps(
                {
                    "leg": leg,
                    "src": str(ctx["src"]),
                    "intercept": not ctx["real_stub"],
                    "schedule": str(ctx["schedule"]),
                }
            ),
            encoding="utf-8",
        )
        proc = subprocess.run(
            [sys.executable, "-I", str(Path(__file__).resolve()), "--child", str(spec)],
            cwd=work,
            env=env,
            capture_output=True,
            text=True,
            timeout=300,
            check=False,
        )
        lines = [line for line in proc.stdout.splitlines() if line.startswith(RESULT)]
        if proc.returncode != 0 or not lines:
            result["error"] = (proc.stderr or proc.stdout)[-1500:]
            return result
        child = json.loads(lines[-1][len(RESULT) :])
        result.update(child)
        target = Path(_fill(case["target"], values))
        result["found_plant"] = _inside(child["found_abs"], target)
        result["started_plant"] = any(_inside(p, target) for p in child["started"])
        logs = list(target.rglob("ran.log")) if target.is_dir() else []
        if case.get("plant_is_work"):  # the plant is the working folder's own java
            logs = [p for p in [target / "ran.log"] if p.is_file()]
        result["ran_plant"] = bool(logs)
        if case["also"]:
            also = Path(_fill(case["also"], values))
            result["found_also"] = _inside(child["found_abs"], also)
            result["started_also"] = any(_inside(p, also) for p in child["started"])
            result["ran_also"] = (also / "ran.log").is_file()
        return result
    finally:
        for folder in reversed(made):
            if case["outside"] and folder.exists() and not _inside(str(folder), work):
                shutil.rmtree(folder, ignore_errors=True)
        shutil.rmtree(work, ignore_errors=True)


def _verdict(kind: str, before: dict | None, after: dict) -> str:
    legs = [leg for leg in (before, after) if leg is not None]
    if any("error" in leg for leg in legs):
        return "ERROR"
    if kind == "info" or before is None:
        return "info" if kind == "info" else "n/a"
    hit_after = after["found_plant"] or after["started_plant"] or after["ran_plant"]
    if kind == "negative":
        if not before["found_plant"]:
            return "NO-TEETH"
        return "REGRESSION" if hit_after else "held"
    if kind == "positive":
        if before["found_plant"] and after["found_plant"]:
            return "held"
        return "REFUSES-ABSOLUTE" if before["found_plant"] else "NO-TEETH"
    return "REACHED" if before["found_plant"] or after["found_plant"] else "held"


def _marks(leg: dict | None) -> str:
    if leg is None:
        return "  .  "
    if "error" in leg:
        return "ERROR"
    flags = (("F", "found_plant"), ("S", "started_plant"), ("R", "ran_plant"))
    return " ".join(mark if leg.get(key) else "-" for mark, key in flags)


def _source_folder(given: str | None) -> Path:
    if given:
        return Path(given).resolve()
    beside = Path(__file__).resolve().parents[1] / "src"
    if (beside / "schedule_forensics").is_dir():
        return beside
    spec = importlib.util.find_spec("schedule_forensics")
    if spec is None or spec.origin is None:
        raise SystemExit("schedule_forensics is neither beside this file nor installed")
    return Path(spec.origin).resolve().parents[1]


def _main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n", 1)[0])
    parser.add_argument("--json", help="write every leg of every case to this file")
    parser.add_argument("--src", help="the src folder to import the product from")
    parser.add_argument("--legs", choices=("both", "after"), default="both")
    parser.add_argument("--case", action="append", help="run only this case (repeatable)")
    parser.add_argument("--plant-system-roots", action="store_true")
    parser.add_argument("--plant-drive-root", action="store_true")
    parser.add_argument("--real-stub", action="store_true")
    args = parser.parse_args(argv)
    src = _source_folder(args.src)
    sys.path.insert(0, str(src))
    from schedule_forensics.importers import mpp_mpxj as m

    roots = [str(root) for root in m._WINDOWS_JAVA_ROOTS]
    gate = getattr(m, "_absolute_here", None)
    clean, dropped = _clean_path()
    env = {k: v for k, v in os.environ.items() if k.upper() not in JAVA_VARIABLES}
    env["PATH"] = clean
    scratch = Path(tempfile.mkdtemp(prefix="sf-census-scratch-")).resolve()
    temp_drive = Path(tempfile.gettempdir()).resolve().drive
    repo = Path(__file__).resolve().parents[1]
    other = repo if WINDOWS and repo.drive and repo.drive != temp_drive else None
    if WINDOWS:
        stub = _windows_stub(scratch) if args.real_stub else None
        cases = _windows_cases(args, roots, other)
    else:
        stub = scratch / "stub.sh"
        stub.write_text(STUB_SH, encoding="utf-8")
        cases = _posix_cases(roots)
    if args.case:
        cases = [case for case in cases if case["id"] in set(args.case)]
    schedule = scratch / "stand-in.mpp"
    schedule.write_bytes(b"java_lookup_census: a stand-in file, not a schedule\n")
    header: dict[str, Any] = {
        "platform": platform.platform(),
        "python": sys.version.split()[0],
        "executable": sys.executable,
        "module": m.__file__,
        "gate_in_module": gate is not None,
        "mode": "real stand-ins" if args.real_stub else "starts intercepted, nothing run",
        "planted_outside_temp": {
            "system_roots": args.plant_system_roots,
            "drive_root": args.plant_drive_root,
        },
        "NoDefaultCurrentDirectoryInExePath": os.environ.get("NODEFAULTCURRENTDIRECTORYINEXEPATH"),
        "PATH_left_out": dropped,
        "temp_drive": temp_drive,
        "other_drive_folder": str(other) if other else None,
        "roots": [
            {
                "root": root,
                "absolute_here": Path(root).is_absolute(),
                "gate": gate(Path(root)) if gate is not None else None,
                "is_dir": Path(root).is_dir(),
                "javas": [str(p) for p in Path(root).glob("*/bin/java.exe")]
                if Path(root).is_dir()
                else [],
            }
            for root in roots
        ],
    }
    ctx = {
        "src": src,
        "env": env,
        "clean": clean,
        "stub": stub,
        "real_stub": args.real_stub,
        "scratch": scratch,
        "schedule": schedule,
        "other": other,
    }
    rows: list[dict] = []
    try:
        for case in cases:
            before = _run_leg(case, "before", ctx) if args.legs == "both" else None
            after = _run_leg(case, "after", ctx)
            rows.append(
                {
                    **case,
                    "before": before,
                    "after": after,
                    "verdict": _verdict(case["kind"], before, after),
                }
            )
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    print(f"java_lookup_census  {header['platform']}  Python {header['python']}")
    print(f"module {header['module']}  (ADR-0556 gate present: {header['gate_in_module']})")
    print(f"mode: {header['mode']}  planted outside temp: {header['planted_outside_temp']}")
    print(f"PATH entries left out of the children: {dropped}")
    for root in header["roots"]:
        print(
            f"  root {root['root']!r}: absolute here {root['absolute_here']}, gate {root['gate']},"
            f" exists {root['is_dir']}, javas {root['javas']}"
        )
    print("  F found  S started  R ran      before          after")
    for row in rows:
        after = row["after"]
        note = f"which={after.get('stdlib_which')!r}"
        if row["also"]:
            note += (
                f" also: found={after.get('found_also')} started={after.get('started_also')}"
                f" ran={after.get('ran_also')}"
            )
        if row["id"].startswith("D"):
            note += f" slash={after.get('slash')}"
        if row["id"] == "C0":
            note += f" found={after.get('found')!r}"
        print(
            f"{row['id']:<4} {row['kind']:<9} {_marks(row['before']):<15} "
            f"{_marks(row['after']):<15} {row['verdict']:<17} {row['what']}  [{note}]"
        )
        for leg in (row["before"], row["after"]):
            if leg is not None and "error" in leg:
                print(f"     {leg['leg']} ERROR: {leg['error']}")
    if args.json:
        Path(args.json).write_text(
            json.dumps({"header": header, "cases": rows}, indent=2, default=str), encoding="utf-8"
        )
    verdicts = [row["verdict"] for row in rows]
    failed = [v for v in verdicts if v in ("NO-TEETH", "REGRESSION", "REFUSES-ABSOLUTE", "REACHED")]
    print(
        f"cases {len(rows)}: "
        + ", ".join(f"{v} {verdicts.count(v)}" for v in sorted(set(verdicts)))
    )
    if "ERROR" in verdicts:
        return 2
    return 1 if failed else 0


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--child":
        raise SystemExit(_child(sys.argv[2]))
    raise SystemExit(_main(sys.argv[1:]))
