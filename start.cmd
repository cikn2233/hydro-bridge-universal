@echo off
setlocal
pushd "%~dp0"
set "check=import sys;sys.exit(not (sys.version_info[:2] >= (3,10) and sys.version_info.releaselevel=='final'))"
python -c "%check%" >nul 2>nul
if not errorlevel 1 goto plain
for %%V in (3.12 3.13 3.11 3.10 3.14 3) do (
  py -%%V -c "%check%" >nul 2>nul
  if not errorlevel 1 (
    py -%%V bridge.py %*
    goto done
  )
)
echo Install Python 3.10+.
if "%~1"=="" pause
popd
exit /b 1
:plain
python bridge.py %*
:done
set "rc=%errorlevel%"
if not "%rc%"=="0" if "%~1"=="" pause
popd
exit /b %rc%
:missing
