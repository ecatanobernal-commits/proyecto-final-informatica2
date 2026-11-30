# BioMed Studio - Proyecto final Informática II (UdeA, 2026-2)
# Integrantes: Luna Daniela Tapia, Carlos Duitama, Samuel Garcia, Emmanuel Cataño
# CONTROLADOR: el puente entre la Vista y el Modelo
import os
import sys
from PyQt5.QtWidgets import QApplication
from Modelo import *
from Vista import VentanaBienvenida


class Coordinador:
    def __init__(self, vista, modelo):
        self.__miVista = vista
        self.__miModelo = modelo

    # ---------------- Login ----------------
    def validarUsuario(self, usuario, clave):
        # Devuelve (id, nombre, rol, fecha, hora) o False
        datos = self.__miModelo.verBD().validarUsuario(usuario, clave)
        if datos == False:
            return False
        id_usuario, nombre, rol = datos
        fecha, hora = self.__miModelo.verBD().registrarIngreso(id_usuario, nombre, rol)
        return id_usuario, nombre, rol, fecha, hora

    # ---------------- Imágenes ----------------
    def cargarEstudio(self, carpeta):
        # Devuelve el nombre con que quedó guardado el estudio
        nombre = os.path.basename(carpeta)
        numero = 2
        while self.__miModelo.existeEstudio(nombre):
            nombre = os.path.basename(carpeta) + "_" + str(numero)
            numero = numero + 1
        estudio = EstudioDicom(nombre, carpeta)
        self.__miModelo.ingresarEstudio(estudio)
        return nombre

    def infoEstudio(self, nombre):
        return self.__miModelo.verEstudio(nombre).verInfo()

    def tamanoPlano(self, nombre, plano):
        return self.__miModelo.verEstudio(nombre).tamanoPlano(plano)

    def procesarCorte(self, nombre, plano, indice, modo, angulo, umbral, tam_kernel, tipo):
        return self.__miModelo.verEstudio(nombre).procesarCorte(plano, indice, modo, angulo,
                                                                umbral, tam_kernel, tipo)

    def historialEstudios(self):
        return self.__miModelo.verBD().verEstudios()

    # ---------------- Señales: CSV ----------------
    def cargarCSV(self, ruta):
        nombre = os.path.basename(ruta)
        self.__miModelo.ingresarCSV(ArchivoCSV(nombre, ruta))
        return nombre

    def infoCSV(self, nombre):
        return self.__miModelo.verCSV(nombre).verInfo()

    def canalesCSV(self, nombre):
        return self.__miModelo.verCSV(nombre).verCanales()

    def condicionesCSV(self, nombre):
        return self.__miModelo.verCSV(nombre).verCondiciones()

    def datosCondicion(self, nombre, condicion, canal, canal_x, canal_y):
        return self.__miModelo.verCSV(nombre).datosCondicion(condicion, canal, canal_x, canal_y)

    def diferencia(self, nombre, canal_izq, canal_der):
        archivo = self.__miModelo.verCSV(nombre)
        columna = archivo.diferencia_interhemisferica(canal_izq, canal_der)
        return columna, archivo.datosDiferencia(columna)

    # ---------------- Señales: MAT ----------------
    def cargarMAT(self, ruta):
        nombre = os.path.basename(ruta)
        self.__miModelo.ingresarMAT(ArchivoMAT(nombre, ruta))
        return nombre

    def llavesMAT(self, nombre):
        return self.__miModelo.verMAT(nombre).verLlaves()

    def elegirLlave(self, nombre, llave):
        return self.__miModelo.verMAT(nombre).elegirLlave(llave)

    def tieneMatriz(self, nombre):
        return self.__miModelo.verMAT(nombre).tieneMatriz()

    def formaMAT(self, nombre):
        return self.__miModelo.verMAT(nombre).verForma()

    def forma2D(self, nombre):
        return self.__miModelo.verMAT(nombre).matriz2D().shape

    def operarMAT(self, nombre, operacion, canales, pmin, pmax):
        funciones = {"suma": sumar, "resta": restar, "multiplicación": multiplicar}
        return self.__miModelo.verMAT(nombre).operar(funciones[operacion], canales, pmin, pmax)

    def estadisticaMAT(self, nombre, eje1, eje2):
        return self.__miModelo.verMAT(nombre).promedio_desviacion(eje1, eje2)


def main():
    # Trabajar desde la carpeta de este archivo (ahí están los .ui y la base de datos)
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    app = QApplication(sys.argv)
    mi_vista = VentanaBienvenida()
    mi_modelo = Sistema()
    mi_controlador = Coordinador(mi_vista, mi_modelo)
    mi_vista.asignarCoordinador(mi_controlador)
    mi_vista.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
