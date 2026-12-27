# LODESTAR 2.10.1: Install Guide

LODESTAR turns an Excel list or a Microsoft Project schedule into a one-page timeline and a PowerPoint slide. This guide puts it on a computer that has never had it. Each step is one action, with what you must see after it. Windows comes first, then macOS and Linux.

You need the file `LODESTAR-2.10.1.zip` and about 15 minutes. The User Manual is in the same zip.

## Windows

### What the computer needs

| What | When | Notes |
|---|---|---|
| Python 3.10 or newer | Always | See *A computer without Python* below. |
| Java 17 or newer | Only to open `.mpp` files | Not needed for an Excel list or a schedule saved as XML. See *A computer without Java* below. |
| Edge or Chrome | Always | A current Microsoft Edge or Google Chrome. If LODESTAR opens in another browser, copy the address from there into one of these. |

LODESTAR itself needs no internet, no administrator rights and no installer. On a computer that your organization manages, look for Python and Java in its own software catalogue first, or ask the help desk.

### Check the computer

1. Open the Start menu, type `cmd` and press Enter. **You see** a black window with a line that ends in `>`.
2. Type `py -3 --version` and press Enter. **You see** `Python 3.10` or a higher number, for example `Python 3.13.1`. If `py` is not known, type `python --version`. If that shows 3.10 or higher, go on, and type `python` wherever this guide says `py -3`. If it says that Python was not found and names the Microsoft Store, that is not Python but a stand-in that comes with Windows. If neither shows a number of 3.10 or higher, follow *A computer without Python* below.
3. Only if you will open `.mpp` files: type `java -version` and press Enter. **You see** a version of 17 or higher in the first line. If you see an error or a lower number (Java 8 calls itself `1.8`), follow *A computer without Java* below.

### Unpack LODESTAR

4. Right-click `LODESTAR-2.10.1.zip` and choose **Properties**. If there is an **Unblock** box at the bottom, tick it and press **OK**. If there is no such box, press **OK**. Do this before you unpack: the mark goes with every file.
5. Decide where LODESTAR will stay, for example your own user folder, `C:\Users\your name`. Do not use Downloads, a temporary folder or a shared drive: the Desktop shortcut points at this place.
6. Right-click the zip, choose **Extract All…**, pick that folder and press **Extract**. **You see** a folder `LODESTAR-2.10.1` with `LODESTAR.bat`, `LODESTAR.pyz`, a folder `mpxj` and these guides. Keep them together.

### Start it

7. Open the folder and double-click `LODESTAR.bat`. **You see** a small text window that says *LODESTAR 2.10.1*, and then your browser with the page *One list. One slide. One star to steer by.* **Leave the small window open while you work.**
8. Look at your Desktop. **You see** a new shortcut named **LODESTAR**. From now on, start LODESTAR with it. (If it is missing, see the table at the end.)

### Test it

9. In the browser, press **Skip to the studio**. **You see** the Timeline page. At the bottom right, above the coloured strip, it says `LODESTAR 2.10.1`: that is the version you run.
10. Press **Load the example list**. **You see** a slide with three swimlanes and, over it, a short tour. Press Esc to close the tour.
11. Open the **File** menu and choose **Export PowerPoint**. **You see** `example-list.pptx` in your downloads. Open it in PowerPoint: it is the same slide.
12. Only for `.mpp` files: open **File**, choose **Open a list or a schedule…**, press **Choose a file** and pick a schedule. **You see** *Read (your file): (number) tasks.* Python, Java and the converter all work. *Nothing is drawn yet* is right: a schedule first needs two choices (User Manual, chapter 4).
13. To stop, press **Quit** at the top right. **You see** *LODESTAR has stopped.* You can close the tab.

### A computer without Python

1. Open [python.org/downloads/windows](https://www.python.org/downloads/windows/). Under a version of 3.10 or higher, click **Windows installer (64-bit)**. **You see** a file such as `python-3.14.11-amd64.exe` in your downloads. Do not take the *Python install manager* at the top of that page: it fetches Python from the internet later.
2. Double-click the file. On its first page clear the box **Use admin privileges when installing py.exe**: then you need no administrator rights. Press **Install Now**.
3. Close the black window and start again at step 1 of *Check the computer*.

### A computer without Java

Choose one of these three ways. Do not use java.com: it gives Java 8, which is too old.

- **Save as XML.** In MS Project choose **File > Save As**, pick **XML Format**, and load that `.xml` file. It gives the same slide and needs no Java.
- **Install Java.** Get it from [adoptium.net](https://adoptium.net/temurin/releases/): Temurin, version 21, Windows, x64, the `.msi` file. Double-click it. It may ask for an administrator.
- **A portable Java**, without administrator rights. From the same page take the `.zip` file. Make a folder named `jre` beside `LODESTAR.pyz`. Right-click the Java zip, choose **Extract All…**, and pick the `jre` folder itself: if Windows adds the zip's name at the end of the box, delete that part. **You see** one folder in `jre`, whose name begins with `jdk-21`, and in it a folder `bin`.

### A computer without internet

On a computer with internet, get three files: `LODESTAR-2.10.1.zip`; the **Windows installer (64-bit)** of Python, as above (not the install manager); and, for `.mpp` files, the portable Java `.zip`. Carry them over in the way your organization allows, install Python, and follow the steps above. Nothing else is fetched, then or later.

### Update an older LODESTAR

1. Press **Quit** in the old LODESTAR.
2. Unblock and unpack the new zip in another place (steps 4 to 6).
3. Copy the new `LODESTAR.pyz` into the old folder, over the old one. Copy the new `mpxj` folder over the old one too: LODESTAR runs only the converter it was built with.
4. Start LODESTAR with your usual shortcut. At the bottom right the page shows the new version.

### Remove it

Press **Quit**, then delete three things: the folder you unpacked, the **LODESTAR** shortcut on the Desktop, and one small folder. To find it, type `%LOCALAPPDATA%` into the address bar of a File Explorer window, press Enter, and delete the folder **LODESTAR** you see there. It holds only the shortcut's icon and a one-line note. Your exported files stay where you saved them.

### What you see, what to do

| What you see | What to do |
|---|---|
| *LODESTAR needs Python 3.10 or newer, and found none that works on this computer.* | Do the steps that the small window shows, or follow *A computer without Python*. Then double-click `LODESTAR.bat` again. |
| Windows says that Python was not found and names the Microsoft Store | That is a stand-in that comes with Windows, not Python. Follow *A computer without Python*. |
| *LODESTAR needs Python 3.10 or newer (this is 3.…).* | That Python is too old. Install a newer one. |
| The small window opens, but no browser | Open the address the small window shows, for example `http://127.0.0.1:47810/onepager`. |
| *LODESTAR is not answering — is its window still open?* | The small window was closed. Start LODESTAR again and load your file again. |
| *No Java runtime was found …* | See *A computer without Java*. If the `jre` folder is there, open it: the folder `bin` must be in it, or one folder further down. If `bin` lies deeper, move the folder that holds it up into `jre`. |
| *The .mpp converter was not found …* | The `mpxj` folder is not beside `LODESTAR.pyz`. Unpack the whole zip again. |
| No shortcut, or it stopped working after you moved the folder | In the LODESTAR folder, click the address bar, type `cmd`, press Enter, then type `py -3 LODESTAR.pyz --shortcut`. |

## macOS

You need Python 3.10 or newer from [python.org](https://www.python.org/downloads/macos/) and Google Chrome or Microsoft Edge; for `.mpp` files only, also Java 17 or newer from adoptium.net. If LODESTAR opens in Safari, copy its address into Chrome or Edge.

1. Double-click `LODESTAR-2.10.1.zip`. **You see** the folder `LODESTAR-2.10.1`.
2. Move that folder to a place where it can stay, for example your home folder.
3. Double-click `LODESTAR.command`. **You see** a Terminal window, and then the LODESTAR page in your browser. If macOS refuses to open the file, close the message, open **System Settings > Privacy & Security**, scroll down, press **Open Anyway** and confirm. (On macOS 14 or older you can also right-click the file and choose **Open**.)
4. Test it as in steps 9 to 13 above. **Quit** on the page stops LODESTAR.

The first start puts **LODESTAR** on your Desktop. Opened from there it has no window of its own: stop it with **Quit**. To update, put the new `LODESTAR.pyz` and `mpxj` in place of the old ones. To remove it, delete the folder, the Desktop icon and `~/Library/Application Support/LODESTAR`.

If the file does not start, open Terminal and type `python3 --version`. A number below 3.10, or an error, means that Python is missing or too old.

## Linux

You need Python 3.10 or newer (`python3 --version`) and Google Chrome or Microsoft Edge; for `.mpp` files only, also Java 17 or newer (`java -version`). If LODESTAR opens in another browser, copy its address into Chrome or Edge.

1. Unpack the zip where it can stay: `unzip LODESTAR-2.10.1.zip`. **You see** the folder `LODESTAR-2.10.1`.
2. Open a terminal in that folder and type `sh lodestar.sh`. **You see** the line *LODESTAR 2.10.1 — One-Pager Studio*, and then the page in your browser. If no browser opens, the terminal says which address to open.
3. Test it as in steps 9 to 13 above. **Quit** on the page, or Ctrl+C in the terminal, stops LODESTAR.

The first start puts `LODESTAR.desktop` on your Desktop, where there is one. Your desktop may ask you once to *allow launching*. To update, put the new `LODESTAR.pyz` and `mpxj` in place of the old ones. To remove it, delete the folder, the Desktop file and `~/.local/share/lodestar`.

Keep the folder one that only you can change: LODESTAR refuses an `mpxj` folder that another user of the computer can write to.

---

Created by David Politte. Questions or issues: [david.j.politte@nasa.gov](mailto:david.j.politte@nasa.gov)
