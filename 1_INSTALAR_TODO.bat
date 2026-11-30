@echo off
setlocal
title Instalador del entorno - Proyecto final Informatica II
echo ============================================================
echo  INSTALADOR DEL ENTORNO  (Python 3.10.9 + PyQt5)
echo  Necesita internet. Tarda entre 10 y 20 minutos.
echo  NO cierre esta ventana hasta que diga TODO LISTO.
echo ============================================================
echo.

rem --- 1) Buscar si ya hay conda instalado ---
set "CONDA_DIR="
if exist "%USERPROFILE%\anaconda3\Scripts\conda.exe" set "CONDA_DIR=%USERPROFILE%\anaconda3"
if exist "%USERPROFILE%\miniconda3\Scripts\conda.exe" set "CONDA_DIR=%USERPROFILE%\miniconda3"
if exist "C:\ProgramData\anaconda3\Scripts\conda.exe" set "CONDA_DIR=C:\ProgramData\anaconda3"
if exist "C:\ProgramData\miniconda3\Scripts\conda.exe" set "CONDA_DIR=C:\ProgramData\miniconda3"

if defined CONDA_DIR goto crear_entorno

echo [1/4] Descargando Miniconda (el conda oficial de Anaconda, version liviana)...
curl -L -o "%TEMP%\Miniconda3_instalador.exe" https://repo.anaconda.com/miniconda/Miniconda3-latest-Windows-x86_64.exe
if errorlevel 1 goto error_descarga
echo [2/4] Instalando Miniconda (unos minutos, no aparece ninguna ventana)...
start /wait "" "%TEMP%\Miniconda3_instalador.exe" /InstallationType=JustMe /RegisterPython=0 /AddToPath=0 /S /D=%USERPROFILE%\miniconda3
set "CONDA_DIR=%USERPROFILE%\miniconda3"
if not exist "%CONDA_DIR%\Scripts\conda.exe" goto error_instalacion

:crear_entorno
echo Conda encontrado en: %CONDA_DIR%
set "ENTORNO=%CONDA_DIR%\envs\Env_py310_pyqt5"
if exist "%ENTORNO%\python.exe" goto librerias
echo [3/4] Creando el entorno Env_py310_pyqt5 con Python 3.10.9...
call "%CONDA_DIR%\Scripts\conda.exe" create -n Env_py310_pyqt5 python=3.10.9 -c conda-forge --override-channels -y
if not exist "%ENTORNO%\python.exe" goto error_entorno

:librerias
echo [4/4] Instalando las librerias (las mismas versiones del profe)...
"%ENTORNO%\python.exe" -m pip install numpy==1.26.4 pandas==2.2.1 matplotlib==3.8.3
"%ENTORNO%\python.exe" -m pip install pydicom==2.4.4 nibabel==5.2.0 nilearn==0.10.3
"%ENTORNO%\python.exe" -m pip install opencv-python==4.9.0.80 PyQt5==5.15.10
"%ENTORNO%\python.exe" -m pip install scipy==1.12.0 qt5-applications

echo.
echo Verificando...
"%ENTORNO%\python.exe" -c "import PyQt5, cv2, pydicom, nibabel, scipy, pandas, matplotlib; print('TODO LISTO: entorno Py310 + PyQt5 configurado con exito')"
if errorlevel 1 goto error_verificacion
echo.
echo Ahora puede usar:  2_ABRIR_DESIGNER.bat   y   3_EJECUTAR_PROGRAMA.bat
goto fin

:error_descarga
echo ERROR: no se pudo descargar Miniconda. Revise el internet y vuelva a intentar.
goto fin
:error_instalacion
echo ERROR: Miniconda no quedo instalado. Tome una captura de esta ventana.
goto fin
:error_entorno
echo ERROR: no se pudo crear el entorno. Tome una captura de esta ventana.
goto fin
:error_verificacion
echo ERROR: alguna libreria no quedo instalada. Tome una captura de esta ventana.
:fin
echo.
pause
