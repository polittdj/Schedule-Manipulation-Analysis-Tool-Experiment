@echo off
rem LODESTAR - One-Pager Studio. Created by David Politte (david.j.politte@nasa.gov).
rem Double-click to start LODESTAR. Keep the window open while you work; close it to stop.
title LODESTAR - One-Pager Studio
rem A program that is only NAMED python is not enough: Windows has a stand-in, python.exe, that
rem starts no Python and only names the Microsoft Store. So each one is asked to end with code 10,
rem which only a Python that runs can do ("cmd /c": the python of some tools is a .bat file;
rem -E: whatever this computer's PYTHON... settings say).
rem What py says is left in view (it may be fetching a Python); what the stand-in says is not.
where py >nul 2>&1
if errorlevel 1 goto :trypython
cmd /d /c py -3 -E -c "raise SystemExit(10)"
if %errorlevel%==10 goto :withpy
:trypython
cmd /d /c python -E -c "raise SystemExit(10)" >nul 2>&1
if %errorlevel%==10 goto :withpython
echo.
echo LODESTAR needs Python 3.10 or newer, and found none that works on this computer.
echo.
echo What to do:
echo   1. Open  https://www.python.org/downloads/windows/  in your browser.
echo   2. Under a version of 3.10 or higher, click "Windows installer (64-bit)", and run it.
echo      Clear the box "Use admin privileges when installing py.exe": then it needs none.
echo   3. Double-click LODESTAR again.
echo.
echo If Windows names the Microsoft Store when you type "python": that is a stand-in that comes
echo with Windows, not Python. Do the three steps above.
echo The Install Guide, "A computer without Python", has more.
echo.
pause
goto :eof
:withpy
py -3 "%~dp0LODESTAR.pyz" %*
goto :done
:withpython
python "%~dp0LODESTAR.pyz" %*
:done
if errorlevel 1 pause
