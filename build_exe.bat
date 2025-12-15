@echo off
echo ===========================================
echo      Building POS System Executable
echo ===========================================

echo 1. Installing/Verifying Requirements...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo Error installing requirements.
    pause
    exit /b %errorlevel%
)

echo.
echo 2. Cleaning previous builds...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist *.spec del *.spec

echo.
echo 3. Running Build Script...
python build.py
if %errorlevel% neq 0 (
    echo Error during build process.
    pause
    exit /b %errorlevel%
)

echo.
echo ===========================================
echo      SUCCESS!
echo ===========================================
echo Executable is ready: dist\DesktopPOS.exe
echo Data Persistence: pos.db will be created next to the .exe
echo.
pause
