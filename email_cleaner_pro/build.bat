@echo off
REM Build script for Email Cleaner Pro
REM Creates a standalone Windows executable using PyInstaller

echo ============================================
echo Email Cleaner Pro - Build Script
echo ============================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    exit /b 1
)

REM Check if required packages are installed
echo Checking dependencies...
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo Installing PyInstaller...
    pip install pyinstaller
)

pip show chardet >nul 2>&1
if errorlevel 1 (
    echo Installing chardet...
    pip install chardet
)

echo.
echo Cleaning previous builds...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"
if exist "*.spec" del /q "*.spec"

echo.
echo Building EmailCleanerPro.exe...
echo.

REM Run PyInstaller with optimized settings
pyinstaller ^
    --onefile ^
    --windowed ^
    --noconsole ^
    --name "EmailCleanerPro" ^
    --icon="assets\icons\app_icon.ico" ^
    --add-data "assets;assets" ^
    --hidden-import=tkinter ^
    --hidden-import=tkinter.ttk ^
    --hidden-import=tkinter.filedialog ^
    --hidden-import=tkinter.messagebox ^
    --collect-all tkinter ^
    --optimize=2 ^
    --clean ^
    main.py

if errorlevel 1 (
    echo.
    echo ERROR: Build failed!
    exit /b 1
)

REM Create Release folder
echo.
echo Creating Release folder...
if not exist "Release" mkdir "Release"
copy /Y "dist\EmailCleanerPro.exe" "Release\"

echo.
echo ============================================
echo Build completed successfully!
echo Executable location: Release\EmailCleanerPro.exe
echo ============================================
echo.

REM Show file size
for %%A in ("Release\EmailCleanerPro.exe") do echo File size: %%~zA bytes

exit /b 0
