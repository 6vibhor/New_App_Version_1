@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"

set "PRIVATE_DIR=%USERPROFILE%\.nke_private"
if not exist "%PRIVATE_DIR%" mkdir "%PRIVATE_DIR%"
if not exist "%PRIVATE_DIR%\sessions" mkdir "%PRIVATE_DIR%\sessions"
if not exist "%PRIVATE_DIR%\logs" mkdir "%PRIVATE_DIR%\logs"

if not exist "%PRIVATE_DIR%\.auth_token" (
    uv run python -c "import secrets, pathlib; p = pathlib.Path.home() / '.nke_private' / '.auth_token'; p.write_text(secrets.token_hex(32), encoding='utf-8')"
)

set /p TOKEN=<"%PRIVATE_DIR%\.auth_token"
if "%STUDIO_PORT%"=="" if exist "%PRIVATE_DIR%\.env" (
    for /f "usebackq tokens=1,2 delims==" %%A in ("%PRIVATE_DIR%\.env") do (
        if /I "%%~A"=="STUDIO_PORT" set "STUDIO_PORT=%%~B"
    )
)
if "%STUDIO_PORT%"=="" set "STUDIO_PORT=8782"

start "Nalanda Conundrum & Viva Voce Studio (App 2) Backend" /B uv run uvicorn backend.server:app --host 127.0.0.1 --port %STUDIO_PORT%

for /L %%I in (1,1,30) do (
    uv run python -c "import urllib.request, urllib.error, sys; exec('try:\n s=urllib.request.urlopen(\"http://127.0.0.1:%STUDIO_PORT%/api/health\", timeout=1).status\nexcept urllib.error.HTTPError as e:\n s=e.code\nsys.exit(0 if s in (200, 401) else 1)')" >nul 2>&1
    if not errorlevel 1 goto :ready
    timeout /t 1 /nobreak >nul
)
:ready
set "BOOT_URL=http://127.0.0.1:%STUDIO_PORT%/auth/bootstrap?token=%TOKEN%"
if exist "%ProgramFiles%\Google\Chrome\Application\chrome.exe" (
    start "" "%ProgramFiles%\Google\Chrome\Application\chrome.exe" --app="%BOOT_URL%"
) else if exist "%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe" (
    start "" "%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe" --app="%BOOT_URL%"
) else if exist "%LocalAppData%\Google\Chrome\Application\chrome.exe" (
    start "" "%LocalAppData%\Google\Chrome\Application\chrome.exe" --app="%BOOT_URL%"
) else (
    start "" "%BOOT_URL%"
)
