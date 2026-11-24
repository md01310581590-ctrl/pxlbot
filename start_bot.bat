@echo off
chcp 65001 > nul
title Pxl Studio Bot Runner

echo ======================================================
echo   PXL STUDIO // ЗАПУСК СТУДИЙНОГО БОТА
echo ======================================================
echo.

echo [1/2] Проверка зависимостей...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo Ошибка при установке библиотек.
    pause
    exit /b
)

echo.
echo [2/2] Запуск бота...
echo.
python main.py

pause
