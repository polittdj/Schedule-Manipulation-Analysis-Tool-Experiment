# The proof that old LODESTAR files open in Marco and that nothing in a slide changed (2026-12-28)

The released archives are in git: `git log origin/main -- lodestar/LODESTAR.pyz`, one per version, 2.1.0 to 2.10.1.

- `worker.py ARCHIVE make OUT`: the archive writes PowerPoint, PDF and Excel files of its example list and pair, and (2.7.0 and later)
  of the decks of `tests/lodestar/percent_kit.py`: the operator's 18 tasks, his pair, the Hard File, the long lists.
- `worker.py ARCHIVE restore IN OUT`: the archive opens each file and exports it again, in all three kinds.
- `compare.py A B`: every part of every file, equal once the program's name is written one way. Anything else is printed.
- `items.py VERSION…`: each task (name, swimlane, dates, complete, Unique ID) of an old PowerPoint against the one Marco gives back.

| What | Files | Parts | Differ in the name alone | Differ in anything else |
|---|---|---|---|---|
| Written by 2.10.1 and by Marco | 39 | 557 | 122 | 0 |
| 2.10.1's files, opened by 2.10.1 and by Marco | 117 | 1671 | 366 | 0 |
| Marco's files opened by 2.10.1, and 2.10.1's opened by Marco | 117 | 1671 | 366 | 0 |

Files of 2.1.0, 2.2.0, 2.2.1, 2.2.2, 2.4.0, 2.5.0, 2.6.0, 2.7.0, 2.8.0, 2.8.1, 2.9.0 and 2.10.0, opened by Marco: 225 restores, every
task the same. One date changed in one part of one file turns `compare.py` red.
