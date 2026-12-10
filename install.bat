@echo off
cd /d "%~dp0"
where python >nul 2>nul
if errorlevel 1 (
    echo Instala Python 3.10 o posterior desde python.org y vuelve a intentar.
    exit /b 1
)
python -m pip install --user -r requirements.txt
echo Dependencias instaladas. Ejecuta run.bat para iniciar DM32 Hotspot Web.
