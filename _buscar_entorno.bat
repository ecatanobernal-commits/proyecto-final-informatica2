@echo off
rem Deja en la variable ENTORNO la carpeta del entorno Env_py310_pyqt5
set "ENTORNO="
if exist "%USERPROFILE%\anaconda3\envs\Env_py310_pyqt5\python.exe" set "ENTORNO=%USERPROFILE%\anaconda3\envs\Env_py310_pyqt5"
if exist "%USERPROFILE%\miniconda3\envs\Env_py310_pyqt5\python.exe" set "ENTORNO=%USERPROFILE%\miniconda3\envs\Env_py310_pyqt5"
if exist "C:\ProgramData\anaconda3\envs\Env_py310_pyqt5\python.exe" set "ENTORNO=C:\ProgramData\anaconda3\envs\Env_py310_pyqt5"
if exist "C:\ProgramData\miniconda3\envs\Env_py310_pyqt5\python.exe" set "ENTORNO=C:\ProgramData\miniconda3\envs\Env_py310_pyqt5"
if exist "%USERPROFILE%\.conda\envs\Env_py310_pyqt5\python.exe" set "ENTORNO=%USERPROFILE%\.conda\envs\Env_py310_pyqt5"
