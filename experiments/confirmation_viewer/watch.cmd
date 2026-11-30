@echo off
chcp 65001 >nul
title fleetcal E01P - live progress
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0watch.ps1"
