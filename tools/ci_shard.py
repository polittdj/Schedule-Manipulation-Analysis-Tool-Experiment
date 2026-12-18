"""Split the test suite's MODULES into N disjoint shards, so CI runs them in parallel (ADR-0576).

CI's ``test`` job ran the whole suite in one runner: ~3 h per Python version under coverage
(run 50371224397, ``test (3.11)`` 19:26 -> 22:26Z), and ``floor`` ~1.4 h. This tool lists the test
modules the way pytest finds them under ``[tool.pytest.ini_options]`` (``testpaths``,
``python_files``, ``norecursedirs``), sorts them, and deals them into N shards: a greedy balance
(heaviest module first, onto the lightest shard) by the seconds each module took on CI
(``tools/ci_shard_weights.tsv``), or by its byte size when it has no row there. CI calls::

    FILES="$(python tools/ci_shard.py --shard 3 --of 6)"
    pytest ... $FILES

Passing module PATHS keeps every ``conftest.py`` working: pytest loads the conftests on each
argument's path up to the rootdir, the same ones a directory run loads.

The property that matters is that no module is lost and none runs twice, so it is CHECKED, not
assumed: ``--check --of N`` re-lists the modules and fails (exit 1, naming the module) unless each
lands in exactly one shard, no shard is empty (pytest given no path runs the WHOLE suite) and no
path holds whitespace (CI splits the list on it). ``tests/guards/test_ci_shard.py`` holds the
listing to pytest's own collection and gives the check teeth.
"""

from __future__ import annotations

import argparse
import fnmatch
import os
import shlex
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEIGHTS = Path(__file__).resolve().with_name("ci_shard_weights.tsv")

#: pytest's own defaults, used when pyproject does not set the key (pytest 8 and 9)
DEFAULT_PYTHON_FILES = ("test_*.py", "*_test.py")
DEFAULT_NORECURSEDIRS = (
    "*.egg",
    ".*",
    "_darcs",
    "build",
    "CVS",
    "dist",
    "node_modules",
    "venv",
    "{arch}",
)
#: addopts this tool cannot honour by listing files: refuse rather than mis-list
_UNSUPPORTED_ADDOPTS = ("--ignore", "--ignore-glob", "--deselect", "--pyargs", "--rootdir")


class ShardError(Exception):
    """The configuration or the assignment is one this tool will not stand behind."""


def _pytest_options(root: Path) -> dict[str, object]:
    for other in ("pytest.ini", ".pytest.ini", "tox.ini", "setup.cfg"):
        path = root / other
        if path.is_file() and (
            other.endswith("pytest.ini")
            or "[pytest]" in path.read_text(encoding="utf-8", errors="replace")
            or "[tool:pytest]" in path.read_text(encoding="utf-8", errors="replace")
        ):
            raise ShardError(
                f"pytest is configured in {other}; this tool reads pyproject.toml only"
            )
    data = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    options = data.get("tool", {}).get("pytest", {}).get("ini_options")
    if not isinstance(options, dict):
        raise ShardError("pyproject.toml has no [tool.pytest.ini_options]")
    return options


def _as_list(value: object, default: tuple[str, ...]) -> list[str]:
    if value is None:
        return list(default)
    if isinstance(value, str):
        return value.split()
    if isinstance(value, list) and all(isinstance(v, str) for v in value):
        return list(value)
    raise ShardError(f"unreadable pytest option value: {value!r}")


def collected_modules(root: Path = ROOT) -> list[str]:
    """Every test module pytest collects under ``testpaths``: sorted repo-relative POSIX paths."""
    options = _pytest_options(root)
    addopts = shlex.split(" ".join(_as_list(options.get("addopts"), ())))
    bad = [a for a in addopts if a.split("=", 1)[0] in _UNSUPPORTED_ADDOPTS]
    if bad:
        raise ShardError(f"addopts carries {bad}: a file listing cannot honour it")
    testpaths = _as_list(options.get("testpaths"), ())
    if not testpaths:
        raise ShardError("no testpaths: pytest would collect from the rootdir")
    patterns = _as_list(options.get("python_files"), DEFAULT_PYTHON_FILES)
    norecurse = _as_list(options.get("norecursedirs"), DEFAULT_NORECURSEDIRS)
    found: set[str] = set()
    for rel in testpaths:
        top = root / rel
        if top.is_file():
            found.add(top.relative_to(root).as_posix())
            continue
        if not top.is_dir():
            raise ShardError(f"testpath {rel!r} does not exist")
        for dirpath, dirnames, filenames in os.walk(top):
            dirnames[:] = [
                d
                for d in dirnames
                if d != "__pycache__" and not any(fnmatch.fnmatch(d, p) for p in norecurse)
            ]
            for name in filenames:
                if any(fnmatch.fnmatch(name, p) for p in patterns):
                    found.add((Path(dirpath) / name).relative_to(root).as_posix())
    return sorted(found)


def _weights(path: Path = WEIGHTS) -> dict[str, float]:
    if not path.is_file():
        return {}
    out: dict[str, float] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        seconds, _, module = line.partition("\t")
        out[module.strip()] = float(seconds)
    return out


def assign(modules: list[str], n: int, root: Path = ROOT) -> list[list[str]]:
    """Deal ``modules`` into ``n`` shards, heaviest first onto the lightest shard. Deterministic:
    ties break by path and by shard number. Each shard's modules are returned sorted."""
    if n < 1:
        raise ShardError(f"--of must be at least 1, got {n}")
    measured = _weights()
    known = [m for m in modules if m in measured]
    seconds = sum(measured[m] for m in known)
    size = sum((root / m).stat().st_size for m in known)
    per_byte = seconds / size if seconds > 0 and size > 0 else 1.0
    weight = {
        m: measured[m] if m in measured else (root / m).stat().st_size * per_byte for m in modules
    }
    loads = [0.0] * n
    shards: list[list[str]] = [[] for _ in range(n)]
    for module in sorted(modules, key=lambda m: (-weight[m], m)):
        k = min(range(n), key=lambda i: (loads[i], i))
        loads[k] += weight[module]
        shards[k].append(module)
    return [sorted(s) for s in shards]


def check(n: int, root: Path = ROOT) -> list[str]:
    """Every problem with the ``n``-way assignment, each naming its module; empty when sound."""
    modules = collected_modules(root)
    shards = assign(modules, n, root)
    problems: list[str] = []
    if len(shards) != n:
        problems.append(f"{len(shards)} shards, not {n}")
    seen: dict[str, list[int]] = {}
    for k, shard in enumerate(shards, start=1):
        if not shard:
            problems.append(f"shard {k} of {n} is empty: pytest given no path runs everything")
        for module in shard:
            seen.setdefault(module, []).append(k)
    for module in modules:
        where = seen.get(module, [])
        if not where:
            problems.append(f"{module} is in no shard: it would never run")
        elif len(where) > 1:
            problems.append(f"{module} is in shards {where}: it would run twice")
    for module in sorted(set(seen) - set(modules)):
        problems.append(f"{module} is in shard {seen[module]} but is not a collected test module")
    for module in modules:
        if any(ch.isspace() for ch in module):
            problems.append(f"{module} holds whitespace: CI splits the shard list on it")
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--of", type=int, help="the number of shards")
    parser.add_argument("--shard", type=int, help="print this shard's modules (1-based)")
    parser.add_argument("--check", action="store_true", help="prove the split loses nothing")
    parser.add_argument("--list", action="store_true", help="print every collected test module")
    args = parser.parse_args(argv)
    try:
        if args.list:
            print("\n".join(collected_modules()))
            return 0
        if args.of is None:
            parser.error("--of is required with --shard or --check")
        if args.check:
            problems = check(args.of)
            for problem in problems:
                print(f"::error::ci_shard: {problem}", file=sys.stderr)
            if problems:
                return 1
            shards = assign(collected_modules(), args.of)
            total = sum(len(s) for s in shards)
            print(
                f"ci_shard: {total} modules in {args.of} shards, each exactly once: "
                + ", ".join(str(len(s)) for s in shards)
            )
            return 0
        if args.shard is None or not 1 <= args.shard <= args.of:
            parser.error(f"--shard must be 1..{args.of}")
        shard = assign(collected_modules(), args.of)[args.shard - 1]
        if not shard:
            print(f"ci_shard: shard {args.shard} of {args.of} is empty", file=sys.stderr)
            return 1
        print("\n".join(shard))
        return 0
    except ShardError as exc:
        print(f"ci_shard: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
