# Robot B: the drawing the operator chose for Marco's launch page (2026-12-28)
A hand-over from lead A197 to the session that owns pull request #784. It is not to be merged on its own.
The operator, on `Marco-load-page-preview.html`: "Build Marco like this". Then, on `Marco-A-or-B.png` (A is #784's robot, B this one): "Use robot B".

- `marco_robot.py.txt`: `ROBOT_SVG`, `WORDMARK_SVG`, `HEAD_SVG` (no ids; for the header and small icons). Std-lib, no `style=` attribute, vector only.
- `marco_robot.css.txt`: the movement. 9 s, once: he hops in, taps the clipboard while the route draws itself, points at the reader, ends in the operator's picture's pose; then he breathes, blinks, and his needle and antennae move. Reduced motion and print: the last pose, still.
- `icon.py.txt`: his head at 256 to 16 px, two drawings (needs `marco_robot.py` beside it and Chromium; a developer's tool).
- What the operator saw: the robot at about 440 px on a 1280 px page, alone at the right (no "How it works" panel), a light glow behind him, a click plays him again, the words "One guide to lead the way." and "Show me the way".

Not checked: the three dark views; the program's own page and its CSP; Firefox and Safari; overlap with the opened handling notice; a way to stop the small movements that go on after the story (WCAG 2.2.2 asks for one past 5 s).
