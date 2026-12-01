@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0.."

echo [1/5] Setting up Python environment via uv sync...
uv sync
if errorlevel 1 exit /b 1

echo [2/5] Installing frontend dependencies and building UI...
pushd frontend
call npm ci
if errorlevel 1 (popd & exit /b 1)
call npm run build
if errorlevel 1 (popd & exit /b 1)
popd

echo [3/5] Ensuring databases directory exists...
if not exist "databases" mkdir "databases"

echo [4/5] Building Nalanda-Oxford Studio.exe...
uv pip install pyinstaller
if errorlevel 1 exit /b 1
uv run python installer\build_exe.py
if errorlevel 1 exit /b 1

echo [5/5] Installing Nalanda-Oxford Studio.exe to Desktop...
copy /Y "Nalanda-Oxford Studio.exe" "%USERPROFILE%\Desktop\Nalanda-Oxford Studio.exe" >nul
if errorlevel 1 exit /b 1

echo.
echo Installation complete!
echo Desktop launcher: %USERPROFILE%\Desktop\Nalanda-Oxford Studio.exe
echo Databases folder: %CD%\databases\
endlocal
