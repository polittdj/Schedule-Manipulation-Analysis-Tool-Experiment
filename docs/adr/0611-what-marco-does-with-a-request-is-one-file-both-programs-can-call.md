# ADR-0611 — What Marco does with a request, once it is read, is one file that both programs can call

**Status:** Accepted · **Date:** 2027-01-01 · **Operator:** David Politte (the plan of 2027-01-01, `docs/STATE/job3/PLAN.md`, approved with all five of its calls) · **Extends:** ADR-0539 (Marco's server), ADR-0543 (the studio) · **Ships:** v1.0.357, Marco 3.1.2

## Context

The operator: "Marco replaces the One-Pager inside POLARIS, and also stays a program of its own." Three pull requests do it; this is the first, and nobody can see it. Marco's answers were decided inside the request handler of its own standard-library server, where POLARIS's FastAPI server could not call them.

## Decision

1. **`web/lodestar_desk.py` decides the answer.** A `Desk` holds one session and takes what a server read: a page or an export (`get`), a form (`form`), a studio call (`call`), a file (`begin_upload`, then `Upload.land`). The session's lock, the one-schedule-at-a-time gate and the slot generations live there. The blocks moved word for word; `self.server.state` became `self.state`.
2. **`lodestar/server.py` keeps the wire:** the socket, the Host and cross-site gates, the size check before a byte is read, the deadline, the headers, the static files, the launch page and Quit.
3. **A `Host` says what differs between the programs,** today the name on an export and who reads a schedule's bytes. The swap adds the rest. No `if` in the desk asks which program it is in.
4. **It sits in `web/`,** below the session, not in `lodestar/`: the guards of the page layer read `web/*.py`, and would not have seen it.
5. Marco is 3.1.2 because its archive holds other bytes, and two different files may not say one version.

## Proof

The released archive of Marco 3.1.1 (sha256 `83eca2d5…`) against the new one, each in a process of its own, the clock fixed (`docs/STATE/job3/proof/`): one script of **1,840 requests to 94 addresses**, in eleven kinds of session (empty, the examples, six real schedules, one of them a native `.mpp`, restored, Unclassified). Every form and every studio action, empty, with nonsense and with a real value; undo and redo after each; every export, its parts compared one by one; twenty-five refusals. Status, headers and bytes: **none different**, leaving out the date of sending, the port and the version. The old archive against itself: none different.

It was tried before it was trusted. The first draft loaded no schedule at all and said "equal"; a count of what had loaded found that. Of six faults planted in copies of the archive it let two through, one of them LAW 1's (an Excel export of an Unclassified session without its marking): the script exports from such a session now, and all six are caught.

What it cannot show is held by Marco's own tests, all of them run: the order of the refusals, the locks, two uploads at once, a slot that changed meanwhile, a client that trickles, Quit during a conversion, Python 3.10, Windows and macOS.

## QC-3: what fell

- **The plan's first home for the file,** `lodestar/desk.py` (item 4).
- **Moving everything.** The draft moved the readers of the body too. Some twenty tests put a broken reader in the server's place to prove that a guard bites; the readers stayed methods of the server, and call the shared parsers.
- **"Word for word" in one place:** the draft read the address before it refused a WebSocket, which would have changed the answer to a malformed address from 403 to 500. Put back, and in the script of requests.

## Tests

No claim changed. Where a test put a broken part in the server's place and the part moved, the patch is aimed at the new file: the two pages, the preview's copy and the parsers. Where a test named a thing that moved, it names the new file; the archive holds 65 members, not 64.

## Not done

POLARIS does not use it yet: that is the next pull request, which waits for the operator's PASS.
