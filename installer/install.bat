@echo off
setlocal

REM ========================================================================
REM This script is meant to be run to initialise the environment for LeoAuth.
REM Must be executed with administrative privileges during installation.
REM ========================================================================

REM Define the LeoAuth registry paths.
set "REG_PATH=HKLM\SOFTWARE\LeoManage\LeoAuth"

REM Define the application version.
set "APP_VERSION=1.0.1"

REM Generate the current timestamp in ISO 8601 format.
for /f "delims=" %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyy-MM-ddTHH:mm:ss.ffffff"') do set "SETUP_TIMESTAMP=%%i"
if not defined SETUP_TIMESTAMP exit /b 1

REM Create the LeoAuth registry key if it does not exist.
reg add "%REG_PATH%" /f /reg:64
if errorlevel 1 exit /b 1

REM Configure the default timeout value if missing.
reg query "%REG_PATH%" /v time_out /reg:64 >nul 2>&1
if errorlevel 1 (
    reg add "%REG_PATH%" /v time_out /t REG_DWORD /d 10 /f /reg:64
    if errorlevel 1 exit /b 1
)

REM Configure the hello_there value if missing.
reg query "%REG_PATH%" /v hello_there /reg:64 >nul 2>&1
if errorlevel 1 (
    reg add "%REG_PATH%" /v hello_there /t REG_DWORD /d 0 /f /reg:64
    if errorlevel 1 exit /b 1
)

REM Configure the application version.
REM Type: REG_SZ
reg add "%REG_PATH%" /v version /t REG_SZ /d "%APP_VERSION%" /f /reg:64
if errorlevel 1 exit /b 1

REM Configure the setup timestamp.
REM Type: REG_SZ
reg add "%REG_PATH%" /v setup_time_stamp /t REG_SZ /d "%SETUP_TIMESTAMP%" /f /reg:64
if errorlevel 1 exit /b 1

REM Configure the initialised status.
REM Type: REG_DWORD
REM Default value: 1
reg add "%REG_PATH%" /v initialised /t REG_DWORD /d 1 /f /reg:64
if errorlevel 1 exit /b 1

REM Exit successfully.
endlocal
exit /b 0