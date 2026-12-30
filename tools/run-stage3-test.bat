@echo off
setlocal
set "ROOT=%~dp0.."
set "GAME=%ROOT%\OpenBOR"
set "BORPAK=%ROOT%\build\borpak.exe"
set "LEVELS=%ROOT%\data\levels.txt"
set "BACKUP=%TEMP%\metrovice_levels.txt.bak"
set "PAK=%GAME%\Paks\MetroVice94.PAK"

if not exist "%GAME%\OpenBOR-x64.exe" (
    echo OpenBOR-x64.exe is missing. Run tools\build-dev.bat first.
    exit /b 1
)
if not exist "%BORPAK%" (
    echo borpak.exe is missing at %BORPAK%.
    exit /b 1
)

echo Backing up data\levels.txt...
copy /y "%LEVELS%" "%BACKUP%" >nul

> "%LEVELS%" (
    echo maxplayers 1
    echo set Stage3Test
    echo lives 3
    echo credits 3
    echo p1smenu 160 202 136 212
    echo z 174 232 174
    echo file data/levels/stage3_platform.txt
    echo file data/levels/stage3_train.txt
    echo file data/levels/stage3_control.txt
    echo next
)

echo Building temporary Stage 3 PAK...
pushd "%ROOT%"
echo y| "%BORPAK%" -b -d data "OpenBOR\Paks\MetroVice94.PAK" >nul
popd

echo Launching Stage 3 directly (Platform - Train - Control Room)...
pushd "%GAME%"
OpenBOR-x64.exe
set "RESULT=%ERRORLEVEL%"
popd

echo Restoring full campaign levels.txt and rebuilding full PAK...
if exist "%BACKUP%" (
    move /y "%BACKUP%" "%LEVELS%" >nul
)
pushd "%ROOT%"
echo y| "%BORPAK%" -b -d data "OpenBOR\Paks\MetroVice94.PAK" >nul
popd

echo Done. Full MetroVice94.PAK restored.
exit /b %RESULT%
