@echo off
setlocal
set "ROOT=%~dp0.."
set "GAME=%ROOT%\OpenBOR"

if not exist "%GAME%\OpenBOR-x64.exe" (
    echo OpenBOR-x64.exe is missing. Run tools\build-dev.bat first.
    exit /b 1
)
if not exist "%GAME%\Paks\MetroVice94.PAK" (
    echo MetroVice94.PAK is missing. Run tools\build-dev.bat first.
    exit /b 1
)

pushd "%GAME%"
OpenBOR-x64.exe
set "RESULT=%ERRORLEVEL%"
popd
exit /b %RESULT%
