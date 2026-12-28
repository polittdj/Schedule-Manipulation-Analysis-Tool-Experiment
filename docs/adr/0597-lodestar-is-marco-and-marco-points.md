# ADR-0597 — LODESTAR is Marco (3.0.0): the new name everywhere a person reads it, the old marks inside every export, and a robot who taps his clipboard and then points at you

**Status:** Accepted · **Date:** 2026-12-28 · **Branch:** `claude/peaceful-galileo-i5n434` (base `main` 0b12e7d8) · **Ships:** Marco **3.0.0** (`web/lodestar_shell.py` `VERSION`), package **1.0.344**
**Extends:** ADR-0539 (the program), ADR-0541 (launch page, shortcut, icon), ADR-0543 (the frame), ADR-0544 (Restore) · **Operator:** David Politte

## 1. Context

The operator, 2026-12-21: "change the name of the program from Lodestar to Marco and use the attached image as well in the tool"; the image "should be digitally recreated and have some animation added to it as well. Make it high resolution but keep the overall vibe". On 2026-12-28, with the same image: "I want you to change the name of Lodestar to Marco and I want you to take the robot image in the attached and animate it first pointing at the clipboard and then at the viewer when they log in."

Two sessions drew the robot. This pull request held the first drawing (A); a hand-over (`6ed64719`, #785) held the second (B), and the operator chose on pictures of both: "Use robot B". Decisions 6 to 9 and 11 to 13 are what they then asked for, the same day: B everywhere, at the size and with the movement of its preview; the "How it works" panel off the page; a small Pause button that stops all of his movement; the headline "One list. One slide. One guide to lead the way."; the button "Show me the way".

The program has no log-in. What a person meets first is the launch page, so that is where he does it. The earlier plan put this build after 2.11.0 (moving tasks by hand); the operator asked for it first.

## 2. Decision

1. **A person reads Marco.** The pages, the messages, the console, the guides, `--help`, the exports' "made by" and foot line, the files (`Marco.pyz`, `Marco.bat`, `Marco.command`, `marco.sh`), the kit's folder (`lodestar/` is `marco/`), the zip, the Desktop shortcut, the per-user data folder.
2. **The marks inside an export do not change.** The record's key `lodestar`, the namespace `urn:lodestar:session`, the attachment `lodestar-session.json`, the alt text "LODESTAR slide:" / "LODESTAR item:" and the Excel sheet **LODESTAR**. Restore finds a slide by them. Polaris² writes the same marks. Renaming them would close every file already exported to the new program, or every new file to the old one, for a word that few will see. The one a person can see is the Excel sheet's tab; the guides say why it is there.
3. **The code keeps `lodestar`** in its package, module, class and style names, its tools and its tests, and a comment that dates a change names the version it was made in. Renaming them changes nothing for a person and would touch some 300 files that other open pull requests also touch.
4. **A computer set up for LODESTAR keeps working.** `MARCO_JAVA` / `MARCO_MPXJ` are read first, `LODESTAR_JAVA` / `LODESTAR_MPXJ` next, Polaris²'s last. The old Desktop shortcut starts the old program, is the person's own file, and is named in the console, never removed.
5. **3.0.0, not 2.11.0.** File names, folder and shortcut change, and 2.11.0 is promised to moving tasks by hand (it takes a later number).
6. **Marco is redrawn as shapes with joints** (`web/lodestar_marco.py`), not traced: a picture of pixels cannot bend an elbow. He hops in, taps the clipboard while the route on it draws itself, points out of the page, and ends in the operator's picture's pose: 9 s, once; a click plays it again. The arm that points is three drawings, because a hand seen end-on is another picture. The drawing is B's, shape for shape (one invisible shape left out); his paints are fixed and stand in it, most of them stops of gradients. The motion is CSS alone (`static/lodestar_launch.css`), and the rules outside it are the last pose.
7. **He stands where he disturbs nothing:** whole on the launch page, his small head as the header's mark, in one colour on the page after Quit. Never on a slide, an export or a print.
8. **The icon** is his head on an orange square, drawn from the page's own drawing by a developer's tool (`tools/lodestar/build_icon.py`, Chromium) and committed. A drawing with gradients is past what `desktop_icon.py` could draw with the standard library, so its painter went, 200 lines of it: the program only copies the committed file, which takes no time in the seconds before the browser opens.
9. The hero's headline punned on the old name ("One star to steer by"); it is "One guide to lead the way", and "Take a star fix" is "Show me the way". The six stage words stay.

10. **The launch page's opt-out starts afresh.** Both programs use the same address, so a "go straight to the studio" ticked in LODESTAR would have hidden Marco from the very person who asked for him. Marco has a key of his own; ticking the box again passes the page by.

11. **After his story he breathes and blinks, and Pause stops all of it.** Motion that starts by itself and goes on needs a control (WCAG 2.2.2). Pause freezes every part where it is, in the story too, and becomes Play; a click on him plays the story and lets go of the pause. Under reduced motion, and with scripting off (where no button could work), nothing moves and there is no button.
12. **The panel is gone from the launch page,** and Marco has the column: 495 px wide, as on the preview, from a window of 1,280 by 768 up with no scrolling. For that the six stages moved under both columns. The list that becomes a slide still teaches on the studio's empty page.
13. **In a narrow window** he comes first and is smaller, and the line that opens the handling notice wraps. It ran past a phone's edge before this, in LODESTAR 2.10.1 too (to 449 px in a window of 390), and the opened notice was cut off with it.

## 3. QC-3 — premises attacked

| Premise | Result |
|---|---|
| The name reaches the restore | FELL: it is written into every export (`program`), and nothing reads it. The marks are constants of their own |
| 2.10.1 can restore what Marco exports, and the other way | HELD, run with the real released archive: 6 exports each way, exported again, equal in every part but the name. The check went red when the two sessions' markings differed |
| No slide moves, and every old file opens | HELD, with the released archives themselves, read out of git: 39 files of 2.10.1 and of Marco (the example, the operator's 18 tasks, the pair, the Hard File, the long lists) hold 557 parts, and 122 of them differ, only in the program's name. 117 restores each way of those files, exported again: the same. Every file of the twelve older versions from 2.1.0 on (225 restores) gives back each task with its dates and % complete. One date moved in one part turns the comparison red |
| He fits at the preview's size on a laptop | FELL at first: with the stages under him he did not. HELD once they moved, measured at 1280 x 800, 1366 x 768, 1440 x 900 and 1920 x 1080 |
| He may cover the marking or the opened notice | FELL, by photograph: the two bars and the open notice are the same pixels with him and without him, in four views and four windows, and at sixteen more widths in one view, at the six moments he reaches furthest. Lifted over the notice by a test, he is seen at once |
| Pause can leave him half drawn or gone | FELL: a whole Marco in the story and after it. The browser takes up the pause one frame after the press (12 of 12), and nothing moves after that |
| The picture for reduced motion is the story's last moment | HELD, joint by joint to a thousandth |
| A picture of 16 pixels cannot be his head | FELL: two eyes, the glass, the cap and the shell read. Held by a test that refuses the old star |

## 4. UNVERIFIED

- **Whether the picture may ship in a NASA tool, and whether the name is free.** The lead cannot know either. The operator was told on 2026-12-28; it is theirs or their organisation's to settle before the kit goes to others.
- Windows and macOS: the shortcut, the icon and the starter are the same code as in 2.10.1 with other names; CI runs the starter on Windows, and the operator tested the kit there (2026-12-28: robot and Pause, both shortcuts, an old file restored, the version, all PASS). Nobody has started it on macOS.
- Firefox and Safari: not tried, as before. A browser may show the old tab icon for a while: its address did not change.

## 5. The independent review

Blind, on a frozen clone. It found no fault in an export, a restore or the CUI marking: 18 richer exports, equal both ways. It found nine smaller things, all mended: the inherited opt-out (decision 10), his head on the printed page after Quit, a portable `jre` the guide left behind, two tests that could not fail for what they claimed (a press, an invisible hand), and four texts. That was with robot A.

**A second one, with robot B (2026-12-28), blind, on a frozen clone and the built kit: GO.** It drew the same conclusion on every ask by its own probes, with the released archives of all thirteen versions. What it found, and what became of it:

- The top of his hop reached 3 px into the line that opens the handling notice, at 480 to 980 px wide. Mended; the check written for it then found the same hop over the credit's line at 1366 x 768, mended too (294 windows measured, none left).
- Four tests could pass with their claim false: a drawing put into the Compare export, a rule for windows of one width, an icon without his smile, a story without the hop and the taps. Each has a check now that goes red on the reviewer's own change.
- Left as they are, and told to the operator where they are his to choose: the headline gives way to the two others after 6.5 s, as it always did; the second stage still says STAR FIX; in a window of 980 px or less he comes first and the button is further down than in 2.10.1; breathing costs about a fifth of one processor core while the page is open (measured with no graphics card; nothing when paused).
- Older than this change: in Windows' forced colours the box "Go straight to the studio next time" looks ticked when it is not.

## 6. Consequences

- `test_lodestar_name.py` holds decisions 1, 2 and 4: a string that calls the program LODESTAR is red, and so is a mark that no longer does. `test_lodestar_marco_browser.py` holds 6, 7 and 11 to 13; `test_marco_icon_browser.py` holds 8.
- An old link to `lodestar/LODESTAR.pyz` on `main` is dead; links fixed to a commit still work.
- The .exe (Part F of `session22/NEXT-LEAD-PROMPT.md`) can now carry the final name.
- Pull requests #751 and #753 were written before the rename and change no file that `Marco.pyz` carries; both landed before this.
