@echo off
setlocal
cd /d "%~dp0"
set "PYTHON=python"
if exist ".venv\Scripts\python.exe" set "PYTHON=.venv\Scripts\python.exe"
set "PYINSTALLER_CONFIG_DIR=%CD%\.pyinstaller-cache"
"%PYTHON%" -m PyInstaller --noconfirm --clean --windowed --onefile --name "LyricSyncSRT_AI" --icon "assets\app_icon.ico" --add-data "assets\app_icon.ico;assets" --add-data "assets\icons;assets\icons" --add-data "assets\models\ggml-base.bin;assets\models" --collect-binaries imageio_ffmpeg --hidden-import ai_subtitle --hidden-import pywhispercpp --hidden-import pywhispercpp.model --hidden-import pywhispercpp.utils --hidden-import _pywhispercpp --hidden-import imageio_ffmpeg main_ai.py
if errorlevel 1 exit /b 1
echo.
echo Build complete: dist\LyricSyncSRT_AI.exe
