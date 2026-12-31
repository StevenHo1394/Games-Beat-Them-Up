@echo off
setlocal EnableExtensions

for %%I in ("%~dp0..") do set "ROOT=%%~fI"
set "GAME=%ROOT%\OpenBOR"
set "BORPAK=%ROOT%\build\borpak.exe"
set "WORK="
set "WORK_CREATED="
set "RESULT=1"

if not exist "%GAME%\OpenBOR-x64.exe" (
    echo OpenBOR-x64.exe is missing. Run tools\build-dev.bat first.
    exit /b 1
)
if not exist "%BORPAK%" (
    echo borpak.exe is missing. Run tools\build-dev.bat first.
    exit /b 1
)

:new_work_dir
set "WORK=%TEMP%\MetroVice94-Stage3-%RANDOM%-%RANDOM%"
if exist "%WORK%" goto :new_work_dir

set "TEMP_DATA=%WORK%\data"
set "TEST_GAME=%WORK%\game"
mkdir "%WORK%"
if errorlevel 1 goto :failed
set "WORK_CREATED=1"
mkdir "%TEMP_DATA%"
if errorlevel 1 goto :failed
mkdir "%TEST_GAME%\Paks"
if errorlevel 1 goto :failed
mkdir "%TEST_GAME%\Saves"
if errorlevel 1 goto :failed
mkdir "%TEST_GAME%\Logs"
if errorlevel 1 goto :failed
mkdir "%TEST_GAME%\ScreenShots"
if errorlevel 1 goto :failed

robocopy "%ROOT%\data" "%TEMP_DATA%" /E /NFL /NDL /NJH /NJS /NP >nul
if errorlevel 8 goto :failed

> "%TEMP_DATA%\levels.txt" (
    echo maxplayers 1
    echo set Street
    echo lives 3
    echo credits 3
    echo p1smenu 160 202 136 212
    echo z 174 232 174
    echo file data/levels/stage3_platform.txt
    echo file data/levels/stage3_train.txt
    echo file data/levels/stage3_control.txt
    echo next
)

copy /y "%GAME%\OpenBOR-x64.exe" "%TEST_GAME%\OpenBOR-x64.exe" >nul
if errorlevel 1 goto :failed
if exist "%GAME%\Saves\MetroVice94.cfg" (
    copy /y "%GAME%\Saves\MetroVice94.cfg" "%TEST_GAME%\Saves\MetroVice94.cfg" >nul
    if errorlevel 1 goto :failed
)

"%BORPAK%" -b -d "%TEMP_DATA%" "%TEST_GAME%\Paks\MetroVice94.PAK"
if errorlevel 1 goto :failed

if /i "%~1"=="--prepare-only" (
    echo Stage 3 test PAK created successfully. The game was not started.
    set "RESULT=0"
    goto :cleanup
)

echo.
echo Starting isolated Stage 3 test (Platform - Train - Control Room). The regular game PAK and saves are unchanged.
pushd "%TEST_GAME%"
if errorlevel 1 goto :failed
OpenBOR-x64.exe
set "RESULT=%ERRORLEVEL%"
popd
goto :cleanup

:failed
echo Stage 3 test setup failed.
set "RESULT=1"

:cleanup
if defined WORK_CREATED if exist "%WORK%" rmdir /s /q "%WORK%"
if defined WORK_CREATED if exist "%WORK%" echo Warning: temporary test files remain at "%WORK%".
exit /b %RESULT%
