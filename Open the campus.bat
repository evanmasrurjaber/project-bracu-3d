@echo off
rem Starts a small web server on this computer only and opens the campus in your browser.
cd /d "%~dp0"
title Project BRACU 3D
powershell -NoProfile -ExecutionPolicy Bypass -File "tools\serve.ps1"
if errorlevel 1 pause
