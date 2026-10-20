@echo off
REM Genera sistema_legado.exe a partir de sistema_legado.py (ejecutar en Windows, con Python instalado)
cd /d "%~dp0"
python -m pip install --upgrade pyinstaller
python -m PyInstaller --onefile --console --name sistema_legado sistema_legado.py
copy /Y dist\sistema_legado.exe .
echo.
echo Listo: sistema_legado.exe creado en esta carpeta.
pause
