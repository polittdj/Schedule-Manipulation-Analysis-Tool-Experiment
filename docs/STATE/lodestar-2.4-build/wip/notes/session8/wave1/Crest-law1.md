# Crest-law1 notes (attack plan8, lens law1)

Started 2026-12-05T05:23:53Z. No predecessor notes.

## Done

## In progress
reading plan
- (time not read; before 05:28Z) copy: $B/scratch/Crest-law1/tree (git archive 89e70076); import proven: .../Crest-law1/tree/src/schedule_forensics/__init__.py
- READ: server.py `_send` setdefault no-store + `end_headers` adds no-store to every reply -> D's new 403/400 get no-store by construction (probe to confirm)
- READ: `/api/state` already carries `linkable` (labels of linkable items/rows) — same population as P2's picker
- READ: REFUSALS (C-core file) name UID + slot only -> A5 toast names no task (held)
## Probes planned: p_law1.py (cross-site navigate GET to /api/state + export; 403 headers; GET on form route; one-empty-slot way out; restored-pair way out; second bind on Linux)
## Results (before 05:28Z, date -u not read at the time) — p_law1.out, p_picker.out, p_opt.out in scratch
- E1 cross-site navigate+document GET /api/state -> 200, takes sentence True, analyst's page shows it False. D's rule ANSWERS this (by design). Also exports xlsx/pdf 200 to a cross-site navigation.
- E2 403 cross-site POST carries no-store (held). E3 GET on form routes -> 404 no-store, no state change (held).
- E5 restored pair (no schedule held), target 4 + show on: way out present (show-off, target-clear, target-set hidden + one line) (held). E4: compare clear has no per-slot clear (slot=current cleared both: "Both lists cleared").
- E6 Linux: second LodestarServer bind -> OSError 98 with flag ON and OFF: D's executed clause cannot go red here. SO_EXCLUSIVEADDRUSE absent on Linux.
- Picker: with window 3/2-3/3, Test/Ship not drawn but on page + in xlsx + pptx -> picker adds no new name on fixture (held). Task 0 not in doc.items.
- JSON door: cross-site JSON POST 403, preflight 405; page's JS can't emit a duplicate key (JSON.stringify of an object) -> D item 2 defends only vs a header-less local client (R-L1(1) accepts those). note.
- JS submit listener: `fields[k] = v` keeps the LAST of a repeated name; server `_form` keeps the FIRST (`v[0]`): the two doors diverge for one form (latent; page rule forbids repeats).
- MS Learn "Using SO_REUSEADDR and SO_EXCLUSIVEADDRUSE" (searched just before 05:28Z): WS2003+: first socket with no options -> second bind with SO_REUSEADDR by the SAME account succeeds (hijack, "exception ... same user account"); "All server applications must set SO_EXCLUSIVEADDRUSE". D's fix stops the cross-account case only.
## DONE — returned findings SK8L-01..05. Not reached: A1 bounds pins; S queue x upload race (read only: upload() does not set view.busy); browser print checks; SSI pair picker.
