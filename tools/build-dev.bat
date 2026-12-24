@echo off
setlocal EnableExtensions

for %%I in ("%~dp0..") do set "ROOT=%%~fI"
set "GAME=%ROOT%\OpenBOR"
set "OPENBOR_PIN=541e59c5525b22f706c2d0260831fe07b7ab8b2e"
set "OPENBOR_REMOTE=https://github.com/DCurrent/openbor.git"
if not defined MSYS2_ROOT set "MSYS2_ROOT=C:\msys64"
for %%I in ("%MSYS2_ROOT%") do set "MSYS2_ROOT=%%~fI"
set "UCRT_BIN=%MSYS2_ROOT%\ucrt64\bin"
set "MSYS_BIN=%MSYS2_ROOT%\usr\bin"

if not exist "%UCRT_BIN%\cmake.exe" (
    echo CMake was not found under "%UCRT_BIN%".
    echo Install the MSYS2 UCRT64 CMake package or set MSYS2_ROOT to the MSYS2 root.
    exit /b 1
)
if not exist "%UCRT_BIN%\ninja.exe" (
    echo Ninja was not found under "%UCRT_BIN%".
    echo Install the MSYS2 UCRT64 Ninja package.
    exit /b 1
)
if not exist "%UCRT_BIN%\gcc.exe" (
    echo GCC was not found under "%UCRT_BIN%".
    echo Install the MSYS2 UCRT64 GCC package.
    exit /b 1
)
if not exist "%MSYS_BIN%\git.exe" (
    echo Git was not found under "%MSYS_BIN%".
    echo Install Git in MSYS2 or set MSYS2_ROOT to the MSYS2 root.
    exit /b 1
)
where python >nul 2>nul
if errorlevel 1 (
    echo Python 3 is required to generate and patch the game.
    exit /b 1
)

set "PATH=%UCRT_BIN%;%MSYS_BIN%;%PATH%"
set "MSYSTEM=UCRT64"
set "MSYS2_PATH_TYPE=inherit"
set "MINGW_PREFIX=%MSYS2_ROOT%\ucrt64"
set "GIT=%MSYS_BIN%\git.exe"
set "CMAKE=%UCRT_BIN%\cmake.exe"
set "NINJA=%UCRT_BIN%\ninja.exe"
set "GCC=%UCRT_BIN%\gcc.exe"

echo Toolchain:
"%GIT%" --version
"%CMAKE%" --version
"%NINJA%" --version
"%GCC%" --version
python --version
echo.

python "%~dp0generate_assets.py"
if errorlevel 1 exit /b 1

python "%~dp0smoke_check.py"
if errorlevel 1 exit /b 1

if defined OPENBOR_SOURCE (
    for %%I in ("%OPENBOR_SOURCE%") do set "OPENBOR_SOURCE=%%~fI"
    call :prepare_override
) else (
    set "OPENBOR_SOURCE=%ROOT%\vendor\openbor"
    call :prepare_vendor
)
if errorlevel 1 exit /b 1

echo Using OpenBOR source: "%OPENBOR_SOURCE%"
echo OpenBOR commit: %OPENBOR_PIN%
if defined OPENBOR_OVERRIDE (
    echo WARNING: the override checkout will be patched in place.
)
echo.

if not exist "%GAME%\Saves" mkdir "%GAME%\Saves"
python "%~dp0patch_openbor_controls.py" "%OPENBOR_SOURCE%" "%GAME%\Saves\MetroVice94.cfg"
if errorlevel 1 exit /b 1

set "BUILD_SOURCE=%TEMP%\openbor-build-%RANDOM%-%RANDOM%"
if exist "%BUILD_SOURCE%" (
    echo Temporary build path already exists: "%BUILD_SOURCE%".
    exit /b 1
)
"%GIT%" clone --shared --no-checkout "%OPENBOR_SOURCE%" "%BUILD_SOURCE%"
if errorlevel 1 (
    echo Failed to create the temporary OpenBOR build checkout.
    call :cleanup_build
    exit /b 1
)
"%GIT%" -C "%BUILD_SOURCE%" checkout --detach "%OPENBOR_PIN%"
if errorlevel 1 (
    echo Failed to check out pinned OpenBOR commit %OPENBOR_PIN% for the build.
    call :cleanup_build
    exit /b 1
)
python "%~dp0patch_openbor_controls.py" "%BUILD_SOURCE%" "%GAME%\Saves\MetroVice94.cfg"
if errorlevel 1 (
    call :cleanup_build
    exit /b 1
)

"%CMAKE%" --fresh -S "%BUILD_SOURCE%" -B "%BUILD_SOURCE%\build-m0" -G Ninja ^
    -DCMAKE_BUILD_TYPE=Release ^
    -DBUILD_WIN=ON ^
    -DTARGET_ARCH=AMD64 ^
    -DCMAKE_C_STANDARD_LIBRARIES=-liconv
if errorlevel 1 (
    echo OpenBOR configuration failed. Check the MSYS2 UCRT64 toolchain and dependencies.
    call :cleanup_build
    exit /b 1
)

"%CMAKE%" --build "%BUILD_SOURCE%\build-m0" --config Release --target OpenBOR --parallel
if errorlevel 1 (
    call :cleanup_build
    exit /b 1
)
if not exist "%BUILD_SOURCE%\engine\releases\WINDOWS\OpenBOR-x64.exe" (
    echo The OpenBOR build completed but its Windows executable was not found.
    call :cleanup_build
    exit /b 1
)

if not exist "%GAME%\Paks" mkdir "%GAME%\Paks"
if not exist "%GAME%\Logs" mkdir "%GAME%\Logs"
if not exist "%GAME%\ScreenShots" mkdir "%GAME%\ScreenShots"
copy /y "%BUILD_SOURCE%\engine\releases\WINDOWS\OpenBOR-x64.exe" "%GAME%\OpenBOR-x64.exe" >nul
if errorlevel 1 (
    call :cleanup_build
    exit /b 1
)
copy /y "%BUILD_SOURCE%\engine\LICENSE" "%GAME%\LICENSE.OpenBOR.txt" >nul
if errorlevel 1 (
    call :cleanup_build
    exit /b 1
)

if not exist "%ROOT%\build" mkdir "%ROOT%\build"
"%GCC%" -DWIN32 -O2 -o "%ROOT%\build\borpak.exe" ^
    "%BUILD_SOURCE%\tools\borpak\source\borpak.c" ^
    "%BUILD_SOURCE%\tools\borpak\source\scandir.c" ^
    "%BUILD_SOURCE%\tools\borpak\source\stristr.c"
if errorlevel 1 (
    call :cleanup_build
    exit /b 1
)

if exist "%GAME%\Paks\MetroVice94.PAK" del /q "%GAME%\Paks\MetroVice94.PAK"
"%ROOT%\build\borpak.exe" -b -d "%ROOT%\data" "%GAME%\Paks\MetroVice94.PAK"
if errorlevel 1 (
    call :cleanup_build
    exit /b 1
)

echo.
echo Build complete. Run tools\run-dev.bat to play.
call :cleanup_build
if errorlevel 1 exit /b 1
exit /b 0

:prepare_vendor
set "OPENBOR_OVERRIDE="
if not exist "%OPENBOR_SOURCE%\.git" (
    if exist "%OPENBOR_SOURCE%" (
        echo "%OPENBOR_SOURCE%" exists but is not a Git checkout.
        echo Move it aside or remove it manually before building.
        exit /b 1
    )
    if not exist "%ROOT%\vendor" mkdir "%ROOT%\vendor"
    echo Cloning OpenBOR from %OPENBOR_REMOTE% into "%OPENBOR_SOURCE%".
    "%GIT%" clone --no-checkout "%OPENBOR_REMOTE%" "%OPENBOR_SOURCE%"
    if errorlevel 1 (
        echo OpenBOR clone failed from %OPENBOR_REMOTE% to "%OPENBOR_SOURCE%".
        exit /b 1
    )
)

set "ORIGIN_URL="
set "ORIGIN_FILE=%TEMP%\openbor-origin-%RANDOM%-%RANDOM%.txt"
"%GIT%" -C "%OPENBOR_SOURCE%" remote get-url origin > "%ORIGIN_FILE%" 2>nul
if errorlevel 1 (
    echo Could not read the vendor checkout origin.
    del /q "%ORIGIN_FILE%" 2>nul
    exit /b 1
)
for %%F in ("%ORIGIN_FILE%") do if "%%~zF"=="0" (
    echo Could not read the vendor checkout origin.
    del /q "%%~fF"
    exit /b 1
)
set /p "ORIGIN_URL=" < "%ORIGIN_FILE%"
del /q "%ORIGIN_FILE%"
if /i not "%ORIGIN_URL%"=="%OPENBOR_REMOTE%" (
    echo The vendor checkout origin is "%ORIGIN_URL%", expected "%OPENBOR_REMOTE%".
    exit /b 1
)

"%GIT%" -C "%OPENBOR_SOURCE%" cat-file -e "%OPENBOR_PIN%^{commit}" >nul 2>nul
if errorlevel 1 (
    "%GIT%" -C "%OPENBOR_SOURCE%" fetch origin "%OPENBOR_PIN%"
    if errorlevel 1 (
        echo Failed to fetch pinned OpenBOR commit %OPENBOR_PIN% from %OPENBOR_REMOTE%.
        exit /b 1
    )
)
"%GIT%" -C "%OPENBOR_SOURCE%" checkout --detach "%OPENBOR_PIN%"
if errorlevel 1 exit /b 1
"%GIT%" -C "%OPENBOR_SOURCE%" reset --hard "%OPENBOR_PIN%"
if errorlevel 1 exit /b 1
"%GIT%" -C "%OPENBOR_SOURCE%" clean -fdx
if errorlevel 1 exit /b 1

call :verify_source
if errorlevel 1 exit /b 1
set "DIRTY="
set "STATUS_FILE=%TEMP%\openbor-status-%RANDOM%-%RANDOM%.txt"
"%GIT%" -C "%OPENBOR_SOURCE%" status --porcelain --untracked-files=all > "%STATUS_FILE%"
if errorlevel 1 (
    echo Could not verify the vendor checkout status.
    del /q "%STATUS_FILE%" 2>nul
    exit /b 1
)
for %%F in ("%STATUS_FILE%") do if "%%~zF" NEQ "0" set "DIRTY=1"
del /q "%STATUS_FILE%"
if defined DIRTY (
    echo Vendor checkout is not clean after checkout and cleanup.
    "%GIT%" -C "%OPENBOR_SOURCE%" status --short --untracked-files=all
    exit /b 1
)
exit /b 0

:prepare_override
set "OPENBOR_OVERRIDE=1"
if not exist "%OPENBOR_SOURCE%\.git" (
    echo OPENBOR_SOURCE must point to a Git checkout: "%OPENBOR_SOURCE%".
    exit /b 1
)
call :verify_source
if errorlevel 1 exit /b 1
set "DIRTY="
set "STATUS_FILE=%TEMP%\openbor-status-%RANDOM%-%RANDOM%.txt"
"%GIT%" -C "%OPENBOR_SOURCE%" status --porcelain --untracked-files=all > "%STATUS_FILE%"
if errorlevel 1 (
    echo Could not verify OPENBOR_SOURCE status.
    del /q "%STATUS_FILE%" 2>nul
    exit /b 1
)
for %%F in ("%STATUS_FILE%") do if "%%~zF" NEQ "0" set "DIRTY=1"
del /q "%STATUS_FILE%"
if defined DIRTY (
    echo OPENBOR_SOURCE is dirty. It will not be reset or cleaned:
    "%GIT%" -C "%OPENBOR_SOURCE%" status --short --untracked-files=all
    exit /b 1
)
exit /b 0

:verify_source
set "SOURCE_COMMIT="
set "COMMIT_FILE=%TEMP%\openbor-commit-%RANDOM%-%RANDOM%.txt"
"%GIT%" -C "%OPENBOR_SOURCE%" rev-parse HEAD > "%COMMIT_FILE%" 2>nul
if errorlevel 1 (
    echo Could not read the OpenBOR source commit.
    del /q "%COMMIT_FILE%" 2>nul
    exit /b 1
)
set /p "SOURCE_COMMIT=" < "%COMMIT_FILE%"
del /q "%COMMIT_FILE%"
if /i not "%SOURCE_COMMIT%"=="%OPENBOR_PIN%" (
    echo OpenBOR commit mismatch: found "%SOURCE_COMMIT%", expected "%OPENBOR_PIN%".
    exit /b 1
)
exit /b 0

:cleanup_build
if defined BUILD_SOURCE if exist "%BUILD_SOURCE%" rmdir /s /q "%BUILD_SOURCE%"
if defined BUILD_SOURCE if exist "%BUILD_SOURCE%" (
    echo Failed to remove temporary build directory "%BUILD_SOURCE%".
    exit /b 1
)
exit /b 0
