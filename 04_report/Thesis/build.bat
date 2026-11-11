@echo off
rem Build the thesis PDF (main.pdf) with Tectonic. Double-click, or let LaTeX Workshop call it.
rem First run downloads Tectonic (~30 MB) and the LaTeX packages it needs, so it needs internet and takes a few minutes.
setlocal
cd /d "%~dp0"

set "TT=%USERPROFILE%\tools\tectonic\tectonic.exe"
where tectonic >nul 2>nul && set "TT=tectonic"
if "%TT%"=="tectonic" goto build
if exist "%TT%" goto build

echo Tectonic not found, downloading to %USERPROFILE%\tools\tectonic ...
if not exist "%USERPROFILE%\tools\tectonic" mkdir "%USERPROFILE%\tools\tectonic"
curl -L -o "%TEMP%\tectonic.zip" "https://github.com/tectonic-typesetting/tectonic/releases/download/tectonic%%400.15.0/tectonic-0.15.0-x86_64-pc-windows-msvc.zip" || goto fail
tar -xf "%TEMP%\tectonic.zip" -C "%USERPROFILE%\tools\tectonic" || goto fail

:build
echo Building main.pdf ...
"%TT%" -X compile main.tex --outdir . || goto fail
echo.
echo Done: %~dp0main.pdf
exit /b 0

:fail
echo.
echo BUILD FAILED - read the first "error:" line above (file name and line number).
exit /b 1
