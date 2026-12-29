@echo off
setlocal EnableExtensions DisableDelayedExpansion
rem No persistent environment changes. Let QGIS prepare its own Python and DLLs.
if "%~1"=="" goto usage
if /i "%~1"=="--help" goto usage
if /i not "%~1"=="gemapi" if /i not "%~1"=="seah-suivi" goto usage

set "GEMAPI_BUILD_GIT="
for /f "delims=" %%G in ('where git.exe 2^>nul') do if not defined GEMAPI_BUILD_GIT set "GEMAPI_BUILD_GIT=%%G"
for %%G in ("%LOCALAPPDATA%\Programs\Git\cmd\git.exe" "%ProgramFiles%\Git\cmd\git.exe" "%ProgramFiles(x86)%\Git\cmd\git.exe") do if not defined GEMAPI_BUILD_GIT if exist "%%~G" set "GEMAPI_BUILD_GIT=%%~G"
if not defined GEMAPI_BUILD_GIT (
    echo ERREUR : Git introuvable. Installer Git for Windows, pour cet utilisateur ou tous les utilisateurs. 1>&2
    exit /b 2
)

rem Optional override for a nonstandard installation, scoped to this console.
set "GEMAPI_BUILD_QGIS="
if defined GEMAPI_QGIS_ROOT call :find_qgis "%GEMAPI_QGIS_ROOT%"
if defined GEMAPI_QGIS_ROOT if not defined GEMAPI_BUILD_QGIS (
    echo ERREUR : GEMAPI_QGIS_ROOT ne contient pas bin\python-qgis[-ltr].bat. 1>&2
    exit /b 2
)
for %%B in (python-qgis-ltr.bat python-qgis.bat) do for /f "delims=" %%Q in ('where %%B 2^>nul') do if not defined GEMAPI_BUILD_QGIS set "GEMAPI_BUILD_QGIS=%%Q"
for %%R in ("%ProgramFiles%" "%LOCALAPPDATA%\Programs" "%LOCALAPPDATA%") do for /d %%Q in ("%%~R\QGIS*") do call :find_qgis "%%~Q"
for %%Q in ("%SystemDrive%\OSGeo4W" "%SystemDrive%\OSGeo4W64" "%LOCALAPPDATA%\Programs\OSGeo4W" "%LOCALAPPDATA%\OSGeo4W") do call :find_qgis "%%~Q"
if not defined GEMAPI_BUILD_QGIS (
    echo ERREUR : QGIS introuvable. Installer QGIS LTR avec Python. 1>&2
    echo Pour une installation ailleurs : set "GEMAPI_QGIS_ROOT=C:\chemin\QGIS" 1>&2
    exit /b 2
)
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "QT_QPA_PLATFORM=offscreen"
echo QGIS : %GEMAPI_BUILD_QGIS%
echo Git : %GEMAPI_BUILD_GIT%
call "%GEMAPI_BUILD_QGIS%" "%~dp0scripts\build_local.py" %*
exit /b %errorlevel%

:find_qgis
if defined GEMAPI_BUILD_QGIS exit /b
for %%B in (python-qgis-ltr.bat python-qgis.bat) do if not defined GEMAPI_BUILD_QGIS if exist "%~1\bin\%%B" set "GEMAPI_BUILD_QGIS=%~1\bin\%%B"
exit /b

:usage
echo Usage : build.cmd gemapi ^| seah-suivi [--output DOSSIER_NEUF] [--reference-demo ZIP_OU_DOSSIER ^| --rebuild-demo]
echo Construction locale. Aucun lot existant n'est remplace. Voir docs\construction.md.
exit /b 2
