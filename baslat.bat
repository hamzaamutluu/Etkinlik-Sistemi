@echo off
chcp 65001 >nul
title AhmOrganizasyon Sunucusu
cd /d "%~dp0"

REM Onceki acik sunucu varsa kapat ki her zaman en guncel site versiyonu acilsin
powershell -NoProfile -Command "$venvPy = '%~dp0.venv\Scripts\python.exe'; Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { $_.ExecutablePath -eq $venvPy } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"

echo ===================================================
echo   AhmOrganizasyon Sunucusu Calisiyor (Guncel Surum)
echo   Adres: http://127.0.0.1:5000
echo   Isiniz bittiginde bu pencereyi kapatabilirsiniz.
echo ===================================================
echo.

start "" powershell -NoProfile -WindowStyle Hidden -Command "Start-Sleep -Seconds 2; Start-Process 'http://127.0.0.1:5000'"
".\.venv\Scripts\python.exe" app.py
