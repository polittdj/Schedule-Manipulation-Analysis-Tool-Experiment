# ADR-0553 — The product's converter and Java are judged and run as ONE path (D3, D6–D9, D15): the JVM was given what the probe never judged — a folder the class path splits, a `lib` with no jar, a pin read through a link by one check and as written by the next, a relative pin resolved again at every start, a Java resolved after its judgment — five measured on `main` running or loading code nobody judged, and a sixth, an `SF_JAVA` passed over for another Java in silence; each closed as LODESTAR's bridge closes it, and the regression the first fix brought in (R10) closed red-first · v1.0.305

**Status:** Accepted · **Date:** 2026-12-02 · **Extends:** ADR-0550 (decision 2 and its amendment, C5–C6) ·
**Corrects:** one bullet of ADR-0550's "Deliberately NOT done" (Java discovery), in place · **Ships:** v1.0.305 (the
wheel and the nine installers; LODESTAR is not touched — `importers/mpp_mpxj.py` is not an archive member, 2.2.2
stays) · **Source of the findings:** a read-only reconcile in LODESTAR 2.4's session 3 (pull request #738, branch
`claude/nice-fermi-vwsjau`, recorded in its `docs/STATE/lodestar-2.4-build/NEXT-SESSION.md`); the operator asked for
the fix in that session

## Context — what the reconcile found, and what was measured on `main` @ `b5c6aae5`

ADR-0550 and its amendment (C1–C6) ported the judgment of LODESTAR's bridge (`lodestar/mpp_bridge.py`, #738) into
`importers/mpp_mpxj.py`: everything the JVM may load from the converter judged at its real path with every folder
above it, every link on the way judged, the Java judged and run at its real path. What it judged, it judged right.
#738's session 3 then paired the 17 judgment functions of the two modules, listed 15 behavioural differences and
sent a skeptic to each one outside the three stated on purpose; **five product holes** survived (D6, D7, D8, D9,
D15), plus D3, and that session's lead re-ran D6, D7 and D8. In the five, the JVM was given something the judgment
never covered; in the sixth (D3) the operator's own pin was passed over for another Java without a word. In each,
the bridge already refuses, or judges and runs one path.

Every hole was measured END TO END here before a line changed, and again on this tree: the real JVM (OpenJDK
21.0.13.1, Ubuntu 24.04's package), the vendored converter (MPXJ 16.2.0, copied), the reference `Hard_File.mpp`;
a wrapper on `_first_changeable` recorded what the judgment judged, and the JVM's own class-load log
(`-Xlog:class+load`) or a planted program that writes a file recorded what loaded or ran. `<T>` is a fresh scratch
folder.

| | the configuration | `b5c6aae5` (measured) | this tree (measured) |
| --- | --- | --- | --- |
| D6 | `SF_MPXJ_HOME=<T>/odd:dir/mpxj` — Java splits a class path on `os.pathsep`, so `<T>/odd` is an entry of its own | available; a `MpxjToMspdi.class` planted in `<T>/odd`, never judged, **ran with the schedule's path** | refused by name |
| D7 | the converter's `lib` a link to `<T>/later`, which does not exist at the probe | available (a `lib` that is no folder was left out of the judgment); within ONE ingest `<T>/later` was made after the probe, world-writable, with the jars — the next file **converted (142 tasks) with MPXJ loaded from `<T>/later`** | refused: incomplete |
| D8 | `SF_MPXJ_HOME=<T>/t/l/../m`, `l` a link to `<T>/s/sub` | the existence check and the judgment read it THROUGH the link (`<T>/s/m` judged), the class path as written (`<T>/t/m`, never judged): **the JVM loaded MPXJ from `<T>/t/m/lib`, world-writable — 142 tasks** | `<T>/t/m`, the one folder, judged — refused while its `lib` is world-writable, used when it is the operator's |
| D9 | `SF_JAVA=<T>/t/l/../m/java`, `<T>/t` world-writable; the link repointed the moment the judgment returned | the JDK's `java` judged (read through the link); the real path resolved AGAIN at the end of the probe, so the capability carried `<T>/e/m/java` — **and that program ran** | read as written (`<T>/t/m/java`: no such file) — refused by name |
| D15 | `SF_MPXJ_HOME=conv`, relative; probed in `A`, the working folder changed to `B` within the ingest | the capability kept `conv` and the class path was resolved again at the next start — **a class planted in `B/conv` ran** | the capability holds `<A>/conv`; the file converted; nothing in `B` ran |
| D3 | `SF_JAVA` a path to nothing, or a folder; `JAVA_HOME` a JDK | available with **`JAVA_HOME`'s Java** — the pin passed over without a word (ADR-0550: which Java runs never changes silently) | refused by name, both |

**Scoped:** each hole needs a configuration someone made — a pin, a link, a folder name, a working folder that
changes — and, for D6–D9 and D15, a place another account can write. None is reachable from a schedule's content.
The defect is the judgment's: it vouched for a place the JVM was not then given.

## Decision — one path each, judged and run (`importers/mpp_mpxj.py`, function by function)

1. **`_find_java`:** `SF_JAVA`, when set, IS the answer — returned whether or not it is a file (D3). The rest of
   the order is unchanged (`JAVA_HOME`, `PATH`, the checkout's `tools/jre`, the fixed install roots).
2. **`_mpxj_home`:** a pin is made absolute ONCE, as written — `Path(os.path.abspath(env))` — so `<link>/..` is not
   read through the link, as LODESTAR's bridge reads it (D8), and a relative pin is resolved once, at the probe
   (D15). The documented homes are unchanged.
3. **`_holds_a_jar(lib)`** (new): a converter is complete when `lib` is a folder holding at least one `.jar` FILE
   (its name ending `.jar` in any case, as `_loaded_from` reads names) — what every complete converter has, and what
   the bridge requires (D7). A `lib` that cannot be listed raises `OSError`, refused with the existing "cannot be
   read" sentence.
4. **`_java_changeable_by_others(named, real)`:** judges every link met on the way to `named` (C6 for the Java,
   KEPT — whoever could repoint one would choose which program `real` is), then `real` with every folder above it
   (C5). The bridge judges `real` alone (its ruling G22, as #738's session 3 corrected it); here the product
   refuses more, never less.
5. **`probe_mpp_capability`, in order:** a relative pin whose working folder is gone → refused (R10, below); not
   found; undocumented (ADR-0550); **D6** a converter folder whose path holds `os.pathsep` → refused; **D7** an
   incomplete converter → refused (the converter's judgment, unchanged, runs only on a complete one); then the Java:
   the lookup; `named = os.path.abspath(found)` — read ONCE, as written (an `OSError` there → refused, R10); **D3**
   `named` not a file → refused by name, `SF_JAVA` named when it is set; **D9** on POSIX `real =
   os.path.realpath(named)` BEFORE the judgment; `(named, real)` judged; the capability carries `real` — the string
   judged is the string run. The Java's refusal sentence names `named` (absolute), not the raw lookup string.
6. **`_classpath`, `_build_command`, `_server_argv`:** the capability's `java` and `mpxj_home` AS THEY ARE — never
   resolved again at command time (the D15 mechanism). The input, the output and the work folder are still made
   absolute there.
7. **The refusals, each by name** — every existing sentence keeps its words. New: "MPXJ runner at … is not used:
   Java's class path cannot name a folder whose path contains ':' …" (D6); "… is not used: it is incomplete — <lib>
   is not a folder holding a .jar file …" (D7); "the Java runtime at … is not used: it is not a file. SF_JAVA names
   it, and the Java SF_JAVA names is the one used — never passed over for another …" (D3; without `SF_JAVA`, the
   sentence says a path is read as written); "… at <pin> is not used: it is named relative to the working folder,
   which cannot be read (…), so it cannot be judged. Set SF_MPXJ_HOME | SF_JAVA to an absolute path." (R10).
8. **The words that describe it:** the module's "One path each, judged and run" paragraph, `MppCapability`'s, the
   probe's and `_find_java`'s docstrings — each clause executed true (R12 and R15, below). `mpp_capability`'s "it
   costs microseconds (measured)" was false on `main` too; it now says milliseconds.
9. **ADR-0550's bullet on Java discovery** said "the lookup is unchanged" after C5; with D3 it is not — corrected in
   place, marked as a correction.

## QC-3 — the plan's assumptions, attacked before the first edit (and what the attackers found after it)

| # | the plan assumed | the attack | |
| --- | --- | --- | --- |
| 1 | the six holes are real (testimony: #738's reconcile) | each reproduced end to end on `b5c6aae5`, real JVM, converter and `.mpp` | HELD — each ran or loaded code nobody judged, or fell back in silence |
| 2 | the bridge reads `<link>/..` as written for the converter pin | the bridge (a copy of #738's) on the same trees | HELD — it returns `<T>/t/m` |
| 3 | … and for the Java pin | the same | HELD — it refuses `<T>/t/m/java` as no Java program; with a `java` there, it runs that file's real path |
| 4 | resolving the Java's real path FIRST closes D9 by itself | reasoning, then mutant M5 | FELL — read through the link, the link before `..` is still consulted unjudged: whoever writes its folder picks which program the real path is. The path is read as written too |
| 5 | porting the bridge's Java judgment literally (the real path alone) is enough | ADR-0550 C6's text; `b5c6aae5` refuses an `SF_JAVA` reached through a link in a world-writable folder | FELL — it would refuse LESS (C6 for the Java gone). The product judges `(named, real)`; a no-regression pin, green on `b5c6aae5`, holds it (mutant M8 turns it red) |
| 6 | no existing test pins a hole as behaviour | every test naming `SF_JAVA`, `SF_MPXJ_HOME`, `JAVA_HOME`, the lookup or the probe, read; the suite run after | HELD — no existing assertion moved |
| 7 | the capability is the only producer of the argv's Java and class path | every `MppCapability(`, `_build_command(`, `_server_argv(` | HELD — so the argv builders take its strings verbatim |
| 8 | requiring a `.jar` FILE in `lib` breaks no documented layout | `tools/mpxj/lib` (24 tracked jars), the test converters, the installers' copy, the deployed check | HELD |
| 9 | `JAVA_HOME` should be read as written INSIDE `_find_java`, as the bridge reads it | the product never tries the next candidate | FELL — a check there would fall through to `PATH` in silence; the PROBE reads what was found once, as written, and refuses it by name when it is no file |
| 10 | the first fix brings in no regression | a regression attacker: every module naming the importer, 29 real conversions both ways, 18 configurations, a relative pin with its working folder deleted | FELL — **R10**: `os.path.abspath` calls `os.getcwd()`, so a relative pin under a deleted working folder raised `FileNotFoundError` out of the probe, `parse_mpp` and the upload route — the row the operator reads said "[Errno 2] No such file or directory", no path, no reason (`main` refused the converter pin by name, "MPXJ runner not found under conv", and ran `JAVA_HOME`'s Java for an `SF_JAVA` pin: D3). Closed red-first, below |
| 11 | the new docstrings are true | each clause executed: a link repointed after the probe; a 0755 text file as `SF_JAVA` | FELL twice — **R15**: "nothing is resolved again later" is false for the CONVERTER (its class path keeps the folder's links as written and the kernel follows them, each one judged — C6); **R12**: "an `SF_JAVA` that names no program is refused" overclaims — the check is "not a file". Reworded, clause by clause |
| 12 | ADR-0550's "the lookup is unchanged" still holds | `_find_java()` with `SF_JAVA` a folder and `JAVA_HOME` a JDK | FELL — it returns the pin now; corrected in place |

## Verification

- **Red first, by name.** The 20 new cases (9 tests, section 2e of `tests/importers/test_import_path_hardening.py`)
  against `b5c6aae5`'s importer — a checkout-shaped copy whose module is the `HEAD` blob: **17 failed, 3 passed**.
  The three green by design are `test_a_java_reached_through_a_link_in_another_users_folder_is_still_refused[world-writable
  | the operator's own | sticky]`, the pin that C6 for the Java is KEPT (its red is mutant M8). On this tree: 20
  passed; `tests/importers` + the windowless-subprocess guard + the Law-1 transport census: **605 passed, 0 skipped**.

  | hole | the tests |
  | --- | --- |
  | D6 | `test_a_converter_whose_path_holds_the_class_path_separator_is_refused[pinned \| a checkout]` |
  | D7 | `test_a_converter_whose_lib_holds_no_jar_file_is_refused_as_incomplete[a link to nothing \| missing \| empty \| only a folder named as a jar]` — the link's twin: once it leads to a folder holding a jar, the converter is used, and judged there |
  | D8 | `test_a_pinned_converter_through_a_link_and_dotdot_is_judged_where_it_runs[another user can add a jar \| the operator's own]` |
  | D15 | `test_a_relative_pin_is_made_absolute_once_where_it_is_judged` — both argv builders, after a change of working folder |
  | D3 | `test_an_sf_java_that_names_no_program_is_refused_by_name_never_passed_over[a path to nothing \| a folder]` — the twin: `SF_JAVA` removed, `JAVA_HOME`'s Java is used |
  | D9 | `test_a_java_named_through_a_link_and_dotdot_is_never_the_one_behind_the_link[SF_JAVA \| JAVA_HOME \| PATH]`; `test_the_java_that_runs_is_the_real_path_judged_not_one_resolved_after` |
  | C6 kept | `test_a_java_reached_through_a_link_in_another_users_folder_is_still_refused[world-writable \| the operator's own \| sticky]` |
  | R10 | `test_a_relative_pin_whose_working_folder_is_gone_is_refused_by_name[SF_MPXJ_HOME \| SF_JAVA]` — red on the first fix (`FileNotFoundError`, both pins) and on `b5c6aae5` (`SF_MPXJ_HOME` refused as "not found", `SF_JAVA` passed over for `JAVA_HOME`'s Java: D3); POSIX-only, because Windows cannot remove a working folder in use |

- **Mutation** — eleven single edits, each matched exactly once in a checkout-shaped copy, the five importer test
  files run whole each time (control: 207 passed): M1 the `os.pathsep` refusal off — 2 red; M2 `lib` need hold no
  jar — 4; M3 the pin kept as given — 6 (the D8, D15 and R10 cases, and the existing
  `test_every_path_the_jvm_is_given_is_absolute[one-shot | batch]`); M4 the real path resolved after the judgment —
  1; M5 the found Java not read as written — 4; M6 `SF_JAVA` passed over again — 3; M7 the not-a-file check off — 5;
  M8 only the real path judged (the bridge's judgment, literally) — 1; MR1 / MR2 the R10 `OSError` let out
  (converter / Java) — 1 each. Every red is a named case above. **One survives, by design:** M9, `_classpath`
  resolving the folder again — EQUIVALENT: the capability's folder is already absolute, and M3 is its guard.
- **End to end**, the table's seven configurations: `b5c6aae5`'s importer — all seven OPEN; this tree — all seven
  CLOSED.
- **Law 2 — no figure moves.** All 29 tracked `.mpp` converted through `b5c6aae5`'s importer and this tree's, batch
  and one-shot: 17,397 tasks in each of the four runs, no error; the hash of the WHOLE `Schedule` dump equal four ways
  for 29 of 29 files (26 distinct hashes among them, so the comparison can tell files apart); both argv builders
  byte-identical.
- **The deployed install:** `tools/installer/check_deployed_mpp.py` with this tree's module in an installer layout
  (`<root>/venv` + `<root>/tools/mpxj`): exit 0 — the converter found beside the venv, `Hard_File.mpp` converted
  (142 tasks, Java 21), the refused copy gone.
- **Untouched on purpose:** `_links_on_the_way` — its source is byte-identical in this tree, in `main` and in #738's
  bridge at `4bef1082` (G22; #738 carries the test that holds the two identical); `_MAX_LINKS` 40 in all three.
- **The probe's cost, like for like** (a copy of each importer whose `tools/mpxj` is a link — every loaded path walks
  it — the median of 20 probes in one process, per round): `main` 6.1–7.1 ms (six rounds), this tree 6.3–6.5 ms
  (three); this tree on its own checkout 3.4–4.5 ms (six). Unchanged by this fix; "microseconds" was never true.
- **No existing assertion moved:** the test module gains 313 lines and loses none; no other test changed.

## Deliberately NOT done

- **The Java's INSTALLATION (SEC-F1 / R11 — pre-existing).** Measured by a security attacker on the first fix: a JDK
  laid out world-writable, the operator following the product's own refusals (`bin/java`, `bin`, the JDK folder —
  three `chmod go-w`), and the probe then says available while `lib/libjli.so`, `lib/server/libjvm.so` and
  `lib/modules` — what the launcher loads to become the JVM (its `RPATH` is `$ORIGIN:$ORIGIN/../lib`; `LD_DEBUG`
  shows them loaded) — stay writable by another uid. Neither `main` nor LODESTAR's bridge judges them: ADR-0550's C5
  judges the program at its real path and every folder above it, the bridge the same (its rulings G16 and G22), and
  the bridge's own docstring says so ("The Java RUNTIME is not judged"). A fix was built and attacked — the program's
  folder judged with no sticky protection, `lib` and `conf` judged (a PKCS#11 provider named in
  `conf/security/java.security` made a real conversion load a native library by path), the home every VM library
  takes judged, a link to nothing judged where it would be made (this host's JDK — Ubuntu 24.04's OpenJDK 21
  packages — has two dangling links in `lib`; judged strictly, every such JDK would be refused) — and **split out at
  the operator's ruling**: it goes as its own pull request and ADR. Its patch is kept outside the repository.
- **LODESTAR's bridge carries R10 too** (measured by the regression attacker on a copy, and again at close-out on a
  copy of #738's bridge at `4bef1082`, its one #738-only import stubbed: `capability()` raises `FileNotFoundError`
  with a relative `SF_MPXJ_HOME` and a deleted working folder, though documented "Never raises"). The bridge is
  #738's file; #738 takes it.
- **The bridge and the product still differ on purpose.** ADR-0550's three (group write trusted for the RUNNING
  user's private group; a refused Java named, never the next tried; no `java -version` in the probe), and now two
  more: the product judges the links on the way to the Java as well as its real path (the bridge, the real path
  alone — the product refuses more); and an `SF_JAVA` naming a Java FOLDER (with `bin/java` inside) is used by the
  bridge (`_java_in`) and refused by name here — the product never used one (before D3 it passed it over in silence).
  The second is not pinned by a test: the operator's to rule.
- **R13, pre-existing — measured on `b5c6aae5` and on this tree alike:** a `JAVA_HOME` of the form `<link>/..` whose
  reading AS WRITTEN holds a `java` and whose reading THROUGH the link does not is passed over for `PATH`'s Java in
  silence (`_find_java`'s own existence check reads it through the link). The mirror case — a Java only through the
  link — is now refused by name (D9). Left as found: the lookup's order is ADR-0550's.
- **R12:** an `SF_JAVA` that is a FILE but no program (a 0755 text file) still passes the probe and fails to start at
  the conversion ("MPXJ runner failed to start: [Errno 8] Exec format error"), as on `main`; the probe stays
  spawn-free.
- **Two docstrings left as found:** `test_every_path_the_jvm_is_given_is_absolute` still cites "four `abspath` calls",
  two of which this change removed (the Java's now lives in the probe — on POSIX `realpath` masks it and the D9-reading
  tests catch its loss; on Windows, where no `realpath` runs, no test covers it); the hardening test module's docstring
  still says "four defects" above five points.

## UNVERIFIED

- **Windows:** `;` as `os.pathsep` (D6), the D7 rule, D3 and D15 there, and the Windows capability carrying the
  Java's `abspath` (not its real path) — reasoned, not run: no Windows host, and CI runs the importer tests on Ubuntu.
  The R10 test's POSIX-only skip is reasoned too.
- **macOS** (no host).
- **An MSPDI written by MS Project itself:** every conversion here read MPXJ's own output from the tracked `.mpp`.
- **Java builds other than this host's — OpenJDK 21.0.13.1, Ubuntu 24.04's package
  (`21.0.13.1+2-1-24.04.1-Ubuntu`):** every real-JVM run here used it, the only Java on this host.
- **D9's race** is proven with a deterministic hook that repoints the link right after the judgment, not with a
  second account racing in real time.

## Consequences

- The strings the probe judged are the strings every argv carries: the converter folder absolute, once; the Java's
  real path resolved before its judgment, judged, and run.
- New refusals, each naming the path and why, none quoting schedule content. A configuration that used to work may
  now refuse — always one where the product ran something it never judged, or a Java nobody chose: an `SF_JAVA` that
  is not a file (before, another Java ran without a word; installer-smoke's Windows leg pins `SF_JAVA` from its
  runner's JDK home, so a missing file there would now fail that leg by name — read, not run); a converter under a
  path holding `os.pathsep`; a `lib` with no jar; a pin through `<link>/..` (now read as written).
- No figure changes (Law 2, measured above), and the probe costs what it cost.
- v1.0.305: the wheel and the nine installers rebuilt; LODESTAR stays 2.2.2 (no member changed).
