# ADR-0609 — `app.py` imports only what it reads, and the engine no longer imports the importers

**Status:** Accepted · **Date:** 2026-12-31 · **Operator:** David Politte (call 4 of the plan of 2026-12-30, `docs/STATE/polaris-split/PLAN.md`) · **Rests on:** ADR-0599 (the method), ADR-0600 to ADR-0608 (the nine families) · **Ships:** v1.0.356

## What changed

- **`web/app.py` imports 38 names, not 392.** The other 354 were there so that old tests could go on importing them from an address they had left. Those tests name the real modules now. `app.py`: 1,133 → 469 lines (9,553 before the split); what is left is the server and the six routes that belong to it.
- **`engine/` no longer imports `importers/`.** Two engine modules did, for three small readers of dates and numbers. The readers and `ImporterError` are in `model/source_values.py`, word for word; `importers/_common.py` hands them on under their old names. `tests/engine/test_layers_below_the_web.py` holds the arrow: `model` below `engine` and `importers`, neither of which reads the other's side.
- Sentences that said "`app.py` re-exports it" say where the thing is.
- A name nothing read, `_PPTX_MEDIA` in `create_app()`, is gone.

## What held the old import list, and what holds it now

ADR-0349's contract said that every extracted name must be the same object in `app.py`. Its purpose was that nobody could keep a second copy of a page's shell or of a security check. That part stays: a test still refuses a second copy of a `security` check in `app.py`, or of a piece of `htmlkit` in `chrome.py` or `components.py`, and names each one they must share. Two more rules: `app.py` may make no name, function, class or constant, that another module of `web/` is the home of, and what it holds under such a name when it runs must be the very object of that home; and no two modules of `web/` may hold the same function, whatever it is called and whatever its docstring says (over 800 definitions read; three small helpers of Marco's modules are the named exceptions). The second is wider than the old list ever was. The import list itself is refused now: an import of `app.py` that `app.py` does not read is red by name, also one under `if` or `try`.

## Proof

`tools/route_move_proof.py`, this pull request's base against its head, at both ends of the FastAPI range: 162 routes, 1,670 answers, none different. Its last line is **REFUTED**, and it should be: the tool is made for word-for-word moves and names four things that this pull request does on purpose (the removed name, `ImporterError`'s new home seen from its two readers, and one new file). They are listed in the pull request. The parity gate ran on its own. Independent reviews, in order: the first said no (a guard deleted with nothing in its place, imports it could not see, six false sentences, a stale `Marco.pyz`). A second, on the repairs, said no again (a renamed copy of a security check still passed; stale sentences). A third, on numbers and LAW 1, said GO: 156,135 results of the moved readers on each Python and the 347 parity tests, all as before. A fourth, on the repairs, said no twice more: the new rule saw functions, not constants (the version `/api/whoami` answers is one), and then read what `app.py` says, not what it holds. The rule is the reviewer's own proposal now, and 43 of the 45 faults they planted are caught by name; the other two were a broken plant and an unread copy that the old test passed as well.

## Not done

No function got shorter: `register_sra` is still about 1,250 lines. That was the plan's own limit, not an oversight. Three comments in served scripts (`drift.js`, `trend.js`, `scatter.js`) still name `app.py`: correcting them would change what a page loads.

Found by the reviewers, older than the split and confirmed on this tree: `create_app()`'s two checks at its start are tested, but not their order, not that both hold when a session is given, and not that nothing is built before them; and the egress guard reads the declared dependencies, so an undeclared HTTP client imported by a module of `src/` passes it. Both are gaps in tests, not in the program. The operator said on 2026-12-31 to close them: ADR-0610, the next pull request.
