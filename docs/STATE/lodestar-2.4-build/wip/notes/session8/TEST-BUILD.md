# LODESTAR 2.5 — the TEST BUILD of 2026-12-05 (ET) for the operator's own Windows laptop (the newest: use this one)

**What it is.** `lodestar/LODESTAR.pyz` at commit `ab48e3ec`, with ALL of stage C but ruling 16: 1,725,242 bytes, 59
members, SHA-256 `22e131909f21ff3748dd584713f03f82dc9eb5474bc4dbee24a7366f4f25affd`. Its screen still says "LODESTAR
2.4.0" (the number moves at close-out). Built and verified by agents on Opus, every result re-run by the lead; the
Fable attack (stage E) has NOT run. Nothing here has run on Windows, except CI's port test on a Windows machine.

**New since the build of 2026-12-04.** The page no longer reloads on each press. A new month's file dropped on a slot
keeps the fields you chose. One button copies the other schedule's fields. A pick-list of the selected tasks sets the
driving-slack target (or type any Unique ID). A schedule is described in "tasks", not "rows". Another web page cannot
read LODESTAR's data. With scripting off the page says so and still works by its plain buttons.

**Still NOT in.** The slide does not draw the % complete shading, the extra fields or driving slack beside each bar
(stage D2: planned, not built) — they are in the tables under the slide (DATA) and in the Excel export. Ruling 16.

**A tip from the lead's own run on the `Large Test File` pair.** If every task in the target pick-list is a summary
task, no slack number shows (the page says why): choose the swimlane field and the flag so that ordinary tasks are
selected, or type the Unique ID of an ordinary task as the target.

## The steps (PowerShell, one at a time)

1. `New-Item -ItemType Directory -Force "$env:USERPROFILE\LODESTAR-test"`
2. `Invoke-WebRequest -Uri "https://raw.githubusercontent.com/polittdj/Schedule-Manipulation-Analysis-Tool-Experiment/ab48e3ecd609efd718c2f8ee253d54ecdf5bdfb5/lodestar/LODESTAR.pyz" -OutFile "$env:USERPROFILE\LODESTAR-test\LODESTAR.pyz"`
3. `(Get-FileHash "$env:USERPROFILE\LODESTAR-test\LODESTAR.pyz" -Algorithm SHA256).Hash`
   (it must read `22E131909F21FF3748DD584713F03F82DC9EB5474BC4DBEE24A7366F4F25AFFD`)
4. `Set-Location "$env:USERPROFILE\LODESTAR-test"`
5. `python .\LODESTAR.pyz --no-shortcut --no-browser`
6. In Microsoft Edge: Ctrl+Shift+N (an InPrivate window), then the address the PowerShell window prints.

As handed to the operator at 13:36Z. The address was fetched from this container: 1,725,242 bytes, the SHA-256 above.
No step was run on Windows. The three laptop notes at the end of this file still hold.


## The test build's own Desktop icon (asked by the operator 2026-12-05 23:38Z; given 23:46Z)

A shortcut **LODESTAR 2.5 TEST** on the Desktop, with its own picture (a gold tile, a navy star, a teal dot — the released
LODESTAR's is a navy tile with a gold star). It starts the archive of steps 1-3 with `--no-shortcut`, so the released
LODESTAR's own shortcut is never re-pointed at the test build; a PowerShell window shows the address and the default
browser opens. After steps 1-3 above:

A. `Invoke-WebRequest -Uri "https://raw.githubusercontent.com/polittdj/Schedule-Manipulation-Analysis-Tool-Experiment/0805d0be8513dfe1b1fe591158464591ae97034a/docs/STATE/lodestar-2.4-build/wip/notes/session8/test-build/LODESTAR-2.5-test.ico" -OutFile "$env:USERPROFILE\LODESTAR-test\LODESTAR-2.5-test.ico"`
B. `$s = (New-Object -ComObject WScript.Shell).CreateShortcut("$([Environment]::GetFolderPath('Desktop'))\LODESTAR 2.5 TEST.lnk"); $s.TargetPath = (Get-Command python).Source; $s.Arguments = "`"$env:USERPROFILE\LODESTAR-test\LODESTAR.pyz`" --no-shortcut"; $s.WorkingDirectory = "$env:USERPROFILE\LODESTAR-test"; $s.IconLocation = "$env:USERPROFILE\LODESTAR-test\LODESTAR-2.5-test.ico,0"; $s.Description = "LODESTAR 2.5 test build"; $s.Save()`

The `.ico`: 6,592 bytes, SHA-256 `a954410027e5279df52de21e05359c9c3a8db471b019a28b1dd84bd16d1b8ec7` (the address was
fetched from this container). Line B mirrors the product's own `shortcut.powershell_script`. **UNVERIFIED: both lines on
Windows** (no PowerShell in the build container). THE PORT TEST with it: double-click, read the port in the address,
press Quit on the page, double-click again, read the port again.

---

# (earlier) the TEST BUILD of 2026-12-04 (ET)

**What it is.** `lodestar/LODESTAR.pyz` as rebuilt with stage C's CORE in: 1,688,064 bytes, 59 members, SHA-256
`9fd8b48f23c69879bf6a806fa384d9070b1368123cea3a1ca3d7513051ee4934`. Its screen still says "LODESTAR 2.4.0": the number
moves at close-out (stage F). **Builder + lead checked; NOT independently verified** (the operator's choice, 2026-12-05
02:03Z: "Test build now" — the verifier runs after the reset, before anything merges). Nothing here has run on Windows.

**What you can do in it.** Drop a `.mpp` on the Timeline or on the two Compare slots. Under the slot a card opens: pick
the swimlane field (Text1-Text30) and the include flag (Flag1-Flag20), press **Apply fields**; add up to six extra
fields, remove any. On Compare with a `.mpp` in both slots: type the driving-slack target's Unique ID, press **Set
target**; **Show / Hide driving slack**; **Show / Hide the change from PRIOR**; **Clear the target**.

**What is NOT in yet (after the reset).** The slide does not draw the % complete shading, the extra fields or the
driving slack beside each bar: they are in the tables under the slide (DATA) and in the Excel export. Each press
reloads the page. A file dropped ON a card is not taken: drop it on the slot above the card. A new monthly file on a
slot starts with no fields chosen. The delta basis (ruling 16) is not built.

**Your .mpp must carry** a Text field for the swimlane and a Flag field (Flag1-Flag20) set to Yes on the tasks to draw.
A file with no Flag field draws nothing, and the card says so.

## The steps (PowerShell, one at a time)

1. `New-Item -ItemType Directory -Force "$env:USERPROFILE\LODESTAR-test"`
2. `Invoke-WebRequest -Uri "https://raw.githubusercontent.com/polittdj/Schedule-Manipulation-Analysis-Tool-Experiment/ced1bfd1ba361d758e057ac5c7c49b3494a44cb2/lodestar/LODESTAR.pyz" -OutFile "$env:USERPROFILE\LODESTAR-test\LODESTAR.pyz"`
3. `(Get-FileHash "$env:USERPROFILE\LODESTAR-test\LODESTAR.pyz" -Algorithm SHA256).Hash`
   (it must read `9FD8B48F23C69879BF6A806FA384D9070B1368123CEA3A1CA3D7513051EE4934`)
4. `Set-Location "$env:USERPROFILE\LODESTAR-test"`
5. `python --version`  (3.10 or newer)
6. `python .\LODESTAR.pyz --no-shortcut --no-browser`
7. In Microsoft Edge: Ctrl+Shift+N (an InPrivate window), then the address the PowerShell window prints
   (`http://127.0.0.1:47810/onepager` when that port is free).

Stop it with **Quit** on the page. `--no-shortcut` keeps the test build from writing a Desktop shortcut; `--no-browser`
keeps it from opening the default browser's ordinary window, so the page is first seen InPrivate (note (a) below).
As handed to the operator at 02:24Z. The address was checked from this container: it serves 1,688,064 bytes with the
SHA-256 above. No step was run on Windows.

## The three laptop notes (session 7's list)

- **(a) Your browser.** LODESTAR sends nothing to any network. The BROWSER has features of its own that can send what
  a page shows or what you type (Microsoft Edge: Find on page's related matches, Translate, writing assistance, the
  sidebar). Open LODESTAR in an InPrivate window, or switch those features off. True of POLARIS and LODESTAR 2.2-2.4
  as well. UNVERIFIED on the operator's machine. Also: while LODESTAR runs, another program on the same computer, or
  another person signed in to it, can read its pages (R-L1 (4)).
- **(b) POLARIS, not LODESTAR (#754).** A POLARIS updated over an installed v1.0.312 keeps an `opentelemetry-api` it
  never uses: `pip uninstall opentelemetry-api` in POLARIS's own environment, or a fresh install.
- **(c) Java and the converter.** A `.mpp` needs Java 17 or newer and the `mpxj` converter folder. LODESTAR looks for
  the Java POLARIS uses (`%LOCALAPPDATA%\Programs\Microsoft\jdk-17.0.19+10`) and borrows POLARIS's converter
  (`%LOCALAPPDATA%\ScheduleForensics\tools\mpxj`). UNVERIFIED on Windows end to end. Start LODESTAR from its own folder
  (step 4): a `java.exe` in the folder you start it from would be found before PATH's (simulated only, D-W1). If a
  `.mpp` is refused, the page says why by name: send that sentence back.
