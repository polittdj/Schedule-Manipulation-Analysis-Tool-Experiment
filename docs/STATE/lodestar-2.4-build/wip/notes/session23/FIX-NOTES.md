# Fixer notes, verifier round 1 of 2.8.1 (ruling R-A192-11; F7 is the lead's)
Scratch: /tmp/claude-0/s/044530189803/scratchpad/fix/ (geo.py, toast.py, same2.py, mutrun.py, mutf1.py; their outputs beside them). No verifier probe was edited.
- **F1.** `#lsRoot>.ls-mark-bar` is `position:sticky`, `.top{top:0}` and `.bottom{bottom:0}` (lodestar_studio.css). The frame hides its overflow but is a scroll
  container, so a bar holds in a low window AND when the focus scrolls the frame. Only `#lsRoot`: the launch page's `.ls-root` keeps `relative`.
  - What does not fit goes under the foot's bar. At 360 px wide the menu bar is wholly above it from 220 px high; from 200 to 219 its lower part is under it.
  - Credit strip, 1,000 px and less, at any height: the key hints go (Help > Keyboard shortcuts lists them), the handling notice's line wraps. At 360 px with
    scripting: 143 px high before, 65 now (2.8.0: 143, with the notice's line cut off at the window's right edge).
  - "Nothing covers a bar" was untrue of two more things, in 2.8.0 as well: the OPEN handling notice (z 90) covered the foot's bar in any window under about 500 px, and
    at 360 px wide even at 720; three messages at once covered the top bar under about 300 px. The notice is now z 32 (over the menu bar's 30, under the marking bars' 35)
    and scrolls; the messages stop under the top bar at 450 px high and less.
  - NOT changed: the command palette, the full-screen slide and the tour dim the whole frame, the bars included, as in 2.8.0 (their z is over 35 by design).
  - Against 206dad03, scripting on and off, 55 comparisons, 0 differ (same3.py): screens at 1301 and 1440 px (450 to 900 high), the launch page at seven sizes, the print
    media on screen, twelve printed PDFs rasterised, the stopped page's bytes. Two false alarms on the way: a probe that printed with the SCREEN media forced (no user's
    print does; a sticky bar lands mid-sheet there), and one screenshot taken under load that a repeat did not show.
- **F5.** The short form is `not traced: the date of its {detail} constraint or its start`.
- **F6.** The record's two rules are `_check_carries` and `_check_push_pair`; `check_format` and `restore_payload` both call them, so the Title meets the record's own sentences.
  A Title whose colours are an EMPTY list (a format 6 that carries nothing) is still accepted, as in 2.8.0: the ruling is on 2.8.1's two rules.
- **F2, F3.** `tests/lodestar/test_lodestar_options_marking.py`: nine options (a colour, each background, both, the switch, the switch over a background), both markings, four carriers.
- **F4.** Bars by name, a menu's LAST entry met by the pointer, and a 90-character swimlane name on every carrier.
- Red first and mutants: L01 to L05, R16, H04, H05, H07 all red by name; so are my own (mutf1.py: X the sheet, Y the Title's rules, Z the short form).
  A first version gave the notice a row of its own; its mutant survived (the strip is SHORTER without), so the rule was taken out.
- Bytes: 158 slides (136 deck cases, 22 sessions of 2.8.0's), 790 files, records and layouts against 932d0e8e: 0 differ.
