@echo off
chcp 65001 >nul
cd /d "%~dp0"
:loop
python main.py
timeout /t 5 >nul
goto loop
