# ADR-0550 — The schedule import path, hardened: the DTD/entity check was a substring search a UTF-16 file walked past (the entity's text came back as the schedule's title), the converter search ran a program from any enclosing folder, MPXJ left byte copies of refused schedules in the system temp folder, and one undecodable byte escaped `parse_mpp` — four Law 1 defects reproduced red on `main` and closed

**Status:** Accepted · **Date:** 2026-12-02 · **Extends:** ADR-0008 (the XXE guard), ADR-0193 (MPXJ beside
the venv), ADR-0293 (the capability probe) · **Ships:** v1.0.304 (the wheel and the nine installers — v1.0.302 was this pull request's until #740 shipped
v1.0.303 first; LODESTAR is not touched — neither module is an archive member) · **Source of the findings:** LODESTAR 2.4's attack
agents (pull request #738, still open), out of that PR's scope; the operator's brief of 2026-12-02 ·
**Beside it in the same pull request:** ADR-0551 (the license metadata, at the operator's request)

## Context — what was measured on `main` @ `78685917` before the first edit

Every finding below was reproduced on a pristine worktree of `main`, in this container (Python 3.13.18 with
expat 2.9.0; 3.11.18 and 3.12.3 with expat 2.6.1; OpenJDK 21.0.13; the vendored MPXJ 16.2.0), before any code
changed. Two of the four were testimony when the brief arrived; both are measurements now.

### 1. The DTD/entity check — `importers/mspdi.py`

`parse_mspdi_text` searched the text for `<!DOCTYPE` / `<!ENTITY` and then called `ET.fromstring`. Every caller
decodes a file's bytes as `utf-8-sig` with `errors="replace"` (`parse_mspdi`, `mpp_mpxj.parse_mpp`, the web
upload `_parse_upload`), so a UTF-16 document with no byte-order mark arrives with a NUL after every ASCII
character, and the search finds nothing. Python re-encodes the `str` to identical bytes and declares them
UTF-8, but expat sniffs the first two bytes for UTF-16 regardless and parses the declaration.

| the declaration document, encoded as | `parse_mspdi_text` · `parse_mspdi` · `_parse_upload` on `main` |
| --- | --- |
| UTF-8, with or without a mark | refused by name |
| **UTF-16 LE / BE, no mark** | **read — `project_title == "EXPANDED BY THE ENTITY"`** |
| UTF-16 LE / BE with a mark | refused as malformed (the decode turns the mark into two U+FFFD) |

What the bypass does and does not give an attacker, measured: an **external** entity (`SYSTEM
"file://…/secret.txt"`) is NOT fetched — ElementTree reports "undefined entity" — so no file disclosure; an
**internal** entity's text is written into the schedule (a title, a task name: content that is not in the
file as displayed); a **billion-laughs** document is stopped only by expat's own amplification limit (expat
2.4 and later), after about 147 ms of expansion, as "malformed".

The brief cited `tests/reports/test_schedule_read.py::test_red_control_the_products_substring_test_lets_utf16_through`
as the repository pinning this behaviour. **That test is on pull request #738's branch, not on `main`** —
`main` had no test of it at all.

### 2. The converter search — `importers/mpp_mpxj.py::_mpxj_home`

It returned the first `tools/mpxj/classes/MpxjToMspdi.class` found in ANY enclosing folder of the installed
module. With the real converter missing, in a fake Windows venv, a fake POSIX venv and a fake checkout, a
`tools/mpxj` planted several folders up was returned and the capability said available. End to end: a
`MpxjToMspdi.class` compiled from a three-line marker program (`javac --release 17`) and planted that way
**ran, as the operator, with the operator's schedule path and the output path as its arguments**. The
documented layouts are two (the installer templates were read, not assumed): a checkout's `tools/mpxj`, and
`<root>/tools/mpxj` beside `<root>/venv` (`%LOCALAPPDATA%\ScheduleForensics`, `~/.local/share/ScheduleForensics`).

### 3. Where the JVM writes — `importers/mpp_mpxj.py`

`strace -f` on `parse_mpp` (real JVM, real MPXJ): MPXJ copies its input to `/tmp/mpxj<digits>.dat` (mode 0600)
— the JVM's default `java.io.tmpdir`, the system temp folder — and removes it after a good conversion.

| input | MPXJ | `/tmp/mpxj*.dat` afterwards |
| --- | --- | --- |
| a good `.mpp` (one-shot and batch) | converts | none |
| the first third of a real `.mpp` (431,786 B) | refuses (exit 2 / `ERR`) | **left — one-shot AND batch server; size and SHA-256 equal to the input** |
| the 512-byte OLE2 header + random bytes (66,048 B) | refuses | **left, a byte copy** |
| random bytes, an empty file | refuses before copying | none |
| `Large_Test_File.mpp`, the product's timeout killing the JVM | killed | **left (twice, under strace); timing-dependent: without strace the kill came before the copy** |

And where a JVM looks for its temp folder, measured with `-XshowSettings:properties`: a `-Djava.io.tmpdir` on
the command line beats `JAVA_TOOL_OPTIONS` and `JDK_JAVA_OPTIONS`, and **`_JAVA_OPTIONS` beats the command
line**; `TMPDIR` is ignored. A JVM forced to crash (out of memory with `-XX:+CrashOnOutOfMemoryError`) wrote
`hs_err_pid<N>.log` (180,563 B) into its **working directory**, carrying the full command line — the schedule's
path — though none of the schedule's 2,338 task and resource names.

### 4. Undecodable output — `importers/mpp_mpxj.py`

A fake JVM (a real process) writing `caf\xe9…` to stderr and exiting 2: on `main`, `parse_mpp` raised
**`UnicodeDecodeError`**, not `ImporterError` (`subprocess.run(text=True)` decodes strictly; the clause catches
`OSError` and `SubprocessError`). The batch server's reader thread died on one undecodable byte of stray stdout,
READY was never seen, and every file of the ingest fell back to a JVM of its own. **Scoped:** the web upload
loop catches `ValueError` — a `UnicodeDecodeError` is one — so the operator saw a codec message, not a crash;
the broken contract is `parse_mpp`'s and `load_schedules`'s ("raises `ImporterError`"). In passing: a timeout
was reported as "MPXJ runner failed to start: Command [the whole argv] timed out" — it had started.

## Decision

1. **The DTD/entity refusal is the keyword test AND expat's own document-type callback**
   (`mspdi._parse_document`). The keyword test (ADR-0008) stays first, unchanged; behind it the document is
   parsed by `xml.parsers.expat.ParserCreate(None, "}")` with `StartDoctypeDeclHandler` raising `ImporterError`
   in the same words, the C `ET.TreeBuilder` building the tree, `buffer_text = True`. The callback sees what the
   parser parses whatever the encoding — every entity, internal, external or parameter, can only be declared
   inside a document type — and a raising callback stops expat AT ONCE: the parse ends at the declaration's
   first byte (measured: byte 33 of a 30 MB document, under a millisecond, on 3.11, 3.12 and 3.13).
   ElementTree's own `target.doctype` hook does not stop it (378 ms and 463 ms to run on through the same 30 MB
   on 3.11 and 3.12), which is why the parser is driven directly. **The keyword test is kept** although the
   callback alone would refuse every declaration: hardening refuses more, never less — removed, it would READ
   documents this importer has always refused (a comment or CDATA section that spells `<!ENTITY`) — and
   LODESTAR's reader refuses exactly what this importer refuses, keyword test included (pull request #738, its
   lead's ruling G14). A `str` no encoder accepts (an unpaired surrogate) is now `ImporterError` too.
2. **The converter is used only where the operator put it** (`_documented_homes`, `_installer_root`,
   `_is_used_where_found`): `SF_MPXJ_HOME`; a checkout's `tools/mpxj` (this module in `<repo>/src/…`, the
   checkout's `pyproject.toml` present — CI installs editable, so this is how CI finds it); `<root>/tools/mpxj`
   when the module runs from `<root>/venv/{Lib | lib/pythonX.Y}/site-packages` and that venv's `pyvenv.cfg` is
   present. A filesystem root is never `<root>` (the installers never install there; on default Windows any
   signed-in user may create a folder at `C:\`). The not-found message now names the installer's place in a
   deployed venv (it named `venv\Lib\tools\mpxj`, the path ADR-0193's operator was shown). In a layout that is
   neither, the old fallback path (`<parent>/tools/mpxj`) is exactly the plantable one — a converter there is
   **refused by name**, not run (QC-3 caught this: restricting the walk alone would have reopened the hole
   through the fallback). **On POSIX** a converter another user could change is refused by name, its path and
   mode in the reason: the converter's own folders and the files the JVM loads from them must be writable by
   no one but their owner (root or this user); every folder above must be too, except that a sticky folder
   (`/tmp`) protects what it does not own; group write is trusted only for the user's own private group (a
   `002` umask with `USERGROUPS_ENAB` — Debian's relaxation of OpenSSH's `StrictModes`). As AMENDED below:
   judged as the kernel decides it — the primary groups of other accounts, POSIX ACLs, a link's real target
   with every folder above it, and everything `-cp classes:lib/*` may load — and the Java runtime that runs
   it, judged the same way and run at the real path that was judged (C5).
3. **Every JVM writes only into a private directory.** The one-shot JVM gets the per-file `sf-mpxj-*`
   directory `parse_mpp` already made (0700) as `-Djava.io.tmpdir` and as its working directory; the batch JVM
   owns an `sf-mpxj-jvm-*` directory for the session, removed by `close()` once the JVM has exited (and waited
   for after a kill, so a Windows file lock cannot keep it), and on the spawn's own failure path. Every path
   in the argv is absolute (the input, the output, `SF_JAVA`, the class path), because the working directory is
   no longer the caller's. `_JAVA_OPTIONS` naming `java.io.tmpdir` turns native `.mpp` off with a reason that
   says why — fail closed, as LODESTAR's bridge does — rather than be silently outranked.
4. **The JVM's output is decoded with replacement**: the one-shot `subprocess.run(…, errors="replace")`; the
   batch pipe is BYTES, its replies decoded as UTF-8 with replacement in the reader. Not `errors="replace"` on
   a text pipe: that would also have mangled a request whose path UTF-8 cannot carry, turning today's clean
   fallback to a one-shot JVM into a false "could not convert". A `TimeoutExpired` is its own message: "MPXJ
   did not finish converting X within N seconds and was stopped".
5. **The deployed install is checked where it runs.** `tools/installer/check_deployed_mpp.py` runs, with the
   deployed venv's own python, in both one-file legs of `installer-smoke.yml` (windows-latest, ubuntu-latest):
   the converter must be found beside the venv (unconditional), and, with Java 17+, a reference `.mpp`
   converted and a refused one leave no `mpxj*.dat` in the system temp folder.

## QC-3 — the plan's assumptions, attacked before the first edit

| # | the plan assumed | the attack | |
| --- | --- | --- | --- |
| 1 | the defence fails only for UTF-16 without a mark | 6 encodings × a declaration and a plain document, 2 routes | HELD (marked UTF-16 is refused as malformed — so is a legitimate one: open item 1) |
| 2 | the bypass is XXE (a file read) | an external entity naming a local file | FELL — never fetched; the harms are internal-entity content and the bomb |
| 3 | a raising doctype callback stops expat | byte index after the refusal on a 30 MB tail, 3 Pythons | HELD for `pyexpat`; FELL for ElementTree's `target.doctype` (runs on) — the design drives expat directly |
| 4 | a parser-level guard costs parse time | the 22,970,660-byte reference conversion, 5 runs each | FELL — faster: median 387 vs 517 ms (3.13), 791 vs 1,346 ms (3.11) |
| 5 | the hooked tree can differ from ElementTree's | tag, attributes, text, tail on all 35 tracked XML files + the reference; 6 malformed shapes | FELL — identical trees, identical messages (now a test) |
| 6 | restricting the search is enough | read the probe after the fallback | FELL — the fallback path is existence-checked; it is the plantable one in a non-layout → refuse undocumented converters |
| 7 | CI installs non-editable (a venv rule alone would do) | `ci.yml` | FELL — `pip install -e`, so the checkout rule is what CI uses |
| 8 | the installer layout is `<root>/venv` + `<root>/tools/mpxj` | `template.sh`, `template.ps1` | HELD |
| 9 | MPXJ's copy stays behind (testimony) | strace, real JVM, 5 inputs, one-shot / batch / timeout kill | HELD — and worse than reported: the batch server and a timeout kill leave it too |
| 10 | `-Djava.io.tmpdir` on the command line always wins | `-XshowSettings:properties` under each option variable | FELL for `_JAVA_OPTIONS` → refuse it; HELD for the other two |
| 11 | changing the JVM's working directory is free | relative `SF_JAVA` / `SF_MPXJ_HOME` / input under a new cwd | FELL — every argv path made absolute (now a test, batch included) |
| 12 | `UnicodeDecodeError` crashes the upload (testimony) | the upload loop's `except` | FELL as stated — it is a `ValueError` and is caught; the defects are `parse_mpp`'s contract and the dead batch reader |
| 13 | `errors="replace"` on the server's text pipe is the fix | what it does to the request writer | FELL — it would mangle an un-encodable path; the pipe went binary |
| 14 | an argv index shift is harmless | grep the tests | FELL — three files indexed `cmd[5]`, one pinned `argv[3]` / `argv[-2:]`; re-aimed to `cmd[-1]` and the new shape |
| 15 | the red control is on `main` (the brief) | `git show origin/main:` | FELL — #738's branch only; the compose check below is how it is handled |
| 16 | the keyword test should go once the callback exists (it only adds false refusals) | compose with #738's MOVED head, `8d37378b` | FELL — #738's lead ruled (G14) that LODESTAR refuses exactly what POLARIS refuses, keyword test included, and pinned the product's refusal of a spelled keyword; removing it turned 2 more of #738's tests red and would have READ documents this importer refused. Hardening narrows — it stays, the callback behind it |

## Verification

- **Red first, by name.** The new module `tests/importers/test_import_path_hardening.py` (91 tests) run against
  the pristine `src` of `main`: **47 failed, 44 passed**, each red for the reason its docstring names (the two
  real-JVM legs red because the real MPXJ's `.dat` copy of the refused file was in the watched temp folder).
  The 44 that pass on `main` are the no-regression pins (plain documents read in every encoding, a spelled
  keyword still refused, the malformed messages, the documented layouts found, a JVM that never starts or
  cannot be spawned) and the UTF-8 halves of the guard tests.
- **Mutation** — 34 single edits of the fix in a separate worktree, each matched exactly once, each run against
  the four importer test files: **32 killed, each by named tests**. The doctype callback removed (killed by the
  encoding, form, bomb and never-reaches tests); moved to entity declarations only (the forms test); the keyword
  test removed (`…keyword_anywhere…_is_still_refused`); no namespace processing (the corpus test); the old
  ancestor walk; the documented-place check, the filesystem-root rule, the POSIX venv depth; the writability
  check, the sticky exception dropped or widened, the user-private-group exception and each of its three
  conditions, the owner test; each `-Djava.io.tmpdir`, each `cwd`, each of the four `abspath` calls; strict
  decoding on either path; the timeout clause; the `_JAVA_OPTIONS` check; the batch directory kept at close or
  on a failed spawn. **Two survive, by design:** `buffer_text` off (an EQUIVALENT mutant — the builder joins a
  text run either way; it buys speed, not a different tree) and the wait after a kill (it exists for a Windows
  file lock no POSIX run can observe — UNVERIFIED). Two more survived the first round and taught something:
  the batch directory's removal could be deleted and every test still passed, because CPython's refcounting ran
  `TemporaryDirectory`'s finalizer the moment the product dropped the object — the tests were proving the
  garbage collector. The fake-JVM fixture now keeps every directory object alive, and both are killed.
- **Compose with pull request #738**, which moved during this work. On its head `8d37378b` (based on the same
  `main`) the patch applies cleanly; #738's own reader, slack, bridge and archive tests plus every importer test
  give **952 passed** on #738 alone and **1,043 = 952 + 91 new** with this patch, of which exactly **2** are
  red, by design: `test_red_control_the_products_substring_test_lets_utf16_through[UTF-16 little-endian, no
  mark]` and `[UTF-16 big-endian, no mark]` — the red control the brief named, pinning the defect fixed here.
  Retire it, or re-pin it by name as `parse_mspdi_text` REFUSING the document. #738 must also take the next free
  ADR number (this pull request uses 0550 and 0551; #739 holds 0547–0549).
- **The deployed install, measured both ways here (Linux).** The rebuilt tier-1 installer, smoke-installed into
  a scratch root, then `check_deployed_mpp.py` with the deployed venv's python: **exit 0** — the converter found
  beside the venv, `Hard_File.mpp` converted (142 tasks, Java 21), the refused copy gone. The same check against
  `main`'s 1.0.301 installer: **exit 1**, `MPXJ left a copy of the refused schedule in /tmp:
  ['/tmp/mpxj12623391501112044397.dat']` — the check can fail.
- **Existing tests re-aimed, not weakened:** `test_mpp_mpxj.py` (the fake converters write `cmd[-1]`; the
  walk-up test, renamed `test_mpxj_home_finds_the_installers_layout`, gives its fake venv the `pyvenv.cfg` every
  venv has), `test_mpp_capability_probe.py` (the argv pin states the new shape), `test_msp_views.py` (`cmd[-1]`).
  Every real-JVM test of those files passed here with no skip.

## Deliberately NOT done

- **`reports/pptx_read.py` and `reports/xlsx_read.py`** carry the same substring guard on BYTES and are bypassed
  by UTF-16 **with or without a mark** (verified: the entity's text came back from both `_parse_xml`); the
  workbook reader is reachable from POLARIS's own risk-register upload. Not fixed here: both are
  `LODESTAR.pyz` members, so a fix rebuilds the archive that the open #738 is also rebuilding. Logged as the
  next task, with this ADR's `_parse_document` as the model — and DONE since by ADR-0552 (#740, merged as
  `92d64277`, LODESTAR 2.2.2), which this pull request merged in.
- **Reading UTF-16 WITH a mark.** Refused as malformed before and after (the callers decode as UTF-8). Making it
  readable is a reading change, not hardening; the decode path is unchanged.
- **Java discovery** (`_find_java`) is unchanged: it walks no folders (explicit pins, `PATH`, the checkout's
  `tools/jre`, fixed system and user install roots). LODESTAR's G16 also refuses a Java another user can write;
  the brief named the converter, so the product's Java got no POSIX check here — measured by the audit
  (C5 in the amendment): a `java` owned by another account, named by `SF_JAVA`, was used. CLOSED by the
  amendment's C5: the Java the lookup finds is now judged and run at its real path. *(Corrected by
  ADR-0553, D3: the lookup's ORDER is unchanged, but the lookup itself no longer is — an `SF_JAVA` that is
  set is now the answer whether or not it is a file, and the probe refuses it by name when it is not; before,
  it was passed over in silence for `JAVA_HOME`, measured.)*
- **A heap dump turned on by the environment** (`-XX:+HeapDumpOnOutOfMemoryError` in `JAVA_TOOL_OPTIONS`, a
  dump path elsewhere) is not countered: `-XX:` flags are HotSpot's and the product supports any Java 17+.
  UNVERIFIED as a vector; the default writes into the working directory, which is now private.
- **The batch JVM's copies live until the ingest ends** (in its 0700 directory), not until the file is refused:
  sweeping the folder between requests would delete what MPXJ or POI might keep there.

## UNVERIFIED

- **Windows — measured since by CI, not here:** CI's installer-smoke on `f88d9771` MEASURED the Windows half on windows-latest: the deployed module under `venv\Lib\site-packages` found `D:\a\_temp\SFOneFile\tools\mpxj`, converted `Hard_File.mpp` (142 tasks, Java 21) and left no MPXJ copy in `%TEMP%` after a refusal (the private folder removed after the JVM exited); the Linux leg did the same on Python 3.14 / Java 25. Still UNVERIFIED there: the private directory's
  removal after a KILL (file locks; the wait after the kill is untested) and the premise that any user may create a
  folder at `C:\`.
- **macOS**, and expat versions other than 2.6.1 and 2.9.0.
- POSIX: a directory service that does not enumerate its accounts (SSSD's default) is not seen by the
  primary-group check; macOS ACLs are not read (see the amendment). The symlink item that stood here is
  closed by the amendment (C3).

## Amendment — 2026-12-02, after the audit of this pull request (the operator's ruling: close all four)

The decision's POSIX clause said "a converter another user could change is refused by name". An audit of
this pull request — prompted by the review finding on `_private_group` — found it **false in four
configurations**, each proven with the KERNEL before anything was written (a second uid, made with
`setgid`/`setuid` in a forked child, really did change the file or replace it) and each refused by the
judgment LODESTAR's bridge already made (pull request #738, `lodestar/mpp_bridge.py`). On `469e0b95` the
product called all four available:

| | configuration | kernel | `469e0b95` | now |
| --- | --- | --- | --- | --- |
| C0 | control: group-writable by the operator's own private group, nobody else | no one else can write | trusted | trusted |
| C1 | another account's PRIMARY group is that group (`useradd -g op eve`): no member list shows it (the review finding) | eve writes the class | **trusted** | refused |
| C2 | a POSIX ACL `user:<uid>:rw` on the class: the mode reads `rw-rw-r--` (the group bits ARE the mask) | that uid writes it | **trusted** | refused |
| C3 | the class is a symlink to a file the operator owns, in a folder another user owns | they replace the target by a rename | **trusted** | refused |
| C4 | a world-writable `lib/evil.JAR` — Linux's `lib/*` takes `.JAR` too (measured, JDK 21: a class only in it ran) | anyone writes it | **trusted** | refused |

**What changed** (`importers/mpp_mpxj.py`), the bridge's judgment ported with the product's semantics kept
(group write is trusted for the RUNNING user's private group, as before):

- `_private_group` also reads the password database whole: the group must be the primary group of no
  other account (C1). The name stays — a test patches it, and a renamed target would make that patch inert.
- `_others_can_write` reads the place's POSIX ACLs (`system.posix_acl_access`, and a folder's
  `system.posix_acl_default`) through the mask, as the kernel applies it: a named user, a named group
  other than the operator's private group, or "other" that may write is refused; with an ACL the mode's
  group bits are the mask, so the entries decide. An ACL that cannot be read, or bytes that are no
  POSIX ACL, vouch for nothing (C2).
- `_changeable_by_others` judges every target at its REAL path, a link followed as the JVM follows it,
  with every folder above it (C3), and the targets are everything `-cp classes:lib/*` may load
  (`_loaded_from`): every file and folder under `classes`, and every entry of `lib` whose name ends in
  `.jar` in any case — a FOLDER so named is a folder of classes (measured, JDK 21) — with everything
  under it (C4). A folder of the class path that cannot be listed is refused with its own reason
  ("cannot be read … cannot be vouched for"), not as "can be changed by another user".
- The refusal's advice names the ACL fix (`setfacl -b`) beside `chmod go-w`.

**How it was proven.** 22 new test cases, seen red on `469e0b95` exactly where predicted (13 refusals
failed; their 9 twins and the 91 earlier cases passed), green after; one of them sets a REAL ACL with
`setxattr` (it skips only where the file system keeps none — the fake-`getxattr` cases run everywhere).
Ten mutants of the new judgment — the primary-group read removed, ACLs never read, the default ACL
ignored, the mask not applied, a named group always trusted, links judged where they point from, `.jar`
matched case-sensitively, nothing under a folder walked, an unlistable folder passed, an unreadable ACL
read as none — each turned a narrow, named set of tests red, never the whole module. The four
kernel-proven trees, judged afresh by the fixed module: C0 trusted, C1–C4 refused, as the bridge judges
them.

**C5 — the Java runtime, judged too (the operator's request, the same day: "judge the product's Java
runtime like LODESTAR does").** Measured first: a `java` owned by another account (uid 2001), named by
`SF_JAVA`, was USED — the program that runs with the schedule in hand was never judged. Now
`probe_mpp_capability` judges the Java the lookup found exactly as the converter is judged (one loop,
`_first_changeable`): the program at its REAL path, then every folder above it — and refuses it by name
("the Java runtime at … is not used: … can be changed by another user … or set SF_JAVA to a Java that
is"). On POSIX the capability then carries that REAL path, so what runs is what was judged: a link
changed after the judgment changes nothing (LODESTAR's bridge runs its real path too, ruling G16). Two
choices made on purpose and said: a refused Java is NOT passed over for the next candidate (the bridge
tries the next unpinned one; the product names the one its documented order found, so which Java runs
never changes silently), and the Java's VERSION is not asked here (the bridge asks; the product's probe
stays spawn-free). Proven: 5 new cases red on `e6bf2078` (the program, its folder, a folder above, a
link into a world-writable folder; and the operator's own link — the LINK, not the real path, was in the
argv), green after; three mutants (the Java never judged; the found path run instead of the judged one;
the program judged without its folders) each caught by a narrow, named set; the kernel-proven tree (a
`java` owned by uid 2001) refused. Every test that faked the lookup with the bare string
`/usr/bin/java` now fakes it with a real stand-in file the test owns: a judged lookup that names nothing
is refused, so the string made those tests depend on the machine running the suite.

**C6 — every link on the way, judged (the operator's third request, the same day: "judge every link on the
converter's path").** Proven first: a jar that is a link to `<T>/srv/l/a.jar`, where `<T>/srv` is world-writable
(not sticky) and `l` is itself a LINK to a folder the operator owns, resolves to a safe real path — and the
judgment never judged `<T>/srv`, the folder holding the link in between; another uid really did swap `l` (kernel
proof, on a copy), and the product AND LODESTAR's bridge called it trusted. Now `_links_on_the_way` resolves each
path as the kernel does (component by component, each link's target in its turn, relative ones from their own
folder, `..` physical, at most 40 links), and `_first_changeable` judges every link it meets — its OWNER (another
user's link may be replaced by them, in a sticky folder too; a link's own mode means nothing) and its folder with
every folder above it — before the real path. It covers the converter's files, a pinned `SF_MPXJ_HOME` reached
through a link (the class path is built from the pinned path), and the Java runtime. Proven: 4 new tests red on
`f0d8a2bf` (a jar through a link in a world-writable folder; a pinned converter through one; a link another uid
owns in a sticky folder — root-only, it skips where the suite is not root; the walk itself against a chain with
relative, absolute and `..` links whose answer is known by construction), their 3 twins green; four mutants (links
never walked; a link's folder not judged; its owner not judged; a relative target read from the root) each caught
by a narrow, named set; the kernel-proven tree refused. LODESTAR's bridge carries the same walk in #738 (one
design; a test holding the two identical can land once both are on `main`).

**CI's own Java, judged (found on this pull request's first push of C5):** installer-smoke's `linux` leg on `f0d8a2bf`
refused its own converter — "the Java runtime at `/usr/lib/jvm/temurin-25-jdk-amd64/bin/java` is not used: … (`-rwxrwxrwx`)
can be changed by another user". GitHub's Ubuntu image ships that JDK binary world-writable; on a machine with more than
one account that is exactly the hazard C5 refuses, so the guard was right and the runner was not. The leg now gives
the tool a JDK only root can change before it runs (`sudo chmod -R go-w /usr/lib/jvm`) — the fix the refusal names. The same image broke `floor` and the `test` jobs (20 failed, 13 errors on `floor`) by two mechanisms, both reproduced locally with a `0777` `JAVA_HOME`: the real-converter tests (fixed by that `chmod` in `test` and `floor` too), and tests that faked `PATH` while `_find_java` reads `JAVA_HOME` first — now hermetic (`SF_JAVA` and `JAVA_HOME` removed for every test of `test_mpp_mpxj.py` and `test_msp_views.py`): 14 failures and 3 errors became 31 passed, the 3 that remain being the real-Java module fixture, which a world-writable JDK SHOULD fail.

**What it still does not do — said, not hidden:**

- **A directory service that does not enumerate its accounts** (SSSD's default) hides a primary-group
  sharer from `getpwall()` — UNVERIFIED, as in the bridge.
- **macOS:** `/usr/bin/java` is a launcher stub that picks a JDK when it runs; the stub is judged, the JDK it
  picks is not — UNVERIFIED (no macOS host).
- **macOS ACLs and Windows ACLs are not read** (Python reads Linux's extended attributes only; on Windows
  the documented layouts are the defence) — UNVERIFIED.
- A jar's manifest `Class-Path` is not followed (the vendored jars carry none).

## Consequences

- A schedule's text can no longer be authored by a document type in any encoding the importer reads; a bomb is
  refused at its declaration, before expat's own amplification limit is ever involved (measured on expat
  2.6.1 and 2.9.0).
- No program outside the documented layouts is run with a schedule in hand, and on POSIX none that another
  user could have changed. A non-standard install sets `SF_MPXJ_HOME`, and the reason says so.
- No copy of a schedule made by the converter outlives the conversion (one-shot) or the ingest (batch).
- `parse_mpp` raises `ImporterError` for every failure, and says "did not finish" for a timeout.
- v1.0.304: the wheel and the nine installers are rebuilt; LODESTAR stays as `main` has it, 2.2.2 (no member
  changed here).
