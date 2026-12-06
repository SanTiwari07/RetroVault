@echo off
setlocal
powershell.exe -NoProfile -File "%~dp0scripts\windows.ps1" backup %*
if errorlevel 1 (
  pause
  exit /b 1
)
