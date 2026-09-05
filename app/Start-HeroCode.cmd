@echo off
chcp 65001 >nul
title HeroCode
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0Start-HeroCode.ps1"
if errorlevel 1 (
  echo.
  pause
)
