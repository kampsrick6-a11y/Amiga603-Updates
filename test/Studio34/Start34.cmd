@echo off
setlocal
cd /d "%~dp0" || exit /b 1
py -3 -I -B Studio34.py
if errorlevel 1 (
 echo Studio 3.4 kon niet starten. Controleer Python 3.12 of nieuwer met Tk en py.
 pause
)
