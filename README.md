# BioMed Studio

Proyecto final de Informática II (Bioingeniería, Universidad de Antioquia, 2026-2).
Aplicación de escritorio en PyQt5 con arquitectura Modelo-Vista-Controlador (MVC) y base de datos SQLite para cargar, procesar y visualizar imágenes médicas DICOM y señales biomédicas (.csv y .mat).

## Integrantes
- Luna Daniela Tapia
- Carlos Duitama
- Samuel Garcia
- Emmanuel Cataño

## Archivos
- `Controlador.py`: clase Coordinador y `main`. **Este es el que se ejecuta.**
- `Modelo.py`: BaseDatos (SQLite), EstudioDicom, ArchivoCSV, ArchivoMAT y Sistema.
- `Vista.py`: MyGraphCanvas y las 4 ventanas, que cargan los `.ui` con `loadUi`.
- `bienvenida.ui`, `login.ui`, `imagenes.ui`, `senales.ui`: interfaces hechas en Qt Designer.
- `Udea.png`, `logo.png`: imágenes de las interfaces.
- `diagrama_de_clases.png`: diagrama de clases (Lucidchart).
- `Manual_de_usuario.pdf`: manual con capturas de cada ventana y botón.

La base de datos `base_datos.db` (usuarios, ingresos y estudios, incluida la matriz de píxeles) se crea sola al ejecutar el programa por primera vez.

## Usuarios
- `imagenes` / `1234`: usuario de imágenes
- `senales` / `1234`: usuario de señales

## Entorno
Python 3.10.9 (en Anaconda Prompt):

    conda create -n Env_py310_pyqt5 python=3.10.9 -y
    conda activate Env_py310_pyqt5
    pip install numpy==1.26.4 pandas==2.2.1 matplotlib==3.8.3
    pip install pydicom==2.4.4 nibabel==5.2.0 nilearn==0.10.3
    pip install opencv-python==4.9.0.80 PyQt5==5.15.10
    pip install scipy==1.12.0 qt5-applications

O doble clic en `1_INSTALAR_TODO.bat`.

## Ejecutar
`python Controlador.py`, o doble clic en `3_EJECUTAR_PROGRAMA.bat`.
