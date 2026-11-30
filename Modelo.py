# BioMed Studio - Proyecto final Informática II (UdeA, 2026-2)
# Integrantes: Luna Daniela Tapia, Carlos Duitama, Samuel Garcia, Emmanuel Cataño
# MODELO: lógica y datos. Aquí NO hay nada de PyQt ni de gráficas.
import io
import os
import sqlite3
import datetime
import numpy as np
import pandas as pd
import scipy.io as sio
import pydicom
import cv2


def normalizar(corte):
    # Lleva los valores del corte al rango 0-255 y los pasa a uint8
    img = np.array(corte, np.float32)
    img = img - np.min(img)
    if np.max(img) > 0:
        img = img * 255 / np.max(img)
    return img.astype(np.uint8)


def sumar(a, b):
    return a + b


def restar(a, b):
    return a - b


def multiplicar(a, b):
    return a * b


# ----------------------------------------------------------------------------
# BASE DE DATOS (SQLite): usuarios, ingresos y estudios DICOM
# ----------------------------------------------------------------------------
class BaseDatos:
    def __init__(self, ruta="base_datos.db"):
        self.__ruta = ruta
        self.__crearTablas()

    def __conectar(self):
        return sqlite3.connect(self.__ruta)

    def __crearTablas(self):
        conexion = self.__conectar()
        cursor = conexion.cursor()
        cursor.execute("""CREATE TABLE IF NOT EXISTS usuarios (
                            id INTEGER PRIMARY KEY,
                            usuario TEXT UNIQUE,
                            clave TEXT,
                            nombre TEXT,
                            rol TEXT)""")
        cursor.execute("""CREATE TABLE IF NOT EXISTS ingresos (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            id_usuario INTEGER,
                            nombre TEXT,
                            rol TEXT,
                            fecha TEXT,
                            hora TEXT)""")
        cursor.execute("""CREATE TABLE IF NOT EXISTS estudios (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            nombre TEXT,
                            carpeta TEXT,
                            paciente TEXT,
                            modalidad TEXT,
                            filas INTEGER,
                            columnas INTEGER,
                            cortes INTEGER,
                            alto_mm REAL,
                            largo_mm REAL,
                            ancho_mm REAL,
                            forma_matriz TEXT,
                            fecha TEXT,
                            matriz BLOB)""")
        # Usuarios iniciales: solo se crean la primera vez (si la tabla está vacía)
        cursor.execute("SELECT COUNT(*) FROM usuarios")
        if cursor.fetchone()[0] == 0:
            cursor.execute("INSERT INTO usuarios VALUES (?, ?, ?, ?, ?)",
                           (1, "imagenes", "1234", "Usuario de imágenes", "imagenes"))
            cursor.execute("INSERT INTO usuarios VALUES (?, ?, ?, ?, ?)",
                           (2, "senales", "1234", "Usuario de señales", "senales"))
        conexion.commit()
        conexion.close()

    def validarUsuario(self, usuario, clave):
        # Devuelve (id, nombre, rol) si existe, o False si no
        conexion = self.__conectar()
        cursor = conexion.cursor()
        cursor.execute("SELECT id, nombre, rol FROM usuarios WHERE usuario = ? AND clave = ?",
                       (usuario, clave))
        fila = cursor.fetchone()
        conexion.close()
        if fila is None:
            return False
        return fila

    def registrarIngreso(self, id_usuario, nombre, rol):
        ahora = datetime.datetime.now()
        fecha = ahora.strftime("%Y-%m-%d")
        hora = ahora.strftime("%H:%M:%S")
        conexion = self.__conectar()
        cursor = conexion.cursor()
        cursor.execute("INSERT INTO ingresos (id_usuario, nombre, rol, fecha, hora) VALUES (?, ?, ?, ?, ?)",
                       (id_usuario, nombre, rol, fecha, hora))
        conexion.commit()
        conexion.close()
        return fecha, hora

    def guardarEstudio(self, estudio):
        alto, largo, ancho = estudio.verVoxel()
        fecha = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # La matriz de píxeles (volumen 3D) se guarda comprimida como BLOB (bytes)
        buffer = io.BytesIO()
        np.savez_compressed(buffer, pixeles=estudio.verPixeles())
        matriz = buffer.getvalue()
        conexion = self.__conectar()
        cursor = conexion.cursor()
        cursor.execute("""INSERT INTO estudios (nombre, carpeta, paciente, modalidad, filas, columnas,
                          cortes, alto_mm, largo_mm, ancho_mm, forma_matriz, fecha, matriz)
                          VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                       (estudio.verNombre(), estudio.verCarpeta(), estudio.verPaciente(),
                        estudio.verModalidad(), estudio.verFilas(), estudio.verColumnas(),
                        estudio.verPixeles().shape[2], alto, largo, ancho,
                        str(estudio.verPixeles().shape), fecha, matriz))
        conexion.commit()
        conexion.close()

    def verMatriz(self, nombre):
        # Recupera de la base de datos la matriz de píxeles del último registro con ese nombre
        conexion = self.__conectar()
        cursor = conexion.cursor()
        cursor.execute("SELECT matriz FROM estudios WHERE nombre = ? ORDER BY id DESC", (nombre,))
        fila = cursor.fetchone()
        conexion.close()
        if fila is None or fila[0] is None:
            return None
        datos = np.load(io.BytesIO(fila[0]))
        return datos["pixeles"]

    def verEstudios(self):
        conexion = self.__conectar()
        cursor = conexion.cursor()
        cursor.execute("SELECT nombre, paciente, modalidad, filas, columnas, cortes, fecha FROM estudios")
        filas = cursor.fetchall()
        conexion.close()
        return filas

    def verIngresos(self):
        conexion = self.__conectar()
        cursor = conexion.cursor()
        cursor.execute("SELECT id_usuario, nombre, rol, fecha, hora FROM ingresos")
        filas = cursor.fetchall()
        conexion.close()
        return filas


# ----------------------------------------------------------------------------
# IMÁGENES: un estudio DICOM (una carpeta de cortes)
# ----------------------------------------------------------------------------
class EstudioDicom:
    def __init__(self, nombre, carpeta):
        self.__nombre = nombre
        self.__carpeta = carpeta

        # Leer todos los .dcm de la carpeta
        archivos = []
        for f in os.listdir(carpeta):
            if f.lower().endswith(".dcm"):
                archivos.append(f)
        if len(archivos) == 0:
            raise FileNotFoundError("La carpeta no tiene archivos .dcm")

        datasets = []
        for f in archivos:
            datasets.append(pydicom.dcmread(os.path.join(carpeta, f)))

        # Ordenar los cortes por ImagePositionPatient en el eje que cambia
        posiciones = []
        for ds in datasets:
            posiciones.append([float(v) for v in ds.ImagePositionPatient])
        posiciones = np.array(posiciones)
        cambio = np.max(posiciones, axis=0) - np.min(posiciones, axis=0)
        self.__eje = int(np.argmax(cambio))      # 0 = x, 1 = y, 2 = z
        orden = np.argsort(posiciones[:, self.__eje])
        self.__datasets = []
        for i in orden:
            self.__datasets.append(datasets[i])

        # Información extraída del dataset
        ds = self.__datasets[0]
        self.__filas = int(ds.Rows)
        self.__columnas = int(ds.Columns)
        self.__paciente = str(ds.PatientName)
        self.__modalidad = str(ds.Modality)
        self.__voxel = (float(ds.PixelSpacing[0]),     # alto (mm)
                        float(ds.PixelSpacing[1]),     # largo (mm)
                        float(ds.SliceThickness))      # ancho (mm)

        # Matriz de píxeles original (filas, columnas, cortes)
        cortes = []
        for ds in self.__datasets:
            cortes.append(ds.pixel_array)
        self.__pixeles = np.stack(cortes, axis=-1)

        # Escalar cada corte al doble y reconstruir el volumen 3D
        cortes_dobles = []
        for ds in self.__datasets:
            cortes_dobles.append(cv2.resize(ds.pixel_array, None, fx=2, fy=2,
                                            interpolation=cv2.INTER_LINEAR))
        self.__volumen = np.stack(cortes_dobles, axis=-1)
        # Al duplicar el tamaño, cada píxel mide la mitad en mm
        self.__voxel_volumen = (self.__voxel[0] / 2, self.__voxel[1] / 2, self.__voxel[2])

    def verNombre(self):
        return self.__nombre

    def verCarpeta(self):
        return self.__carpeta

    def verFilas(self):
        return self.__filas

    def verColumnas(self):
        return self.__columnas

    def verPaciente(self):
        return self.__paciente

    def verModalidad(self):
        return self.__modalidad

    def verVoxel(self):
        return self.__voxel

    def verPixeles(self):
        return self.__pixeles

    def verVolumen(self):
        return self.__volumen

    def verPlanoAdquisicion(self):
        if self.__eje == 0:
            return "sagital"
        elif self.__eje == 1:
            return "coronal"
        return "transversal"

    def verInfo(self):
        # Lista de (dato, valor) para llenar la tabla de la interfaz
        alto, largo, ancho = self.__voxel
        alto2, largo2, ancho2 = self.__voxel_volumen
        return [("Nombre", self.__nombre),
                ("Paciente", self.__paciente),
                ("Modalidad", self.__modalidad),
                ("Filas", str(self.__filas)),
                ("Columnas", str(self.__columnas)),
                ("Número de cortes", str(self.__pixeles.shape[2])),
                ("Plano de los cortes", self.verPlanoAdquisicion()),
                ("Vóxel alto (mm)", f"{alto:.4f}"),
                ("Vóxel largo (mm)", f"{largo:.4f}"),
                ("Vóxel ancho (mm)", f"{ancho:.4f}"),
                ("Matriz original", str(self.__pixeles.shape)),
                ("Nuevo tamaño (x2)", str(self.__volumen.shape)),
                ("Nuevo vóxel alto (mm)", f"{alto2:.4f}"),
                ("Nuevo vóxel largo (mm)", f"{largo2:.4f}"),
                ("Nuevo vóxel ancho (mm)", f"{ancho2:.4f}")]

    def __ejeDelPlano(self, plano):
        # Devuelve en qué eje del volumen se mueve cada plano.
        # El eje 2 del volumen es siempre el de los cortes originales.
        planos = {1: "transversal", 2: "coronal", 3: "sagital"}
        nombre = planos[plano]
        if nombre == self.verPlanoAdquisicion():
            return 2
        if self.__eje == 2:                  # cortes transversales
            if nombre == "coronal":
                return 0
            return 1
        if self.__eje == 0:                  # cortes sagitales
            if nombre == "coronal":
                return 1
            return 0
        if nombre == "transversal":          # cortes coronales
            return 0
        return 1

    def tamanoPlano(self, plano):
        # Cantidad de cortes que hay en un plano: 1 transversal, 2 coronal, 3 sagital
        eje = self.__ejeDelPlano(plano)
        return self.__volumen.shape[eje]

    def obtenerCorte(self, plano, indice):
        # Devuelve el corte, los mm de cada fila y los mm de cada columna
        alto, largo, ancho = self.__voxel_volumen
        eje = self.__ejeDelPlano(plano)
        if eje == 2:
            return self.__volumen[:, :, indice], alto, largo
        if eje == 0:
            corte = self.__volumen[indice, :, :]
            mm_fila, mm_col = largo, ancho
        else:
            corte = self.__volumen[:, indice, :]
            mm_fila, mm_col = alto, ancho
        if self.__eje == 2:
            # los cortes quedan como columnas: se gira para dejar la cabeza arriba
            corte = np.rot90(corte)
            mm_fila, mm_col = mm_col, mm_fila
        return corte, mm_fila, mm_col

    def procesarCorte(self, plano, indice, modo, angulo, umbral, tam_kernel, tipo):
        # Devuelve la imagen lista para mostrar y su aspect (1, porque se deja con píxeles cuadrados)
        # modo: "original", "ecualizado" o "binario"
        corte, mm_fila, mm_col = self.obtenerCorte(plano, indice)
        img = normalizar(corte)                       # uint8: lo exigen equalizeHist y threshold

        # Si las filas y las columnas no miden lo mismo en mm (coronal y sagital de T2),
        # se estira la imagen para que cada píxel quede cuadrado, como en el parcial 3.
        # Así la rotación no deforma la imagen y el kernel actúa igual en las dos direcciones.
        aspecto = mm_fila / mm_col
        if aspecto > 1:
            img = cv2.resize(img, None, fx=1, fy=aspecto)
        elif aspecto < 1:
            img = cv2.resize(img, None, fx=1 / aspecto, fy=1)

        if modo == "ecualizado":
            img = cv2.equalizeHist(img)
        elif modo == "binario":
            tipos = {"BINARY": cv2.THRESH_BINARY,
                     "BINARY_INV": cv2.THRESH_BINARY_INV,
                     "TRUNC": cv2.THRESH_TRUNC,
                     "TOZERO": cv2.THRESH_TOZERO,
                     "TOZERO_INV": cv2.THRESH_TOZERO_INV}
            umb, img = cv2.threshold(img, umbral, 255, tipos[tipo])
            # Apertura: quita los puntos blancos más pequeños que el kernel
            kernel = np.ones((tam_kernel, tam_kernel), np.uint8)
            img = cv2.morphologyEx(img, cv2.MORPH_OPEN, kernel)

        if angulo != 0:
            filas, columnas = img.shape
            MR = cv2.getRotationMatrix2D((columnas / 2, filas / 2), angulo, 1)
            img = cv2.warpAffine(img, MR, (columnas, filas))

        return img, 1                                 # ya quedó con píxeles cuadrados


# ----------------------------------------------------------------------------
# SEÑALES: archivo CSV (ERP)
# ----------------------------------------------------------------------------
class ArchivoCSV:
    def __init__(self, nombre, ruta):
        self.__nombre = nombre
        self.__ruta = ruta
        self.__tabla = pd.read_csv(ruta)
        if "time_ms" not in self.__tabla.columns or "condition" not in self.__tabla.columns:
            raise ValueError("El CSV debe tener las columnas time_ms y condition")
        self.__tabla = self.__tabla.set_index("time_ms")

    def verNombre(self):
        return self.__nombre

    def verRuta(self):
        return self.__ruta

    def verTabla(self):
        return self.__tabla

    def verCanales(self):
        # Todas las columnas menos las que no son señales
        canales = []
        for columna in self.__tabla.columns:
            if columna not in ["subject", "condition"]:
                canales.append(columna)
        return canales

    def verCondiciones(self):
        condiciones = []
        for c in self.__tabla["condition"].unique():
            condiciones.append(str(c))
        return condiciones

    def verInfo(self):
        # Texto con info() y describe() para mostrar en la interfaz
        libreta = io.StringIO()
        self.__tabla.info(buf=libreta)
        return f"""ARCHIVO: {self.__nombre}

----- info() -----
{libreta.getvalue()}
----- describe() -----
{self.__tabla.describe().to_string()}
"""

    def datosCondicion(self, condicion, canal, canal_x, canal_y):
        # Devuelve tiempo (ms) y las tres columnas pedidas, solo de esa condición
        datos = self.__tabla[self.__tabla["condition"] == condicion]
        return (datos.index.values, datos[canal].values,
                datos[canal_x].values, datos[canal_y].values)

    def diferencia_interhemisferica(self, canal_izq, canal_der):
        # Crea la columna nueva (izquierdo - derecho) y devuelve su nombre
        nueva = canal_izq + "-" + canal_der
        self.__tabla[nueva] = self.__tabla[canal_izq] - self.__tabla[canal_der]
        return nueva

    def datosDiferencia(self, columna):
        # Diccionario {condición: (tiempo, diferencia)} para graficar una curva por condición
        resultado = {}
        for condicion in self.__tabla["condition"].unique():
            datos = self.__tabla[self.__tabla["condition"] == condicion]
            resultado[int(condicion)] = (datos.index.values, datos[columna].values)
        return resultado


# ----------------------------------------------------------------------------
# SEÑALES: archivo MAT (matriz 3D: canales x puntos x épocas)
# ----------------------------------------------------------------------------
class ArchivoMAT:
    def __init__(self, nombre, ruta, fs=250):
        self.__nombre = nombre
        self.__ruta = ruta
        self.__fs = fs
        self.__diccionario = sio.loadmat(ruta)
        self.__matriz = None                 # se asigna cuando el usuario elige la llave

    def verNombre(self):
        return self.__nombre

    def verRuta(self):
        return self.__ruta

    def verFs(self):
        return self.__fs

    def verLlaves(self):
        return list(self.__diccionario.keys())

    def elegirLlave(self, llave):
        # True si la llave corresponde a un arreglo de 3 dimensiones
        dato = self.__diccionario[llave]
        if type(dato) == np.ndarray and len(dato.shape) == 3:
            self.__matriz = dato
            return True
        return False

    def tieneMatriz(self):
        return self.__matriz is not None

    def verForma(self):
        return self.__matriz.shape

    def matriz2D(self):
        canales, puntos, epocas = self.__matriz.shape
        return np.reshape(self.__matriz, (canales, puntos * epocas), order="F")

    def operar(self, funcion, canales, pmin, pmax):
        # Devuelve tiempo (s), la lista con las 4 señales y el resultado de la operación
        matriz = self.matriz2D()
        tiempo = np.arange(pmin, pmax) / self.__fs

        senales = []
        for c in canales:
            senales.append(matriz[c, pmin:pmax])

        resultado = senales[0]
        for s in senales[1:]:
            resultado = funcion(resultado, s)

        if funcion == multiplicar:
            unidad = "µV⁴"
        else:
            unidad = "µV"
        return tiempo, senales, resultado, unidad

    def promedio_desviacion(self, eje1, eje2):
        # Sobre la matriz 3D sin modificar
        promedio = np.mean(self.__matriz, axis=(eje1, eje2))
        desviacion = np.std(self.__matriz, axis=(eje1, eje2))
        return promedio, desviacion


# ----------------------------------------------------------------------------
# SISTEMA: guarda todo lo cargado y tiene la base de datos
# ----------------------------------------------------------------------------
class Sistema:
    def __init__(self):
        self.__bd = BaseDatos()
        self.__estudios = {}
        self.__csv = {}
        self.__mat = {}

    def verBD(self):
        return self.__bd

    def existeEstudio(self, nombre):
        return nombre in self.__estudios

    def ingresarEstudio(self, estudio):
        self.__estudios[estudio.verNombre()] = estudio
        self.__bd.guardarEstudio(estudio)

    def verEstudio(self, nombre):
        return self.__estudios[nombre]

    def ingresarCSV(self, archivo):
        self.__csv[archivo.verNombre()] = archivo

    def verCSV(self, nombre):
        return self.__csv[nombre]

    def ingresarMAT(self, archivo):
        self.__mat[archivo.verNombre()] = archivo

    def verMAT(self, nombre):
        return self.__mat[nombre]
