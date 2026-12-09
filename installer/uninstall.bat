@echo off
setlocal

REM Define the LeoAuth registry paths.
set "REG_PATH_HKLM=HKLM\SOFTWARE\LeoManage\LeoAuth"
set "PROFILE_LIST=HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\ProfileList"

REM Delete the machine-level LeoAuth registry keys.
reg delete "%REG_PATH_HKLM%" /f /reg:64 >nul 2>&1
reg delete "%REG_PATH_HKLM%" /f /reg:32 >nul 2>&1

REM Enumerate all registered user profiles.
for /f "delims=" %%K in ('reg query "%PROFILE_LIST%" /reg:64 ^| findstr /i "S-1-5-21-"') do (
    for %%S in ("%%K") do call :CLEAN_USER "%%~nxS" "%%K"
)

REM Delete the current user's LeoAuth credential.
cmdkey /delete:LeoAuth-R >nul 2>&1

endlocal
exit /b 0

:CLEAN_USER

REM Check whether the user's registry hive is already loaded.
reg query "HKU\%~1" >nul 2>&1
if not errorlevel 1 (
    reg delete "HKU\%~1\Software\LeoManage\LeoAuth" /f
    exit /b 0
)

REM Locate the user's profile directory.
for /f "tokens=2,*" %%A in ('reg query "%~2" /v ProfileImagePath /reg:64 ^| findstr /i "ProfileImagePath"') do (
    call set "PROFILE_PATH=%%B"
)

REM Load the user's registry hive.
reg load "HKU\%~1" "%PROFILE_PATH%\NTUSER.DAT"
if errorlevel 1 exit /b 1

REM Delete the user's LeoAuth registry key.
reg delete "HKU\%~1\Software\LeoManage\LeoAuth" /f

REM Unload the user's registry hive.
reg unload "HKU\%~1"

exit /b 0