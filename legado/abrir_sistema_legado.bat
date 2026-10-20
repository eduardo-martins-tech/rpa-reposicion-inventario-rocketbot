@echo off
REM Abre SISLIB en la consola clasica de Windows (conhost), donde Ctrl+A / Ctrl+C funcionan
REM para seleccionar y copiar la pantalla. El robot puede llamar este .bat para abrir el sistema.
cd /d "%~dp0"
if exist sistema_legado.exe (
  start "SISLIB" conhost.exe "%~dp0sistema_legado.exe"
) else (
  start "SISLIB" conhost.exe python "%~dp0sistema_legado.py"
)
