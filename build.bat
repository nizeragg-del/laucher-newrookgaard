@echo off
chcp 65001 >nul
title New Rookgaard Launcher - Build

echo ========================================
echo  New Rookgaard Launcher - Build Script
echo ========================================
echo.

echo Limpando builds anteriores...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo.
echo Instalando dependencias...
pip install -r requirements.txt

echo.
echo Compilando com PyInstaller...
pyinstaller --onefile --windowed --name "NewRookgaard-Launcher" ^
    --icon "assets/launcher.ico" ^
    --add-data "assets/ui;assets/ui" ^
    --hidden-import core.updater ^
    --hidden-import ui.assets ^
    --hidden-import ui.styles ^
    --hidden-import ui.main_window ^
    --collect-data PyQt6 ^
    main.py

echo.
echo === BUILD CONCLUIDO ===
echo.
dir /B dist\*.exe
echo.
pause
