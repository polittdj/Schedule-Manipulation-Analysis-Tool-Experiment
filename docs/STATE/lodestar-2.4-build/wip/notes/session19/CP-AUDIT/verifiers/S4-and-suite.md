# S4-and-suite verifier notes (POLARIS CP audit, Section 4 + Section 7)

Started 2026-12-17 18:32 UTC. Checkout: /home/user/Schedule-Manipulation-Analysis-Tool-Experiment @ 16368b22.

## Operating constraint (binding)
Plan mode is active for this agent: no edits, no worktree, no scratch copies, no NOTES.md in the
scratch folder. This plan file is the only file written. Every executed check therefore runs
IN MEMORY against the read-only checkout:
- PYTHONPATH=<checkout>/src:<checkout>/tests, PYTHONDONTWRITEBYTECODE=1, pytest -p no:cacheprovider
- sandbox-fixes.patch is applied in memory (import hook serving patched source), never on disk
- .mpp is read with the product's parse_mpp (its converter temp file is the process's own, removed on exit)
This deviates from the task text ("git worktree add --detach" / "cp -r"); stated in the return.

## Result in brief (details in the Log)

- Section 7 numbers: all reproduced on the repo's own files (9 / 12 / 4 on main; 21 / 4 patched; four dirs 2678 passed + 2 xfailed on main, exactly the two F1 pins red under the patch).
- Section 4: every listed class is still open on main 16368b22 (ten strict-xfail reproducers XFAIL; no fixing commit; no repair unit run). Corrections to the audit's rows:
  - the V1 "finish a day early" row is A0923-CPM-027 (the SNET milestone UID 6077's spelling), needing CPM-001 as well - not CPM-001 alone;
  - UID 5669 is the register's N2 class (engine LATE, no gap in its pattern), not a placeholder gap; UID 7260 is exact in repo V2;
  - 6565 is 36 working days early, not 35; "89 downstream of 5307" is not reproduced (49 descendants, 39 off);
  - IMP-006 in the audit's own synthetic is 4 working days late (the lag is read as 6 working days).
- Started-subset method for CPM-002: consistent with the stored placeholder patterns on six of six started instances, but the claim that its rule 3 avoids the v1 breakage is not shown: v1 broke at `compute_cpm(duration_overrides=...)`, which the six rules do not address.
- Not in the audit: its patch turns four committed tests/audit reproducers red (CPM-023 / 026 / 038 / 039 preconditions) and leaves /driving-path's "0 days" counts disagreeing with the whole-day band.

## What the next session should carry (for the lead's plan)

1. F1 is not a two-test change: add tests/audit CPM-023 / 026 / 038 / 039 and the "0 days" copy on /driving-path to its scope; run tests/audit and tests/web before and after.
2. Keep the register's unit map: CPM-027 + U22 for the printed finish; U23 (unstarted) then a separate started-subset unit gated on the five SRA pins + UID 1489's pin + the all-ML equivalence; U47 for 5307; U29 / U31; U69 / U70.
3. For the report's SSI rows, the repo already holds what is needed for both versions: the two all-dependencies exports (zero-slack rows = the path). A V2 driving-path-only export does not exist in the repo.
4. Re-write the three audit tests that go red only because an attribute or helper is absent (F2 synthetic, F5 real x2) so their red is a behaviour red.

## The instrument (in-memory runner; extracted from this file and piped to `python -`)

Usage: `awk '/^#RUNNER-BEGIN/{f=1;next}/^#RUNNER-END/{f=0}f' <this file> | python - <main|patched> <audit|repo> <pytest args...>`

```python
#RUNNER-BEGIN
import functools, importlib.machinery as M, io, os, re, sys, tempfile
REPO = "/home/user/Schedule-Manipulation-Analysis-Tool-Experiment"
AUD = "/tmp/claude-0/s/288750596897/scratchpad/cpaudit"
mode, kind, args = sys.argv[1], sys.argv[2], sys.argv[3:]
sys.dont_write_bytecode = True
sys.path[:0] = [REPO + "/src", REPO + "/tests"]
PATCHED = {}
def _apply(patch_text):
    files, cur, lines, i = {}, None, patch_text.split("\n"), 0
    while i < len(lines):
        l = lines[i]
        if l.startswith("--- a/"):
            cur = files.setdefault(l[6:].split("\t")[0], []); i += 2; continue
        m = re.match(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", l)
        if m:
            old_len, new_len = int(m[2] or 1), int(m[4] or 1)
            body, o, n = [], 0, 0; i += 1
            while o < old_len or n < new_len:
                b = lines[i]; i += 1
                if b.startswith("\\"): continue
                tag, txt = (b[:1] or " "), b[1:]
                o += tag in " -"; n += tag in " +"
                body.append((tag, txt))
            cur.append((int(m[1]), body)); continue
        i += 1
    out = {}
    for rel, hunks in files.items():
        path = os.path.realpath(os.path.join(REPO, rel))
        src = open(path, encoding="utf-8").read().split("\n")
        res, pos = [], 0
        for start, body in hunks:
            res += src[pos:start - 1]; pos = start - 1
            for tag, txt in body:
                if tag in " -":
                    assert src[pos] == txt, f"patch context mismatch {rel}:{pos + 1}: {src[pos]!r} != {txt!r}"
                    pos += 1
                if tag in " +": res.append(txt)
        out[path] = "\n".join(res + src[pos:])
    return out
if mode == "patched":
    PATCHED = _apply(open(AUD + "/sandbox-fixes.patch", encoding="utf-8").read())
    _gc, _gd = M.SourceFileLoader.get_code, M.SourceFileLoader.get_data
    def get_code(self, fullname):
        p = os.path.realpath(self.get_filename(fullname))
        if p in PATCHED: return compile(PATCHED[p], p, "exec", dont_inherit=True)
        return _gc(self, fullname)
    def get_data(self, path):
        p = os.path.realpath(path)
        return PATCHED[p].encode("utf-8") if p in PATCHED else _gd(self, path)
    M.SourceFileLoader.get_code, M.SourceFileLoader.get_data = get_code, get_data
import schedule_forensics, schedule_forensics.engine.cpm as _cpm, schedule_forensics.engine.driving_slack as _ds
import inspect
print("RUNNER mode=%s import=%s patched_files=%d display_dates=%s strict_F1=%s" % (
    mode, schedule_forensics.__file__, len(PATCHED), hasattr(_cpm, "display_dates"),
    "slack_minutes <= 0" in inspect.getsource(_ds._classify)), flush=True)
class AuditData:
    """Feeds the audit test's real-file tests from the repo's own files, nothing on disk."""
    MPP = {"V1": REPO + "/00_REFERENCE_INTAKE/mpp/Large Test File.mpp",
           "V2": REPO + "/00_REFERENCE_INTAKE/mpp/Large Test File2.mpp"}
    def __init__(self):
        import openpyxl
        def rows(f):
            wb = openpyxl.load_workbook(io.BytesIO(open(REPO + "/00_REFERENCE_INTAKE/ssi/" + f, "rb").read()), read_only=True, data_only=True)
            return [["" if c is None else str(c) for c in r] for r in wb.worksheets[0].iter_rows(values_only=True)]
        v1 = rows("Large_Test_File_UID_152_Directional_Path_Analysis_2026-7-8-8-45-50.xlsx")
        v2 = rows("Large Test File2 UID_152_Directional_Path_Analysis_All_Dependicies_SSI_2026-7-15.xlsx")
        v2 = v2[:1] + [r for r in v2[1:] if float(r[6].replace("days", "").replace("day", "")) <= 0]
        self.ssi = {"V1_ssi.txt": "\n".join("\t".join(r) for r in v1) + "\n",
                    "V2_ssi.txt": "\n".join("\t".join(r) for r in v2) + "\n"}
        print("RUNNER ssi rows V1=%d V2=%d (V2 = zero-slack rows of the all-dependencies export)" % (len(v1) - 1, len(v2) - 1), flush=True)
    def pytest_collection_modifyitems(self, items):
        for it in items:
            mod = it.module
            if mod.__name__.endswith("test_polaris_cp_audit") and not hasattr(mod, "_fed"):
                from schedule_forensics.importers import parse_mpp
                mod._fed = True
                mod._load = functools.cache(lambda v: parse_mpp(self.MPP[v]))
                ssi = self.ssi
                def fake_open(path, *a, **k):
                    b = os.path.basename(str(path))
                    return io.StringIO(ssi[b]) if b in ssi else open(path, *a, **k)
                mod.open = fake_open
import pytest
with tempfile.TemporaryDirectory(prefix="s4-verifier-") as tmp:
    os.environ["TMPDIR"] = tmp; tempfile.tempdir = tmp
    base = ["-p", "no:cacheprovider", "--basetemp", tmp + "/bt"]
    if kind == "audit":
        os.environ["POLARIS_SRC"] = REPO + "/src"; os.environ["POLARIS_AUDIT_DATA"] = "<in-memory>"
        os.chdir(AUD)
        rc = pytest.main(base + ["-c", AUD + "/pytest.ini", "--rootdir", AUD, AUD + "/test_polaris_cp_audit.py"] + args, plugins=[AuditData()])
    else:
        os.chdir(REPO)
        rc = pytest.main(base + args)
print("RUNNER exit", int(rc), flush=True)
#RUNNER-END
```

## Log
- 18:36 repo V1 `Large Test File.mpp`: status 2025-02-07 17:00, 2,126 tasks / 2,702 links, 1,723 non-summary; V2 `Large Test File2.mpp`: 2025-03-10 17:00, 2,125 / 2,698, 1,722. Title "Longstar Master IMS" both. Stored FinishDate 2028-09-29T08:00 / 2029-04-20T09:39 = the docx Table 0. Repo saves: Revision 1, LastSaved 2026-07-15 (docx: rev 9 / 14, saved 2026-12-11 / 2026-08-06) -> same schedules, different saves; hash difference explained.
- Options both files: HonorConstraints 1, CriticalSlackLimit 0, MultipleCriticalPaths 0, SplitsInProgressTasks 1, ScheduleFromStart 1; LagFormat only 7; ALAP 0; V1 constraints SNET 84 / MSO 1 / FNET 1, V2 none.
- SSI in repo: V1 76-row driving export `ssi/Large_Test_File_UID_152_..._2026-7-8-8-45-50.xlsx` (Project col = Large_Test_File); V2 has NO 60-row driving export, only the 783-row all-dependencies export (every row labelled Path 01); its zero-slack rows = 60; 906 / 7447 / 7406 = 0.2083 / 0.6771 / 0.7896 d (100 / 325 / 379 min).
- Section 4 on repo files (HEAD): V1 6565 engine 2025-03-11 17:00 vs stored 2025-04-30 17:00; 7262 3 wd early; 5376 4 wd early both files; 5669 LATE 7 wd (V1) / 27 wd (V2); 7260 1 wd early V1, EXACT in V2; V2 5307 engine 2026-05-21 14:18 vs stored 2026-05-22 15:08:12; 6880/6881/168 1,490 wall-min early.
- 18:39 audit test file, main (in memory, repo files, V1 = 76-row SSI export, V2 = 60 zero-slack rows of the all-deps export): **9 failed, 12 passed, 4 xfailed** = audit. Patched (4 files patched in memory): **21 passed, 4 xfailed** = audit.
- 18:40-18:50 repo suite tests/engine tests/importers tests/model tests/parity on MAIN with fastapi: **2678 passed, 2 xfailed** (both xfails tests/importers/test_xer_encoding.py ADR-0559 residual), 0 failed, 0 skipped, 595 s.
- 18:54-19:03 same four dirs PATCHED (in memory, 4 files; display_dates present): **2 failed, 2676 passed, 2 xfailed**, 544 s. The only differences vs main: tests/engine/test_driving_slack.py::test_subday_slack_is_driving_like_ssi_displays_it (UID 2, 30 min: SECONDARY, not DRIVING) and tests/engine/test_driving_slack_daygrid.py::test_ragged_span_chain_stays_on_the_driving_path (UID 1 carries 120 min, not the audit's "one hour"). Same xfails. (Runner's `strict_F1` probe line is a bad instrument - inspect.getsource reads the disk file - ignore it; the two red pins and display_dates=True are the proof the patch was live.)
- 7 modules in the four dirs import fastapi / web (test_actual_start_disclosure, test_aft_formula_audit, test_import_path_hardening, test_mpp_capability_probe, test_xer_encoding, test_xer_under_an_mpp_name, parity/test_ssi_path_page_slack) = the audit's "7 modules not collected".
- 19:04 tests/audit on MAIN: **25 passed, 103 xfailed**. All ten Section-4 reproducers XFAIL (strict, raises=AssertionError): cpm_001, cpm_002, cpm_027, cpm_029, cpm_048, cpm_049, cpm_050, cpm_051, imp_006, imp_007.
- 19:07 tests/audit PATCHED: **4 failed, 25 passed, 99 xfailed**. The four are PRECONDITION failures (the reproducers' premises rest on the whole-day driving rule), which the audit never saw (it could not import fastapi):
  - cpm_023: "a no-negative trace mis-counts its 0-day band" - /driving-path's '0 days' surfaces (tiers take, 'Critical / driving' column, trend 'Driving (0d)', /api/driving-path) now count strict-zero while the band is whole-day: Hard_File 8, Hard_File_updated3 38.
  - cpm_026: "323 is no longer on 321's driving path (fuse_hardfile/Hard_File)" (479 min of slack).
  - cpm_038: "the stated re-solve no longer moves 411's tier".
  - cpm_039: "subday's on-path rows moved: [2, 3], want [1, 2, 3]".
- V1 finish carrier = UID 6077 (SNET 2028-09-29 08:00 milestone): engine offset 1378560 = the stored instant's offset; project_finish_wall = 2028-09-28 17:00. So printing the wall (CPM-001 / U22) still prints 09-28: the row is CPM-027's.
- SSI all-dependencies exports (repo, ssi/ ... All_Dependicies_SSI_2026-7-15.xlsx): start AND finish equal the repo files' stored dates 783/783 (V1) and 783/783 (V2). SSI zero-slack sets: V1 76 (= the 76-row export's UID set), V2 60, shared 60, left 16, joined 0, volatility 21.1 % - the report's headline path numbers from SSI alone, no POLARIS.
- 19:09 started tests/web tests/reports tests/exhibits tests/ai PATCHED (background) to size the blast radius the audit could not see.
- 20:01 tests/web tests/reports tests/exhibits tests/ai PATCHED: **5 failed, 5183 passed, 4 skipped**, 3095 s. The five (test_onepager_caption_browser [3] and [40], test_r10_performance_contract::test_panelkit_click_drives_a_performance_tile[jarvis], test_pdf_export pdfdetach x2) fail with IDENTICAL messages on MAIN (re-run 20:03, 5 failed 1 passed) -> this box's browser / pdfdetach, not the patch. Patch-attributable failures in those four dirs: 0. Main was not run in full over them.
- 20:04 checkout: git status empty, HEAD 16368b22, no file newer than 18:30 in the tree or in cpaudit; no temp folder left behind.
- Census: manual task = UID 6150 (100 % milestone) both files; in-progress 108 / 92; task-level leveling delay > 0: V1 **7**, V2 12 (audit table says V1 0).
- V1: 17 mismatching logic descendants of {6565, 7262, 7265, 7260, 5376, 5669} (10 without 5669) = the audit's "17 inherit".
- V2: 5307 has 49 logic descendants; 39 print a start/finish >= 1 min off stored (19 at -1,490 wall min). The audit's "89 downstream" NOT reproduced. Register: cone = 162 activities any field / 26 finishes / 160 TS / 104 LF per LTF2 input.
- 6565 V1: engine 36 working days early on calendar 3 (weekday count Mar 12..Apr 30 = 36; no exception in the window), audit says 35.
- 5669: engine LATE (7 wd V1, 27 wd V2), placeholder Type-1 pattern has no interior gap: register class N2 ("mechanism UNVERIFIED"), not the CPM-002 placeholder-gap mechanism. 7260 exact in repo V2.
- IMP-006: LagFormat 8 and 7 import the same lag_minutes 2880, no note; audit's own synthetic: B finishes 2027-01-13 17:00 vs 2027-01-07 17:00 = 4 wd late (the "6 wd" is the register's reproducer). IMP-007: ALAP imported ASAP, early dates, TF 1440, import_notes ().
- git log: no src/engine|importers|model commit since fac57735 touches these classes (only Java lookup / XER decoder / import hardening); REPAIR-PLAN untouched since 2026-09-30; HANDOFF names none of U22/U23/U29/U31/U47/U69/U70 -> all still queued.
- U23 v1 (started tasks) REJECTED: REPAIR-PLAN:3440 "13 tests moved, including 5 SSI SRA parity pins (test_sra_ssi_oracle_uid152.py::test_all_ml_reproduces_compute_cpm_on_a_progressed_file 1447808 != 1849351, the SSI distribution, the OAT row, the weighted histogram, the per-risk row) and UID 1489's out-of-sequence pin - the SRA's remaining-duration override re-applied gaps the record had consumed". Seam = compute_cpm(duration_overrides=...) where an override on a started task IS a remaining duration (cpm.py:2244-2251, sra._ml_minutes).
- V1 project finish: project_finish_wall = axis = 2028-09-28 17:00; file 2028-09-29 08:00 -> this is register row A0923-CPM-027 ("LTF UID 6077 and the finish 2028-09-28 17:00 for 09-29 08:00"), NOT CPM-001's mechanism (pages ignoring project_finish_wall).
