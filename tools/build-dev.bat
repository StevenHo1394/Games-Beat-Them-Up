@echo off
setlocal
set "ROOT=%~dp0.."
if not defined OPENBOR_SOURCE set "OPENBOR_SOURCE=%ROOT%\..\openbor"
set "PACKER=%ROOT%\build\borpak.exe"
set "GAME=%ROOT%\OpenBOR"
set "PATH=C:\msys64\ucrt64\bin;C:\msys64\usr\bin;%PATH%"

if not exist "%OPENBOR_SOURCE%\CMakeLists.txt" (
    echo OpenBOR source not found at "%OPENBOR_SOURCE%".
    echo Set OPENBOR_SOURCE to the OpenBOR checkout directory and retry.
    exit /b 1
)
if not exist "%OPENBOR_SOURCE%\build-m0\build.ninja" (
    echo OpenBOR build-m0 is not configured. Configure the pinned OpenBOR source first.
    exit /b 1
)
where cmake >nul 2>nul
if errorlevel 1 (
    echo CMake is required to build OpenBOR.
    exit /b 1
)
where gcc >nul 2>nul
if errorlevel 1 (
    echo GCC is required to build borpak.
    exit /b 1
)

python "%~dp0generate_assets.py"
if errorlevel 1 exit /b 1

python "%~dp0patch_openbor_controls.py" "%OPENBOR_SOURCE%" "%GAME%\Saves\MetroVice94.cfg"
if errorlevel 1 exit /b 1

cmake --build "%OPENBOR_SOURCE%\build-m0" --config Release --target OpenBOR
if errorlevel 1 exit /b 1
if not exist "%OPENBOR_SOURCE%\engine\releases\WINDOWS\OpenBOR-x64.exe" (
    echo The OpenBOR build completed but its Windows executable was not found.
    exit /b 1
)

if not exist "%GAME%\Paks" mkdir "%GAME%\Paks"
if not exist "%GAME%\Saves" mkdir "%GAME%\Saves"
if not exist "%GAME%\Logs" mkdir "%GAME%\Logs"
if not exist "%GAME%\ScreenShots" mkdir "%GAME%\ScreenShots"
copy /y "%OPENBOR_SOURCE%\engine\releases\WINDOWS\OpenBOR-x64.exe" "%GAME%\OpenBOR-x64.exe" >nul
if errorlevel 1 exit /b 1
copy /y "%OPENBOR_SOURCE%\engine\LICENSE" "%GAME%\LICENSE.OpenBOR.txt" >nul
if errorlevel 1 exit /b 1

if not exist "%ROOT%\build" mkdir "%ROOT%\build"
gcc -DWIN32 -O2 -o "%PACKER%" "%OPENBOR_SOURCE%\tools\borpak\source\borpak.c" "%OPENBOR_SOURCE%\tools\borpak\source\scandir.c" "%OPENBOR_SOURCE%\tools\borpak\source\stristr.c"
if errorlevel 1 exit /b 1

if exist "%GAME%\Paks\MetroVice94.PAK" del /q "%GAME%\Paks\MetroVice94.PAK"
"%PACKER%" -b -d "%ROOT%\data" "%GAME%\Paks\MetroVice94.PAK"
if errorlevel 1 exit /b 1

echo.
echo Build complete. Run tools\run-dev.bat to play.
