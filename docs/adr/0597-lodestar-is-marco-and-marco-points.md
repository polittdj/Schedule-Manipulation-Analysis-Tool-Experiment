# ADR-0597 — LODESTAR is Marco (3.0.0): the new name everywhere a person reads it, the old marks inside every export, and a robot who points at his clipboard and then at you

**Status:** Accepted · **Date:** 2026-12-28 · **Branch:** `claude/peaceful-galileo-i5n434` (base `main` 0b12e7d8) · **Ships:** Marco **3.0.0** (`web/lodestar_shell.py` `VERSION`), package **1.0.342**
**Extends:** ADR-0539 (the program), ADR-0541 (launch page, shortcut, icon), ADR-0543 (the frame), ADR-0544 (Restore) · **Operator:** David Politte

## 1. Context

The operator, 2026-12-21: "change the name of the program from Lodestar to Marco and use the attached image as well in the tool"; the image "should be digitally recreated and have some animation added to it as well. Make it high resolution but keep the overall vibe". On 2026-12-28, with the same image: "I want you to change the name of Lodestar to Marco and I want you to take the robot image in the attached and animate it first pointing at the clipboard and then at the viewer when they log in."

The program has no log-in. What a person meets first is the launch page, so that is where he does it. The earlier plan put this build after 2.11.0 (moving tasks by hand); the operator asked for it first.

## 2. Decision

1. **A person reads Marco.** The pages, the messages, the console, the guides, `--help`, the exports' "made by" and foot line, the files (`Marco.pyz`, `Marco.bat`, `Marco.command`, `marco.sh`), the kit's folder (`lodestar/` is `marco/`), the zip, the Desktop shortcut, the per-user data folder.
2. **The marks inside an export do not change.** The record's key `lodestar`, the namespace `urn:lodestar:session`, the attachment `lodestar-session.json`, the alt text "LODESTAR slide:" / "LODESTAR item:" and the Excel sheet **LODESTAR**. Restore finds a slide by them. Polaris² writes the same marks. Renaming them would close every file already exported to the new program, or every new file to the old one, for a word that few will see. The one a person can see is the Excel sheet's tab; the guides say why it is there.
3. **The code keeps `lodestar`** in its package, module, class and style names, its tools and its tests, and a comment that dates a change names the version it was made in. Renaming them changes nothing for a person and would touch some 300 files that other open pull requests also touch.
4. **A computer set up for LODESTAR keeps working.** `MARCO_JAVA` / `MARCO_MPXJ` are read first, `LODESTAR_JAVA` / `LODESTAR_MPXJ` next, Polaris²'s last. The old Desktop shortcut starts the old program, is the person's own file, and is named in the console, never removed.
5. **3.0.0, not 2.11.0.** File names, folder and shortcut change, and 2.11.0 is promised to moving tasks by hand (it becomes 3.1.0).
6. **Marco is redrawn as shapes with joints** (`web/lodestar_marco.py`), not traced: a picture of pixels cannot bend an elbow. He starts in the operator's pose, brings the clipboard over, taps at it, swings round, points out of the page and winks: 4.8 s, once; a press plays it again. The hand that points at the reader is a second drawing, because a hand seen end-on is another picture. CSS alone, no script needed; the rules outside the keyframes are the last pose, which is what reduced motion shows.
7. **He stands where he disturbs nothing:** whole on the launch page, his head as the header's mark, in one colour on the page after Quit. Never on a slide, an export or a print.
8. **The icon** is his head, drawn by `desktop_icon.py` at five sizes. Drawing it takes 5.1 s where the compass took 2.2 s, and the first run did that before it opened the browser. The shortcut now copies the committed file instead, which takes no time.
9. The hero's headline punned on the old name ("One star to steer by"); it is "One guide to follow". "Take a star fix" stays: navigators take them.

10. **The launch page's opt-out starts afresh.** Both programs use the same address, so a "go straight to the studio" ticked in LODESTAR would have hidden Marco from the very person who asked for him. Marco has a key of his own; ticking the box again passes the page by.

## 3. QC-3 — premises attacked

| Premise | Result |
|---|---|
| The name reaches the restore | FELL: it is written into every export (`program`), and nothing reads it. The marks are constants of their own |
| 2.10.1 can restore what Marco exports, and the other way | HELD, run with the real released archive: 6 exports each way, exported again, equal in every part but the name. The check went red when the two sessions' markings differed |
| No slide moves | HELD: the 6 exports of 2.10.1 and of Marco from the same two examples differ only in the name and version |
| His arm reaches the clipboard | FELL: it is too short by about 50 of the drawing's units. He brings the clipboard over. A test measures the finger's tip against the board's edge, and is red with the clipboard left where it hangs |
| He may cover the CUI notice when it is opened | FELL, measured: the notice draws over him. Held by a test, because on a phone it opens where he stands |
| A picture of 16 pixels cannot be his head | FELL: two eyes, the visor, the cap and the shell read. Held by a test that refuses the old star |

## 4. UNVERIFIED

- **Whether the picture may ship in a NASA tool, and whether the name is free.** The lead cannot know either. The operator was told on 2026-12-28; it is theirs or their organisation's to settle before the kit goes to others.
- Windows and macOS: the shortcut, the icon and the starter are the same code as in 2.10.1 with other names; CI runs the starter on Windows, nobody has double-clicked it.
- Firefox and Safari: not tried, as before. A browser may show the old tab icon for a while: its address did not change.

## 5. The independent review

Blind, on a frozen clone. It found no fault in an export, a restore or the CUI marking: 18 richer exports, equal both ways. It found nine smaller things, all mended: the inherited opt-out (decision 10), his head on the printed page after Quit, a portable `jre` the guide left behind, two tests that could not fail for what they claimed (a press, an invisible hand), and four texts.

## 6. Consequences

- `test_lodestar_name.py` holds decisions 1, 2 and 4: a string that calls the program LODESTAR is red, and so is a mark that no longer does. `test_lodestar_marco_browser.py` holds 6 and 7.
- An old link to `lodestar/LODESTAR.pyz` on `main` is dead; links fixed to a commit still work.
- The .exe (Part F of `session22/NEXT-LEAD-PROMPT.md`) can now carry the final name.
- Pull requests #748, #751 and #753 were written on the old folder: the one that lands after this merges `main` and rebuilds `marco/Marco.pyz`.
