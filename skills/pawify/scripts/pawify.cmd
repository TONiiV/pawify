@echo off
setlocal DisableDelayedExpansion
if not defined PAWIFY_HOME set "PAWIFY_HOME=%USERPROFILE%\.local\share\pawify"
set "py=%PAWIFY_HOME%\runtime\Scripts\python.exe"
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "HF_HUB_DISABLE_TELEMETRY=1"
if not defined HF_HOME if not defined HF_HUB_CACHE set "HF_HUB_CACHE=%PAWIFY_HOME%\hf\hub"
if "%~1"=="setup" (
    if "%~2"=="" goto setup
    if "%~2"=="--flux" if "%~3"=="" goto setup
)
if exist "%py%" goto run
set "py=python"
where python.exe >nul 2>nul || set "py=py"
:run
"%py%" "%~dp0pawify.py" %*
exit /b %errorlevel%

:setup
for %%F in (uv ffmpeg ffprobe curl nvidia-smi) do (
    where %%F.exe >nul 2>nul || (echo Missing %%F >&2 & exit /b 1)
)
nvidia-smi --query-gpu=name --format=csv,noheader || exit /b 1
if not exist "%py%" (
    uv venv --python 3.12 "%PAWIFY_HOME%\runtime" || exit /b 1
)
uv pip install --python "%py%" -r "%~dp0requirements.txt" || exit /b 1
"%py%" "%~dp0setup_models.py" %2
exit /b %errorlevel%
