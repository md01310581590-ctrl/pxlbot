@echo off
chcp 65001 >nul
taskkill /F /IM python.exe /T >nul 2>&1
taskkill /F /IM pythonw.exe /T >nul 2>&1
echo ===================================================
echo Фоновый процесс бота успешно остановлен!
echo ===================================================
pause
