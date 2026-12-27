"""B0: derive (and re-derive) tests/reports/test_record_2_2.py's pins from a RELEASED archive.

Usage:  python3.10 -I derive_record_2_2.py <LODESTAR.pyz> <path of test_record_2_2.py>

Takes the test file's own session, carriers, Title read-back, restored-session facts and exports
OUT OF THE FILE (``ast``: no copy), binds their imports to the ARCHIVE's modules, runs them, and
prints every value the archive writes -- the JSON and Title text in full, the sheets and settings
as their ``repr``, digests -- each beside SAME / DIFFERS against the file's pin. No pytest needed
(this Python 3.10 has none). The first pass, which wrote the literals before the file existed,
ran the same code from a copy: derive_first_pass.py (its output: out_a22{1,2}.txt, out_a240.txt).
"""

import __future__
import ast
import sys

sys.path.insert(0, sys.argv[1])

import dataclasses  # noqa: E402
import datetime as dt  # noqa: E402
import hashlib  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402
import xml.etree.ElementTree as ET  # noqa: E402
import zipfile  # noqa: E402
import zlib  # noqa: E402
from collections.abc import Callable  # noqa: E402
from typing import Any  # noqa: E402

import schedule_forensics  # noqa: E402

assert schedule_forensics.__file__.startswith(sys.argv[1]), schedule_forensics.__file__
from schedule_forensics.lodestar import server  # noqa: E402
from schedule_forensics.reports import pdf, pptx  # noqa: E402
from schedule_forensics.reports import session_payload as sp  # noqa: E402
from schedule_forensics.reports.tableset import Table, TableSet  # noqa: E402
from schedule_forensics.reports.xlsx import render_xlsx  # noqa: E402
from schedule_forensics.web import onepager_actions as act  # noqa: E402

src = open(sys.argv[2], encoding="utf-8").read()
keep = []
for node in ast.parse(src).body:
    if isinstance(node, (ast.Import, ast.ImportFrom, ast.Expr)):
        continue  # the file's imports are bound below to the ARCHIVE's modules; docstring skipped
    if isinstance(node, ast.FunctionDef) and (node.name.startswith("test_") or "mutant" in node.name):
        continue
    if isinstance(node, (ast.Assign, ast.AnnAssign)):
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
        if any(isinstance(t, ast.Name) and t.id in ("_MUTANTS", "_CARRIED_BY") for t in targets):
            continue
    keep.append(node)
ns = {
    "dataclasses": dataclasses, "dt": dt, "hashlib": hashlib, "io": io, "json": json, "ET": ET,
    "zipfile": zipfile, "Callable": Callable, "Any": Any, "server": server, "pdf": pdf,
    "pptx": pptx, "sp": sp, "Table": Table, "TableSet": TableSet, "render_xlsx": render_xlsx,
    "act": act, "__name__": "record_2_2_under_archive",
}
exec(compile(ast.Module(body=keep, type_ignores=[]), sys.argv[2], "exec",
             flags=__future__.annotations.compiler_flag, dont_inherit=True), ns)


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def mark(same: bool) -> str:
    return "SAME   " if same else "DIFFERS"


print(f"# archive {sys.argv[1]} | python {sys.version.split()[0]} | zlib {zlib.ZLIB_RUNTIME_VERSION}")
print("# helpers out of the file:", sorted(n.name for n in keep if isinstance(n, ast.FunctionDef)))
for slide in ns["SLIDES"]:
    got = ns["_carriers"](slide)
    for carrier in ns["CARRIERS"]:
        value, want = got[carrier], ns["RECORD_2_2"][slide][carrier]
        if carrier in ("json", "title"):
            same, text = value == want, value
        else:
            same, text = repr(value) == repr(want), repr(value)
        print(f"{mark(same)} carrier {slide}-{carrier}: {len(text)} chars, sha256 {sha(text.encode())}")
        print(f"        {text!a}")
    back = server.LodestarState()
    restored = sp.restore_payload(back, sp.parse_payload(ns["RECORD_2_2"][slide]["json"].encode()))
    facts = ns["_state_facts"](back, restored)
    print(f"{mark(facts == ns['RESTORED_2_2'][slide])} restored {slide}: {facts}")
    print(f"        message {restored.message!a} counts {restored.counts}")
for (slide, kind), data in ns["_exports"]().items():
    same = (sha(data), len(data)) == ns["EXPORTS_2_4_0"][(slide, kind)]
    print(f"{mark(same)} export {slide}-{kind}: {sha(data)} {len(data)}")
