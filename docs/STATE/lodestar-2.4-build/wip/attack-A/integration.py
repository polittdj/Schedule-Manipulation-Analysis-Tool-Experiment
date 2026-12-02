"""Stage V attack 8: are the moved pins still able to fail? In-memory and scratch-tree only."""
import importlib.util, shutil, sys, zipfile
from pathlib import Path
REPO = Path("/home/user/Schedule-Manipulation-Analysis-Tool-Experiment")
V = Path(sys.argv[1])
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "tests" / "lodestar")); sys.path.insert(0, str(REPO / "tests"))

def load(rel):
    spec = importlib.util.spec_from_file_location(Path(rel).stem + "_v", REPO / rel)
    mod = importlib.util.module_from_spec(spec); sys.modules[spec.name] = mod; spec.loader.exec_module(mod); return mod

law = None
pyz = load("tests/lodestar/test_lodestar_pyz.py")
with zipfile.ZipFile(REPO / "lodestar" / "LODESTAR.pyz") as zf:
    names = zf.namelist()
    members = {n: zf.read(n) for n in names}
print("4 GREEN  member oracle on the committed archive:", pyz._member_list_problem(names), "| len(MEMBERS) =", len(pyz.MEMBERS), "| archive members =", len(names))
print("5 RED    without the bridge:", pyz._member_list_problem([n for n in names if not n.endswith("mpp_bridge.py")]))
print("6 RED    with an extra module:", pyz._member_list_problem(names + ["schedule_forensics/reports/extra_thing.py"]))
print("7 GREEN  import scan on the committed archive:", pyz._import_problems(members))
key = "schedule_forensics/reports/schedule_read.py"
for label, patch in (
    ("top-level pydantic", b"\nimport pydantic\n"),
    ("lazy pydantic inside a function", b"\ndef _lazy():\n    from pydantic import BaseModel\n    return BaseModel\n"),
    ("a product module that is not a member", b"\nfrom schedule_forensics.importers import mspdi\n"),
    ("the engine, lazily", b"\ndef _e():\n    import schedule_forensics.engine.driving_slack as d\n    return d\n"),
    ("tomllib (std-lib, 3.11+ only)", b"\nimport tomllib\n"),
    ("importlib.import_module('pydantic') (dynamic)", b"\nimport importlib\n_p = lambda: importlib.import_module('pydantic')\n"),
    ("__import__('pydantic') (dynamic)", b"\n_p = lambda: __import__('pydantic')\n"),
):
    mutated = dict(members); mutated[key] = members[key] + patch
    problems = pyz._import_problems(mutated)
    print(f"8 {'RED   ' if problems else 'BLIND '} reader gains {label}: {problems[:2]}")
