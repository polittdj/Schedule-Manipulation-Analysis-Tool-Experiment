# CONV-A RETURN (attacker, lane CONV; Opus 5.5; 2026-12-11 ~16:21Z) — status FINDINGS (no premise fell in a way that reopens the design)
Detail: notes/CONV-A.md (CONV-ATTACK.md points there).

RE-MEASURED BY MY OWN CODE (58 conversions, JDK 21; reader = T's archive 31b29c4d, Python 3.10 -I)
- Vendored: TPD>0 in 29/29; July: 0/29. July XML == vendored minus every TimephasedData on 29/29.
  C': new 5,340 shaded / 166 stopped / 4 withheld; July 5,510 / 0 / 0 -> 170 silent bars. Matches M3.
- Five committed classes (M2) confirmed; the 23 branch heads hold no other class. The installer manifest equals T's tools/mpxj
  (28/28 files).
- Pin prototype: vendored, symlinked folder, git-archive/zip (autocrlf) -> MATCH; July, swapped jar, .JAR, a folder-jar,
  an extra class, a hidden .jar -> REFUSE. Hashing takes 16-37 ms.

FELL / LIMITS
- P3 FELL as worded: -Xbootclasspath/a in JAVA_TOOL_OPTIONS (or _JAVA_OPTIONS, JDK_JAVA_OPTIONS) makes the JVM load the OLD class
  that the pin never hashed (-verbose:class shows it). Every such run failed loudly; no silent route found. This is the
  bridge's existing named limit, so README must not claim more.
- P1 holds only for MPP14: all 29 committed files are MPP14. No MPP8/9/12 has been measured.
- P7 refined: `javac --release 17` reproduces db634566 byte for byte; setup.sh's javac (no --release) gives a major-65 class,
  which is refused.
- NOTE L5: an incomplete older converter beside the pyz still blocks a matching one later in the search (loud).
- P9 risk: the file card reads OnePagerDoc; no page-only seam for each slot exists.
- 3.10 trap: hashlib.file_digest does not exist there.

NOT RE-RUN: M4 (restore), M5 (POLARIS), the page/server route of M1 (shown at the reader level instead).
UNVERIFIED: Windows (case, ACL-less TOCTOU, AV timing), older .mpp formats, the operator's file.
