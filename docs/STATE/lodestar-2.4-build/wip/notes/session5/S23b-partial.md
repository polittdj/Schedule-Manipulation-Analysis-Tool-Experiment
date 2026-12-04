# S23b — notes (the bridge's three leftovers from R10: F5, F1, F2 — red first)

Checkout: the MAIN tree, /home/user/Schedule-Manipulation-Analysis-Tool-Experiment, HEAD 0c431923.
Owned: src/schedule_forensics/lodestar/mpp_bridge.py, tests/lodestar/test_lodestar_mpp_bridge.py.
Scratch B = /tmp/claude-0/s/681654402863/scratchpad/build/S23b
  B/orig/      the two owned files as at HEAD (module sha256 2e99c92d…, test file 14d609d5… — S23's
               "final bytes", so HEAD carries exactly what S23 handed over)
  B/tree/      `git archive HEAD` of src, tests/conftest.py, tests/lodestar, the golden, tools/mpxj,
               tools/lodestar, Project5.mpp, pyproject.toml — the SANDBOX: every red run, the
               mutation campaign and the development happened here (PYTHONPATH=B/tree/src), the
               main tree's two files were written once, at the end
  B/probes/, B/out/, B/mut/

STATUS: IN PROGRESS — see the last section for the exact next step.

## 1. Testimony re-run (S23's probes, on HEAD's module in B/tree) — both findings REPRODUCED

- F5: `python -I S23/probes/probe4_windows_roots_on_posix.py B/tree/src` -> B/out/s23_probe4_rerun_pristine_py313.txt:
  the seven roots are not absolute on POSIX; a working folder holding `C:\Program Files\Java/jdk-21/bin/java.exe`
  -> "the planted java was started: ['-version']", capability available with THAT java.
- F1: `python S23/probes/probe3_real_jvm_today.py --src B/tree/src --mpxj B/tree/tools/mpxj` ->
  B/out/s23_probe3_rerun_pristine_py313.txt: absolute LODESTAR_JAVA, working folder gone ->
  "LODESTAR_JAVA points to /usr/lib/jvm/java-21-openjdk-amd64/bin/java, but its version could not be read
  (it printed no version) … Correct or remove that setting."

## 2. F1's premises, measured on the REAL JVM (OpenJDK 21.0.13.1; B/probes/p2_version_question_folder.py
##    -> B/out/p2_py313.txt, p2_py310.txt: identical under Python 3.13.18 and 3.10.20)

- a. `java -version`, no cwd=, the working folder gone: exit 1, "java.lang.Error: Properties init: Could not
  determine current working directory."
- b. the same with cwd=<the java's own folder>, the parent's folder still gone: exit 0, the version banner.
- c. a JVM LOOKS in its working folder when it starts: with a `.hotspotrc` there it prints "OpenJDK 64-Bit
  Server VM warning: .hotspotrc file is present but has been ignored. Run with -XX:Flags=.hotspotrc to load
  the file." (a product build ignores it; the file IS looked for). So the folder a Java is asked in is a
  place the JVM reads — today the operator's working folder, whatever is in it.
- d. subprocess.run(cwd="") and cwd=<a folder that is not there> raise FileNotFoundError (fail closed).
- e. a relative JVM log file (JAVA_TOOL_OPTIONS=-Xlog:gc:file=gc.log): from a writable working folder the
  JVM answers and LEAVES gc.log there (today: in the operator's working folder, at every capability());
  from one it cannot write (/sys) it does not start ("Could not create the Java Virtual Machine", exit 1).

(sections 3 onward are written as the work goes)
