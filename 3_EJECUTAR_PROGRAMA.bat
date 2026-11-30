@echo off
call "%~dp0_buscar_entorno.bat"
if not defined ENTORNO (
  echo No se encontro el entorno. Ejecute primero 1_INSTALAR_TODO.bat
  pause
  exit /b
)
cd /d "%~dp0"
echo Abriendo el programa...
"%ENTORNO%\python.exe" Controlador.py
pause
