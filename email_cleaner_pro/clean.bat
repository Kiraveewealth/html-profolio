@echo off
REM Clean script for Email Cleaner Pro
REM Removes build artifacts and temporary files

echo ============================================
echo Email Cleaner Pro - Clean Script
echo ============================================
echo.

echo Removing build directories...
if exist "build" (
    rmdir /s /q "build"
    echo   Removed: build/
) else (
    echo   Not found: build/
)

if exist "dist" (
    rmdir /s /q "dist"
    echo   Removed: dist/
) else (
    echo   Not found: dist/
)

echo Removing spec files...
del /q *.spec 2>nul
if errorlevel 1 (
    echo   No spec files found
) else (
    echo   Removed: *.spec
)

echo Removing Python cache...
for /d /r . %%d in (__pycache__) do @if exist "%%d" rd /s /q "%%d"
echo   Removed: __pycache__/ directories

echo Removing Release folder...
if exist "Release" (
    rmdir /s /q "Release"
    echo   Removed: Release/
) else (
    echo   Not found: Release/
)

echo.
echo ============================================
echo Cleanup completed!
echo ============================================

exit /b 0
