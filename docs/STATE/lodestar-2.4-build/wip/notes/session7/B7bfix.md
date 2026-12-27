# B7bfix — the bridge's Java lookup: the twin test, three more tests, and D-L1 (builder notes; written as I go)

Worktree W=/tmp/claude-0/s/145695053445/scratchpad/build/wt/B7bfix (detached 9c7c25f4, clean at start).
Scratch  S=/tmp/claude-0/s/145695053445/scratchpad/build/scratch/B7bfix
Owned: src/schedule_forensics/lodestar/mpp_bridge.py (item 5 ONLY), tests/lodestar/test_lodestar_mpp_bridge.py.
No predecessor notes existed (fresh start).

## Log
- 21:11Z (date -u) start. Read COMMON-S7.md, the brief, this session's B7b-verify.md (whole), A172's B7b-verify.md (whole),
  the builder's B7b.md (whole). HEAD 9c7c25f4, `git status --short` empty.
- Import proof: `cd $W; PYTHONPATH=$W/src python -c "import schedule_forensics as s; print(s.__file__)"`
  -> /tmp/claude-0/s/145695053445/scratchpad/build/wt/B7bfix/src/schedule_forensics/__init__.py (inside the worktree).
- 21:13Z-21:19Z READ (whole): src/schedule_forensics/lodestar/mpp_bridge.py (1,608 lines), src/schedule_forensics/importers/mpp_mpxj.py
  (1,218 lines, READ-ONLY reference), the bridge test file's header/fixtures (Machine, Spy, fake java), R10/F5/F2/B7b groups
  (l.1689-2460), G22's twins (l.842-881, 4556-4640), the child-process LODESTAR helper (l.2862-2968); lodestar/intake.py (whole),
  lodestar/__main__.py main(); server.py's reply/encode sites (l.302-306, 423-425, 725, 801); CONTRACT G15/G16/G22;
  the verifier's mutants.py + run_mutants.py + law1/serve_probe.py ($B/scratch/B7b-verify/). A172's scratchpad
  (/tmp/claude-0/s/860729141718) is GONE: PX1-PX4 and MV20 are re-created from A172's descriptions (definitions below).
- Blobs at HEAD 9c7c25f4 (git rev-parse): bridge 037b5260, bridge tests 633a4497, product 14b9d5ac = the blobs both verifiers
  reviewed (`git diff --stat 0fa9be0a 9c7c25f4 -- <the three>` empty). Archive blob 354d2b12 (B10fix/B11 rebuilt it since).
- 21:20Z BASELINE (untouched worktree): `cd $W; PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$W/src python -u -m pytest
  tests/lodestar/test_lodestar_mpp_bridge.py -q -p no:cacheprovider -rs` -> "263 passed in 53.97s" (log $S/logs/baseline-bridge.log).
- 21:21Z `PYTHONPATH=$W/src python tools/lodestar/build_lodestar.py --check` -> "lodestar/LODESTAR.pyz is current (1,649,073 bytes)".

## Item 5 (D-L1) — REPRODUCED FIRST through the real server, untouched tree (21:21Z)
Probe $S/probe/serve_probe.py (mine; after the verifier's): LODESTAR's own main(["--no-browser","--no-shortcut","--port","0"]) run from
the worktree's SHIPPED archive ($W/lodestar/LODESTAR.pyz — console proves it), child env = exactly PYTHONDONTWRITEBYTECODE, HOME,
TMPDIR + the settings given as BYTES; ONE patch in the launcher (mpp_bridge._POSIX_ROOT -> an empty folder: hides /usr/lib/jvm);
upload = the reference Project5.mpp, loopback only, a system-picked port.
cmd: `cd $S/probe; python serve_probe.py <label> python pyz:$W/lodestar/LODESTAR.pyz $W/00_REFERENCE_INTAKE/mpp/Project5.mpp VAR=... `
| label | settings | POST (JSON) | form POST, GET #1, GET #2 | what is said |
|---|---|---|---|---|
| pristine-plain | PATH=bin:. JAVA_HOME=jdk | 200 | 303, 200, 200 | "... Passed over: JAVA_HOME (jdk); PATH (bin, .) — ..." ONE line (control) |
| pristine-nonutf8 | PATH=$'caf\xe9:bin' | **500** "LODESTAR hit an unexpected error." | 303, **500**, 200 | the refusal is LOST |
| pristine-newline | PATH=bin JAVA_HOME=$'jdk\nINJECTED: second line' | 200 | 303, 200, 200 | toast.text is TWO lines: "JAVA_HOME (jdk<LF>INJECTED: second line)" |
| pristine-pin-nonutf8 | LODESTAR_JAVA=$'caf\xe9' | **500** | 303, **500**, 200 | (the pins: same class, PRE-EXISTING) |
| pristine-pin-newline | LODESTAR_JAVA=$'nowhere\nX' | 200 | 303, 200, 200 | "LODESTAR_JAVA points to <wd>/nowhere<LF>X, which is not a Java program; ..." TWO lines |
Mechanism (executed on 3.13.18 and 3.10.20): os.environ gives b'caf\xe9' as 'caf\udce9' (PEP 383); `'caf\udce9'.encode("utf-8")` and
`json.dumps(..., ensure_ascii=False).encode("utf-8")` (server.py:725/801; the page: :306) raise UnicodeEncodeError "surrogates not
allowed" -> the handler's catch-all -> 500. str.isprintable() is False for "\n", "\udce9", "\xa0", " "; True for "\\", "é", "—".
