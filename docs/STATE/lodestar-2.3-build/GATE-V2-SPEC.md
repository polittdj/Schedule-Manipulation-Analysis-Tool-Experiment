# The gate between stages, version 2 — the lead's specification (LODESTAR 2.3 build, ADR-0546)

`gate.py` (version 1, in this directory) was attacked before it was trusted (QC-3): 23 findings on the
script and 25 on the workflow that calls it — `<scratch>/planattack/gate-attack.md`, `plan-attack.md`,
`results.json`, and the reproducers `reproducers.sh`, `reproducers2.sh` (45 cases on scratch git
mini-repositories). Version 1 did not survive. This file says what version 2 does. It is the lead's
instrument: it is rewritten to this file, proven by `prove_gate.py`, and deleted at close-out.

## What it is for, and what it is not

The builders are capable, honest agents under pressure to return "done". The gate is (a) a regression net
on the COMMITTED tree after every stage and (b) the ledger the reviewers read. It is not a sandbox: it does
not try to stop an agent that edits the gate itself — it NAMES that. Three ideas carry it:

- **A. Everything touched is accounted for.** Every file that differs from the last accepted gate is the
  stage's own (a path it owns), a test file it declared, its own notes, or was touched only by somebody
  else's commits (the lead, a gate, an O stage in an instrument file). Anything else is named.
- **B. Every test outcome that changed is accounted for.** Each test of the population is compared with the
  ledger: red, gone, skipped, born skipped. A red is excused only by an OWED entry that names ONE test file,
  a LATER stage and a reason — and, outside a short free list, only with the lead's word.
- **C. The old one-slide path is frozen** (the contract: "kept BESIDE the deck path, untouched and green,
  until every consumer has moved"): the 648 first population lists through the OLD seam keep their 2.2
  answer, field for field, at every gate until the lead switches the check off.

## Commands

```
python gate.py run <gate id> --stage <stage> [--population core|web|all] [--owns PREFIX,PREFIX,...]
                   [--baseline] [--final] [--frozen on|off] [--deck-population full|default]
                   [--declare FILE] [--budget SECONDS] [--chunk-timeout SECONDS] [--in-place]
python gate.py accept <gate id> --why "..." [--owed-by <stage>]      (the LEAD only)
python gate.py show [<gate id>]         python gate.py files [--population ...]         python gate.py order
```

Exit codes: `0` accepted · `1` judged, with problems or holds (the verdict is printed) · `2` REFUSED
(nothing was judged; the reason is printed) · `3` MORE (run the same command again) · `4` internal error.
The LAST line printed is always one status line: `GATE <id>: ACCEPTED` / `PROBLEMS <n>` / `HOLD <n>` /
`REFUSED <why>` / `MORE <k>/<K>` / `ERROR <what>`.

`--stage` is required for `run` and must be in ORDER (else REFUSED). A gate id matches
`^[A-Za-z0-9][A-Za-z0-9._-]{0,39}$` and is none of `state`, `ids`, `pristine648`, `final-known`.

ORDER (one tuple, printed by `order`): `G0 S0d S1a S1b S2a S2b S2c S2j S2m S2d S2e S2f S2g S2h S2o S2i S3o
S3a S3b S3c S3d S3e S4a S4b S4c S4d S5b1 S5a S5b2 S5c S7 S8a S8b S8c S9 S10`.

## 1. Where it runs

- pytest and the statics run in the gate's OWN git worktree of HEAD (`<work>/tree`, made with
  `git worktree add --detach`, moved with `git checkout --detach -f <HEAD>` and cleaned with
  `git clean -fdxq` inside it), with `PYTHONPATH=<tree>/src`, never in the working directory. `--in-place`
  (the tree itself, for a scratch copy with no `.git`) exists for the proofs only and says so in the verdict.
- The WORKING directory is still examined at EVERY invocation, never from a cache: `git status --porcelain`
  empty, no `S` / `h` flag in `git ls-files -v`, HEAD equal to its upstream. Each failure is a problem.
- A gate id pins HEAD: a later invocation with another HEAD is REFUSED. A lock file per gate id refuses a
  second run while the first is alive. Every file the gate writes is written to a temporary name and
  renamed. pytest runs in its own process group and the group is killed on a timeout or a signal.
- Resume: a chunk whose mark is not a normal end (exit 0 or 1, or 5 with a junit file) is run AGAIN on the
  next invocation; a mark is written only after the junit file is complete.
- pytest's command line: the files of the chunk, `-q -p no:cacheprovider --tb=short --junitxml=…
  -o junit_family=xunit2 --continue-on-collection-errors -c <tree>/pyproject.toml --rootdir <tree>`. The
  environment drops `PYTEST_ADDOPTS` and `PYTEST_PLUGINS` and sets `LODESTAR_DECK_POPULATION` from
  `--deck-population` (default `full`; the minimal-count sweep stays sampled). The `rootdir:`, `configfile:`
  and `plugins:` lines of each chunk's log go into the verdict; a difference from the last accepted gate is
  a problem.
- Statics, each with a 900 s timeout, a missing tool a named problem, all in the worktree: `ruff check .`,
  `ruff format --check .`, `python -m mypy src/`, `bandit -q -r src`, `node --check` on every
  `src/schedule_forensics/web/static/*.js`, and `check_instruments.py --from <the last accepted head>` (only
  NEW violations are this gate's).

## 2. The population

- `core` (the default): every `tests/**/test_*.py` whose text matches PATTERN, plus EXTRA, plus every file
  that was ever in the ledger's core population and still exists, plus every test file the stage declares.
  `web` = core plus `tests/web/**/test_*.py`. `all` = every `tests/**/test_*.py`.
- EXTRA gains what the attack found outside PATTERN's reach (F19–F23 of `gate-attack.md`): the installers'
  test, the state-docs pins, the censuses of the source tree, of the view layer, of the route table, of the
  static JavaScript, of the session's fields, and the direct tests of `web/i18n.py` and `web/state.py` —
  the thirty files that finding lists, by path.
- The ledger (`ledger/ids.txt`) holds the last accepted outcome of every test ever measured. A gate judges
  only the files it ran: the rows of files it did not run are carried forward untouched.
- `all` also runs `pytest --collect-only -q` once and names a problem when the ids of the chunks do not sum
  to the collected count.

## 3. The baseline, the ledger and its protection

- With no `ledger/state.json` a run is REFUSED unless `--baseline`. A baseline refuses to start unless
  `git diff 88fd0cf8 HEAD -- src/` is empty (the layout is still 2.2's); it writes `ledger/pristine648.json`
  (section 6) and lists every failing test as a HOLD for the lead to accept by name.
- Every verdict records the sha256 of `gate.py`, `check_instruments.py`, `frozen648.py`, `ledger/state.json`
  and `ledger/ids.txt` as the gate left them. A run REFUSES when the ledger's two files differ from the
  hashes the last accepted verdict recorded.
- `accept` (the lead): only the LAST gate run, only at the verdict's HEAD, not twice, never one with a chunk
  that did not end. Its new reds become known reds with the reason — or, with `--owed-by <stage>`, owed
  entries that come due. The verdict records `accepted_by: lead` and the reason.

## 4. What a stage declares, and how each change is judged

The declarations are a COMMITTED file the builder keeps as it works — `declared/<stage>.json` in this
directory (`--declare FILE` overrides it for the proofs). Its shape is checked before anything runs (a bad
file: REFUSED, with the reason):

```json
{"changed_files": [{"file": "tests/...", "why": "..."}],
 "removed_tests": [{"test": "<node id, or a prefix of one test file ending in *>", "why": "..."}],
 "renamed_tests": [{"old": "<node id>", "new": "<node id>", "why": "..."}],
 "owed": [{"test": "<node id, or a prefix of one test file ending in *>", "by": "<stage>", "why": "..."}]}
```

Files (idea A), from `git diff --name-status --no-renames <last accepted head> HEAD` and the subjects of
the commits that touched each file:

- *touched by others* — every commit that touched the file since the last accepted head has a subject
  beginning `LODESTAR 2.3 LEAD`, `LODESTAR 2.3 G-`, or (for one of the five instrument files only) is an O
  stage's by `check_instruments.py`'s own rule. Listed, never a problem.
- *the stage's own* — under one of the `--owns` prefixes; or `declared/<stage>.json`; or
  `<stage>*.md` in this directory. Listed.
- *a declared test file* — under `tests/` and in `changed_files`. Listed, with what the gate saw in it: the
  ids gone, the ids new (with their outcome), the ids whose outcome changed.
- **not declared** — a file under `tests/` that is none of the above. A problem.
- **outside the stage's files** — any other file that is none of the above (a painter, a page, an export,
  `pyproject.toml`, a `conftest.py`, a `sitecustomize.py`, this directory's tools, the ledger, the
  contract …). A problem. (With no `--owns` given the check is off and the verdict says so.)
- **declared, not touched** — a `changed_files` entry that is not in the diff. A problem.
- **the stage's skip line is still there** — an instrument file still has a line containing
  `deleted by <stage> ` (the stage's own switch was not thrown). A problem.

Tests (idea B), for the files this gate ran:

- **new red** — failing; not a known red; not owed.
- **owed** — an entry must name ONE existing test file (a path, optionally `::…`, optionally ending `*`);
  never a test of `tests/reports/test_onepager_deck.py` or `tests/reports/test_onepager_page_space.py`; its
  `by` in ORDER and later than the stage. An entry that breaks one of these is a problem. The entry is
  spent on the tests red at THIS gate (each stored by its own id); a test green at an accepted gate drops
  its entry. Free without the lead's word: `tests/lodestar/test_lodestar_pyz.py` by `S8b`,
  `tests/installer/` by `S10`, `tests/test_state_docs.py` by `S9`. Every other owed test is a **HOLD**
  ("owed: needs the lead's word") — judged, listed with its reason, not accepted until the lead accepts.
- **owed, due** — an owed test still red when its owner's place in ORDER is this stage's or earlier.
- **gone** — an id of the ledger, in a file this gate ran, that no longer exists and is not named by
  `removed_tests` or by a `renamed_tests[].old`. A file-level declaration excuses nothing. An instrument
  file is exempt only when its own blob differs from the last accepted head's and `check_instruments.py`
  passes. If a chunk did not end, only the ids of ITS files are left unjudged.
- **newly skipped** — passed or failed at the last gate, skipped or xfailed now; also a whole module
  skipped where it had tests.
- **born skipped** — an id the ledger has never seen (a `renamed_tests[].new` included) whose outcome is
  skipped or xfailed, outside the five instrument files.
- **flaky** — a new red (when there are at most 50) is run once more, alone; one that passes then is listed
  as flaky and is NOT a problem; the lead reads the list.
- `--final` (automatic when the stage is `S8c`): every owed test is due, and every failing test is a
  problem unless `ledger/final-known.json` (a list the lead writes by hand) names it.

## 5. Output

`ledger/<gate id>.json` holds the whole verdict, the seconds each test FILE took (summed from the junit
times) included. Standard output carries a brief: `problems`, `holds`, `flaky`, the owed tests counted by
file, `touched` by class, `frozen_moved`, `deck_one_slide`, the counts, the seconds, and the status line
last.

For the proofs only: `--files FILE [FILE ...]` restricts the population to the files named, and `--root`,
`--ledger`, `--work` and `--no-statics` stay as version 1 had them. A verdict produced with any of them
says so and is never one the build's ledger accepts.

## 6. The frozen path — `frozen648.py` (new, beside `gate.py`)

For each of the 648 first population lists (`timeline_cases()` and `compare_cases()` of
`tests/reports/page_space_population.py`) through the OLD one-slide seam (`pop.build(case)`, 16:9):

- at the baseline: the set of key PATHS of the layout's JSON (`lanes[].name`, `items[].x0` …) over all
  cases, and per case the sha256 of its canonical JSON — `ledger/pristine648.json`;
- at a gate: the layout's JSON PRUNED to those paths, hashed, compared. A new field changes nothing; a field
  moved or removed does. `frozen_moved` = how many differ (the first ten named). More than 0 is a problem
  while `--frozen on` (the default; the lead passes `off` from S5b1, when the old seam goes).
- report only, when `web.onepager.onepager_deck` exists: of the lists whose 16:9 deck is ONE slide, how many
  of those slides, pruned the same way, equal the pristine answer (`deck_one_slide: {slides, equal}`).

It runs as a subprocess in the worktree (`PYTHONPATH=<tree>/src:<tree>/tests`).

## 7. The proof — `prove_gate.py` (new, beside `gate.py`)

Every sentence above that names a problem, a hold, a refusal or an exemption is shown on scratch git
mini-repositories: the case that must be NAMED is named by its kind, and its clean twin is accepted. All 45
cases of the attack are in it, each with the outcome version 2 owes (an escape is now named; a wedge now
clears; a behaviour the attack CONFIRMED still holds). It prints one row per case — `case | owed | got |
ok` — and exits 1 on any miss. It runs no test of this repository, takes under five minutes, and is the
regression suite for any later edit of `gate.py`.
