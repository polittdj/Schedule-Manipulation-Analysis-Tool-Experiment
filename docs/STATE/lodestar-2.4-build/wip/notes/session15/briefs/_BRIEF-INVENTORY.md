# Brief: the stage E / stage F inventory (LODESTAR 2.5.0 build, lead A181, 2026-12-10) — read this WHOLE

You are a READER. You change nothing: no edit outside your one output file, no git command, no test run.
W = `/tmp/claude-0/s/563901153162/scratchpad/wt-738` (the build branch's tree, head b8ac3528). N = `$W/docs/STATE/lodestar-2.4-build`.
Your id and your file list come in your launch message; the list is the file `/tmp/claude-0/s/563901153162/scratchpad/notes/inv/assign/<id>.txt`
(one path per line, relative to N; a suffix `:A-B` means read only lines A to B of that file).

## What the lead needs
The build is at "stage E": the lead's own model re-checks EVERY line the builders marked NUMBERS or LAW 1 in
groups G1-G6, settles ruling 16, ZF-09 and "the slack numbers on the real pair", clears a costed backlog, then
"stage F" closes the build out. The lists are scattered over dozens of notes. You extract every such item from
YOUR files so that nothing is lost. A document is TESTIMONY: you do not judge whether it is true, you copy what
it says, where it says it.

## How to read (QC-2)
Read EVERY file on your list WHOLE (the Read tool, in parts of at most 400 lines when a file is long). Skip
nothing: an item is often one clause inside a long bullet. Line numbers are the Read tool's own.

## What is an item — one JSON object per item, categories:
- NUM     a number, count, rounding, date or formula the notes mark for the lead's model ("NUMBERS", "stage E",
          "the lead's model checks this", "waits for a Fable check"), or list under "NUMBERS ... lines for the lead".
- LAW1    the same for LAW 1 (data sovereignty / CUI: markings, source line, what a sink may carry, escaping,
          nothing of an unselected field, no network, nothing on disk).
- R16     anything about "ruling 16" (the delta basis; C3, C4, C7, C8, C9): its words, whether built, OUT, or owed.
- ZF09    anything about ZF-09 (the headline's "on K slides" / swimlane count).
- SLACK   anything about "the slack numbers on the real pair" / driving-slack values seen on real files and
          whether they are right (name the files, the numbers, the probe).
- BACKLOG a TEETH or TEXT finding, a surviving mutant, a test weakness or a noise item put on stage E's
          costed backlog (keep the cost if one is given).
- ATTACK  anything else "stage E owes" / "for stage E" / "stage E decides" (an attack to run, a finding deferred).
- RECORD  a record or question for the OPERATOR that is not yet asked or answered ("RECORD", "the operator's").
- STAGEF  anything "stage F owes" / "for stage F" / "at close-out" (version bump, README / USER-GUIDE lines,
          ADR text, installers, files to delete, dead code recorded).
- UNVER   a claim the notes themselves mark UNVERIFIED that touches a number, LAW 1, or what ships.
A sentence that fits two categories gets two objects. When in doubt, INCLUDE it (the lead dedupes).

## Fields (every one present; "" or [] when empty)
{"id":"<your id>-<n>","cat":"NUM","group":"G1|G2|G3|G4|G5|G6|pre-G|merge-757|unknown",
 "area":"<3-6 words, e.g. done-part rounding, deck page count, source line, marking strips, headline counts>",
 "src":"<path relative to N>:<line>","quote":"<VERBATIM from the file, at most 400 characters>",
 "claim":"<one plain sentence: what must be checked, decided or done>",
 "pointers":["<every function, file, test, constant, CSS id named in the passage>"],
 "status":"open | closed-by:<path:line> | superseded-by:<path:line> | unknown"}
"status" is what YOUR files say: "closed-by" only when one of YOUR files says in words that the item was
checked by the lead's model, fixed, or dropped. Never guess.

## Output
1. `/tmp/claude-0/s/563901153162/scratchpad/notes/inv/<id>.jsonl` — one JSON object per line, nothing else in the file (valid JSON: escape quotes and
   backslashes; no trailing commas). Write it as you go (append per file), so a restart loses little.
2. `/tmp/claude-0/s/563901153162/scratchpad/notes/inv/<id>.files.txt` — one line per file on your list: `<path> | lines read A-B | items N`
   (a file with no item still gets its line, with `items 0`). A file you could not read: say so there.
3. Your answer (the structured return): the counts per category, the two paths, anything you could not read,
   and — only if something needs the lead NOW — `lead_ruling_needed`.
Before you answer, validate: `python3 -c "import json,sys;[json.loads(l) for l in open(sys.argv[1]) if l.strip()]" /tmp/claude-0/s/563901153162/scratchpad/notes/inv/<id>.jsonl`
must exit 0; fix the file until it does.
