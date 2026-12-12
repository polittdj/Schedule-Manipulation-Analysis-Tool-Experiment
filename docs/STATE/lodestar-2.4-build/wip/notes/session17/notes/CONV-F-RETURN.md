# CONV-F RETURN (fold, lane CONV; Opus 5.5; 2026-12-11 ~16:30Z) — status DONE (design folded; nothing built)
Output: notes/CONV-DESIGN-v2.md. Detail: notes/CONV-F.md.

VERDICT: v1's design (iv) STANDS — a strict sha256 pin on the 25 files the JVM loads, plus naming the converter on the page
and the console. None of the 14 premises fell in a way that reopens it.
- P3 FELL as worded: Java options set in the environment (-Xbootclasspath/a) load a class the pin never hashed. Every such
  run failed loudly. It is restated, with a README limit, and Q10 asks whether to refuse these options (I recommend NO).
- Narrowed: P1 is measured on MPP14 files only (Q11). P4: the gap between hashing and Java loading the files also covers the
  `java -version` run (Q13). P7: setup.sh's build is refused, but `javac --release 17` reproduces the pinned class (Q12,
  POLARIS backlog). P10: L5 (an earlier broken folder still stops the search) is kept on purpose and pinned by T10 (Q3b).
- P9 RESOLVED by reading the tree: there IS a page-only seam. `OnePagerDoc.schedule` (compare=False, repr=False) is the held
  Schedule that `unshaded_named` already uses; the digest hashes the uploaded bytes. Builder's map risk:
  `asdict(CompareDoc)` in `compare_json`.
- EXECUTED: one conversion under strace -> connect() only to AF_UNIX nscd, no AF_INET connections. The google.com proxy
  refusals came from another chain's full Chromium, not from the converter.

Questions for the lead: Q1-Q13 in v2 §7. Q1-Q9 are carried over; Q3b and Q10-Q13 are new. Each has a recommendation.
UNVERIFIED: Windows; MPP8/9/12; -javaagent / --patch-module routes; the operator's file; POLARIS CPM/EVM under July; M4/M5
not re-run by the attacker; network use of the census's Python processes.
