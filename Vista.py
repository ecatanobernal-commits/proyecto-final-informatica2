# BioMed Studio - Proyecto final Informática II (UdeA, 2026-2)
# Integrantes: Luna Daniela Tapia, Carlos Duitama, Samuel Garcia, Emmanuel Cataño
# VISTA: las ventanas (diseñadas en Qt Designer) y los gráficos dentro de la interfaz
from PyQt5.QtWidgets import (QMainWindow, QMessageBox, QVBoxLayout, QFileDialog,
                             QTableWidgetItem, QLineEdit)
from PyQt5.uic import loadUi
from matplotlib.figure import Figure
# Contenedor (canvas = lienzo) para gráficos de Matplotlib dentro de PyQt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas


# ----------------------------------------------------------------------------
# Lienzo: aquí se dibuja todo (imágenes y señales), sin ventanas emergentes
# ----------------------------------------------------------------------------
class MyGraphCanvas(FigureCanvas):
    def __init__(self, parent=None, width=6, height=5, dpi=100):
        self.fig = Figure(figsize=(width, height), dpi=dpi)
        FigureCanvas.__init__(self, self.fig)

    def mostrar_imagen(self, imagen, aspecto, titulo):
        self.fig.clear()
        ax = self.fig.add_subplot(1, 1, 1)
        ax.imshow(imagen, cmap="gray", vmin=0, vmax=255, aspect=aspecto)
        ax.set_title(titulo)
        self.draw()

    def graficar_csv(self, tiempo, senal, datos_x, datos_y, condicion, canal, canal_x, canal_y):
        self.fig.clear()
        ax1 = self.fig.add_subplot(2, 1, 1)
        ax2 = self.fig.add_subplot(2, 2, 3)
        ax3 = self.fig.add_subplot(2, 2, 4)

        marcas, lineas, base = ax1.stem(tiempo, senal)
        marcas.set_markersize(2)
        ax1.axvline(0, color="red", label="t = 0 ms (estímulo)")
        ax1.set_title(f"Stem del canal {canal} - condición {condicion}")
        ax1.set_xlabel("Tiempo (ms)")
        ax1.set_ylabel("Amplitud (µV)")
        ax1.legend()
        ax1.grid(True)

        ax2.hist(senal, bins=30)
        ax2.set_title(f"Histograma del canal {canal} - condición {condicion}")
        ax2.set_xlabel("Amplitud (µV)")
        ax2.set_ylabel("Frecuencia")
        ax2.grid(True)

        ax3.scatter(datos_x, datos_y, s=5)
        ax3.set_title(f"{canal_x} vs {canal_y} - condición {condicion}")
        ax3.set_xlabel(f"{canal_x} (µV)")
        ax3.set_ylabel(f"{canal_y} (µV)")
        ax3.grid(True)

        self.fig.tight_layout()
        self.draw()

    def graficar_diferencia(self, datos, columna):
        # datos = {condición: (tiempo, diferencia)}
        self.fig.clear()
        ax = self.fig.add_subplot(1, 1, 1)
        for condicion in datos:
            tiempo, diferencia = datos[condicion]
            ax.plot(tiempo, diferencia, label=f"Condición {condicion}")
        ax.axvline(0, color="black", linestyle="--", label="t = 0 ms (estímulo)")
        ax.set_title(f"Diferencia interhemisférica {columna}")
        ax.set_xlabel("Tiempo (ms)")
        ax.set_ylabel("Diferencia (µV)")
        ax.legend()
        ax.grid(True)
        self.fig.tight_layout()
        self.draw()

    def graficar_operacion(self, tiempo, senales, canales, resultado, operacion, unidad, pmin, pmax):
        self.fig.clear()
        # Izquierda: los 4 canales, cada uno en su propio eje. Derecha: el resultado
        for i in range(len(canales)):
            ax = self.fig.add_subplot(4, 2, 2 * i + 1)
            ax.plot(tiempo, senales[i], label=f"Canal {canales[i]}")
            ax.set_ylabel("Amplitud (µV)")
            ax.legend(loc="upper right")
            ax.grid(True)
            if i == 0:
                ax.set_title(f"Canales {canales} - puntos {pmin} a {pmax}")
        ax.set_xlabel("Tiempo (s)")

        ax2 = self.fig.add_subplot(1, 2, 2)
        ax2.plot(tiempo, resultado, color="black", label=f"Resultado de la {operacion}")
        ax2.set_title(f"Resultado de la {operacion} de los canales {canales}")
        ax2.set_xlabel("Tiempo (s)")
        ax2.set_ylabel(f"Amplitud ({unidad})")
        ax2.legend()
        ax2.grid(True)

        self.fig.tight_layout()
        self.draw()

    def graficar_boxplot(self, promedio, desviacion, eje1, eje2):
        self.fig.clear()
        ax = self.fig.add_subplot(1, 1, 1)
        ax.boxplot([promedio, desviacion])
        ax.set_xticklabels(["Promedio", "Desviación estándar"])
        ax.set_title(f"Promedio y desviación estándar sobre los ejes {eje1} y {eje2}")
        ax.set_xlabel("Medida")
        ax.set_ylabel("Amplitud (µV)")
        ax.grid(True)
        self.fig.tight_layout()
        self.draw()

    def guardar(self, ruta):
        self.fig.savefig(ruta)


def mensaje(ventana, titulo, texto):
    msg = QMessageBox(ventana)
    msg.setIcon(QMessageBox.Warning)
    msg.setWindowTitle(titulo)
    msg.setText(texto)
    msg.show()


# ----------------------------------------------------------------------------
# Ventana 1: bienvenida
# ----------------------------------------------------------------------------
class VentanaBienvenida(QMainWindow):
    def __init__(self, ppal=None):
        super(VentanaBienvenida, self).__init__(ppal)
        loadUi("bienvenida.ui", self)
        self.setup()

    def setup(self):
        self.boton_iniciar.clicked.connect(self.abrir_login)

    def asignarCoordinador(self, c):
        self.__coordinador = c

    def abrir_login(self):
        ventana_login = VentanaLogin(self)
        ventana_login.asignarCoordinador(self.__coordinador)
        self.hide()
        ventana_login.show()


# ----------------------------------------------------------------------------
# Ventana 2: login
# ----------------------------------------------------------------------------
class VentanaLogin(QMainWindow):
    def __init__(self, ppal=None):
        super(VentanaLogin, self).__init__(ppal)
        loadUi("login.ui", self)
        self.__ventanaPadre = ppal
        self.setup()

    def setup(self):
        self.campo_clave.setEchoMode(QLineEdit.Password)       # oculta la clave con puntos
        self.boton_ingresar.clicked.connect(self.ingresar)
        self.boton_volver.clicked.connect(self.volver)

    def asignarCoordinador(self, c):
        self.__coordinador = c

    def ingresar(self):
        usuario = self.campo_usuario.text()
        clave = self.campo_clave.text()
        datos = self.__coordinador.validarUsuario(usuario, clave)
        if datos == False:
            mensaje(self, "Error", "Usuario o clave incorrectos")
            return
        id_usuario, nombre, rol, fecha, hora = datos
        texto = f"ID: {id_usuario} | {nombre} | Rol: {rol} | Ingreso: {fecha} {hora}"
        if rol == "imagenes":
            ventana = VentanaImagenes(self)
        else:
            ventana = VentanaSenales(self)
        ventana.asignarCoordinador(self.__coordinador)
        ventana.etiqueta_usuario.setText(texto)
        self.campo_usuario.setText("")
        self.campo_clave.setText("")
        self.hide()
        ventana.show()

    def volver(self):
        self.__ventanaPadre.show()
        self.close()


# ----------------------------------------------------------------------------
# Ventana 3a: usuario de imágenes
# ----------------------------------------------------------------------------
class VentanaImagenes(QMainWindow):
    def __init__(self, ppal=None):
        super(VentanaImagenes, self).__init__(ppal)
        loadUi("imagenes.ui", self)
        self.__ventanaPadre = ppal
        self.__modo = "original"          # "original", "ecualizado" o "binario"
        self.setup()

    def setup(self):
        # Lienzo dentro del QWidget campo_grafico
        # igual que en clase: un layout vertical dentro de campo_grafico y ahí el lienzo
        self.layout = QVBoxLayout()
        self.campo_grafico.setLayout(self.layout)
        self.sc = MyGraphCanvas(self.campo_grafico)
        self.layout.addWidget(self.sc)

        # Configuración de los widgets
        self.radio_transversal.setChecked(True)
        self.dial_angulo.setMinimum(-180)
        self.dial_angulo.setMaximum(180)
        self.dial_angulo.setValue(0)
        self.dial_umbral.setMinimum(0)
        self.dial_umbral.setMaximum(255)
        self.dial_umbral.setValue(127)
        self.dial_kernel.setMinimum(1)
        self.dial_kernel.setMaximum(21)
        self.dial_kernel.setValue(1)
        self.combo_tipo.clear()
        self.combo_tipo.addItems(["BINARY", "BINARY_INV", "TRUNC", "TOZERO", "TOZERO_INV"])
        self.tabla_info.setColumnCount(2)
        self.tabla_info.setHorizontalHeaderLabels(["Dato", "Valor"])

        # Señales y slots
        self.boton_cargar.clicked.connect(self.cargar_carpeta)
        self.combo_estudios.currentIndexChanged.connect(self.cambio_estudio)
        self.radio_transversal.toggled.connect(self.cambio_plano)
        self.radio_coronal.toggled.connect(self.cambio_plano)
        self.radio_sagital.toggled.connect(self.cambio_plano)
        self.scroll_corte.valueChanged.connect(self.actualizar_imagen)
        self.dial_angulo.valueChanged.connect(self.actualizar_imagen)
        self.dial_umbral.valueChanged.connect(self.opcion_binarizar)
        self.dial_kernel.valueChanged.connect(self.opcion_binarizar)
        self.combo_tipo.currentIndexChanged.connect(self.opcion_binarizar)
        self.boton_original.clicked.connect(self.opcion_original)
        self.boton_ecualizar.clicked.connect(self.opcion_ecualizar)
        self.boton_binarizar.clicked.connect(self.opcion_binarizar)
        self.boton_guardar.clicked.connect(self.guardar_imagen)
        self.boton_historial.clicked.connect(self.ver_historial)
        self.boton_salir.clicked.connect(self.cerrar_sesion)

    def asignarCoordinador(self, c):
        self.__coordinador = c

    def cargar_carpeta(self):
        carpeta = QFileDialog.getExistingDirectory(self, "Elegir carpeta con archivos DICOM")
        if carpeta == "":
            return
        try:
            nombre = self.__coordinador.cargarEstudio(carpeta)
        except Exception:
            mensaje(self, "Error", "No se pudo cargar: la carpeta no tiene archivos DICOM válidos")
            return
        self.combo_estudios.addItem(nombre)
        self.combo_estudios.setCurrentText(nombre)      # dispara cambio_estudio

    def cambio_estudio(self):
        nombre = self.combo_estudios.currentText()
        if nombre == "":
            return
        # Llenar la tabla con la información del dataset
        info = self.__coordinador.infoEstudio(nombre)
        self.tabla_info.setRowCount(len(info))
        fila = 0
        for dato, valor in info:
            self.tabla_info.setItem(fila, 0, QTableWidgetItem(dato))
            self.tabla_info.setItem(fila, 1, QTableWidgetItem(valor))
            fila = fila + 1
        self.__modo = "original"
        self.cambio_plano()

    def plano_elegido(self):
        if self.radio_coronal.isChecked():
            return 2
        elif self.radio_sagital.isChecked():
            return 3
        return 1

    def cambio_plano(self):
        nombre = self.combo_estudios.currentText()
        if nombre == "":
            return
        # El scroll va de 0 al último corte de ese plano y arranca en la mitad
        n = self.__coordinador.tamanoPlano(nombre, self.plano_elegido())
        self.scroll_corte.setMinimum(0)
        self.scroll_corte.setMaximum(n - 1)
        self.scroll_corte.setValue(n // 2)
        self.actualizar_imagen()

    def opcion_original(self):
        self.__modo = "original"
        self.dial_angulo.setValue(0)
        self.actualizar_imagen()

    def opcion_ecualizar(self):
        self.__modo = "ecualizado"
        self.actualizar_imagen()

    def opcion_binarizar(self):
        self.__modo = "binario"
        self.actualizar_imagen()

    def actualizar_imagen(self):
        # Lee el estado de todos los controles y le pide la imagen al coordinador
        angulo = self.dial_angulo.value()
        umbral = self.dial_umbral.value()
        tam_kernel = self.dial_kernel.value()
        tipo = self.combo_tipo.currentText()
        self.etiqueta_angulo.setText(f"Ángulo: {angulo}°")
        self.etiqueta_umbral.setText(f"Umbral: {umbral}")
        self.etiqueta_kernel.setText(f"Kernel: {tam_kernel} x {tam_kernel}")

        nombre = self.combo_estudios.currentText()
        if nombre == "":
            return
        plano = self.plano_elegido()
        indice = self.scroll_corte.value()
        self.etiqueta_corte.setText(f"Corte {indice} de {self.scroll_corte.maximum()}")

        imagen, aspecto = self.__coordinador.procesarCorte(nombre, plano, indice, self.__modo,
                                                           angulo, umbral, tam_kernel, tipo)
        planos = {1: "transversal", 2: "coronal", 3: "sagital"}
        titulo = f"{nombre} - {planos[plano]} {indice} ({self.__modo})"
        self.sc.mostrar_imagen(imagen, aspecto, titulo)

    def guardar_imagen(self):
        ruta, _ = QFileDialog.getSaveFileName(self, "Guardar imagen", "", "Imagen PNG (*.png)")
        if ruta != "":
            self.sc.guardar(ruta)

    def ver_historial(self):
        # Estudios guardados en la base de datos
        texto = ""
        for nombre, paciente, modalidad, filas, columnas, cortes, fecha in self.__coordinador.historialEstudios():
            texto = texto + f"{fecha} | {nombre} | {paciente} | {modalidad} | {filas}x{columnas}x{cortes}\n"
        if texto == "":
            texto = "Todavía no hay estudios guardados"
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Information)
        msg.setWindowTitle("Estudios en la base de datos")
        msg.setText(texto)
        msg.show()

    def cerrar_sesion(self):
        self.__ventanaPadre.show()
        self.close()


# ----------------------------------------------------------------------------
# Ventana 3b: usuario de señales
# ----------------------------------------------------------------------------
class VentanaSenales(QMainWindow):
    def __init__(self, ppal=None):
        super(VentanaSenales, self).__init__(ppal)
        loadUi("senales.ui", self)
        self.__ventanaPadre = ppal
        self.__csv = ""                   # nombre del CSV cargado
        self.__mat = ""                   # nombre del MAT cargado
        self.setup()

    def setup(self):
        # igual que en clase: un layout vertical dentro de campo_grafico y ahí el lienzo
        self.layout = QVBoxLayout()
        self.campo_grafico.setLayout(self.layout)
        self.sc = MyGraphCanvas(self.campo_grafico)
        self.layout.addWidget(self.sc)

        self.texto_info.setReadOnly(True)
        self.combo_eje1.clear()
        self.combo_eje2.clear()
        self.combo_eje1.addItems(["0", "1", "2"])
        self.combo_eje2.addItems(["0", "1", "2"])
        self.combo_eje2.setCurrentIndex(1)

        # CSV
        self.boton_cargar_csv.clicked.connect(self.cargar_csv)
        self.boton_graficar.clicked.connect(self.graficar_csv)
        self.boton_diferencia.clicked.connect(self.graficar_diferencia)
        # MAT
        self.boton_cargar_mat.clicked.connect(self.cargar_mat)
        self.boton_llave.clicked.connect(self.elegir_llave)
        self.boton_operar.clicked.connect(self.operar)
        self.boton_estadistica.clicked.connect(self.estadistica)
        # General
        self.boton_guardar.clicked.connect(self.guardar_grafico)
        self.boton_salir.clicked.connect(self.cerrar_sesion)

    def asignarCoordinador(self, c):
        self.__coordinador = c

    # ---------------- CSV ----------------
    def cargar_csv(self):
        ruta, _ = QFileDialog.getOpenFileName(self, "Abrir archivo CSV", "", "Archivos CSV (*.csv)")
        if ruta == "":
            return
        try:
            self.__csv = self.__coordinador.cargarCSV(ruta)
        except Exception:
            mensaje(self, "Error", "No se pudo leer el CSV (debe tener las columnas time_ms y condition)")
            return
        self.texto_info.setPlainText(self.__coordinador.infoCSV(self.__csv))
        canales = self.__coordinador.canalesCSV(self.__csv)
        self.combo_condicion.clear()
        self.combo_condicion.addItems(self.__coordinador.condicionesCSV(self.__csv))
        for combo in [self.combo_canal, self.combo_x, self.combo_y, self.combo_izq, self.combo_der]:
            combo.clear()
            combo.addItems(canales)

    def graficar_csv(self):
        if self.__csv == "":
            mensaje(self, "Aviso", "Primero cargue un archivo CSV")
            return
        condicion = int(self.combo_condicion.currentText())
        canal = self.combo_canal.currentText()
        canal_x = self.combo_x.currentText()
        canal_y = self.combo_y.currentText()
        tiempo, senal, datos_x, datos_y = self.__coordinador.datosCondicion(self.__csv, condicion,
                                                                            canal, canal_x, canal_y)
        self.sc.graficar_csv(tiempo, senal, datos_x, datos_y, condicion, canal, canal_x, canal_y)

    def graficar_diferencia(self):
        if self.__csv == "":
            mensaje(self, "Aviso", "Primero cargue un archivo CSV")
            return
        canal_izq = self.combo_izq.currentText()
        canal_der = self.combo_der.currentText()
        if canal_izq == canal_der:
            mensaje(self, "Aviso", "Elija dos canales diferentes")
            return
        columna, datos = self.__coordinador.diferencia(self.__csv, canal_izq, canal_der)
        self.sc.graficar_diferencia(datos, columna)

    # ---------------- MAT ----------------
    def cargar_mat(self):
        ruta, _ = QFileDialog.getOpenFileName(self, "Abrir archivo MAT", "", "Archivos MAT (*.mat)")
        if ruta == "":
            return
        try:
            self.__mat = self.__coordinador.cargarMAT(ruta)
        except Exception:
            mensaje(self, "Error", "No se pudo leer el archivo MAT")
            return
        self.combo_llaves.clear()
        self.combo_llaves.addItems(self.__coordinador.llavesMAT(self.__mat))
        self.etiqueta_forma.setText("Elija la llave del arreglo")

    def elegir_llave(self):
        if self.__mat == "":
            mensaje(self, "Aviso", "Primero cargue un archivo MAT")
            return
        llave = self.combo_llaves.currentText()
        if self.__coordinador.elegirLlave(self.__mat, llave) == False:
            mensaje(self, "Error", "No es un arreglo, vuelva a intentarlo")
            return
        canales, puntos, epocas = self.__coordinador.formaMAT(self.__mat)
        forma2D = self.__coordinador.forma2D(self.__mat)
        self.etiqueta_forma.setText(f"Matriz 3D: {(canales, puntos, epocas)}  ->  2D: {forma2D}")
        # Límites de los controles según el tamaño de la matriz
        for spin in [self.spin_c1, self.spin_c2, self.spin_c3, self.spin_c4]:
            spin.setMinimum(0)
            spin.setMaximum(canales - 1)
        self.spin_c2.setValue(1)
        self.spin_c3.setValue(2)
        self.spin_c4.setValue(3)
        self.spin_min.setMinimum(0)
        self.spin_min.setMaximum(puntos * epocas - 1)
        self.spin_max.setMinimum(1)
        self.spin_max.setMaximum(puntos * epocas)
        self.spin_min.setValue(0)
        self.spin_max.setValue(puntos)

    def matriz_lista(self):
        if self.__mat == "" or self.__coordinador.tieneMatriz(self.__mat) == False:
            mensaje(self, "Aviso", "Primero cargue un archivo MAT y elija la llave del arreglo")
            return False
        return True

    def operar(self):
        if self.matriz_lista() == False:
            return
        # Debe haber exactamente una operación marcada
        marcadas = []
        if self.check_suma.isChecked():
            marcadas.append("suma")
        if self.check_resta.isChecked():
            marcadas.append("resta")
        if self.check_multi.isChecked():
            marcadas.append("multiplicación")
        if len(marcadas) != 1:
            mensaje(self, "Aviso", "Marque una sola operación: suma, resta o multiplicación")
            return
        canales = [self.spin_c1.value(), self.spin_c2.value(), self.spin_c3.value(), self.spin_c4.value()]
        pmin = self.spin_min.value()
        pmax = self.spin_max.value()
        if pmin >= pmax:
            mensaje(self, "Aviso", "El punto mínimo debe ser menor que el punto máximo")
            return
        tiempo, senales, resultado, unidad = self.__coordinador.operarMAT(self.__mat, marcadas[0],
                                                                          canales, pmin, pmax)
        self.sc.graficar_operacion(tiempo, senales, canales, resultado, marcadas[0], unidad, pmin, pmax)

    def estadistica(self):
        if self.matriz_lista() == False:
            return
        eje1 = int(self.combo_eje1.currentText())
        eje2 = int(self.combo_eje2.currentText())
        if eje1 == eje2:
            mensaje(self, "Aviso", "Elija dos ejes diferentes")
            return
        promedio, desviacion = self.__coordinador.estadisticaMAT(self.__mat, eje1, eje2)
        self.etiqueta_resultado.setText(f"Forma final del vector: {promedio.shape}")
        self.sc.graficar_boxplot(promedio, desviacion, eje1, eje2)

    # ---------------- General ----------------
    def guardar_grafico(self):
        ruta, _ = QFileDialog.getSaveFileName(self, "Guardar gráfico", "", "Imagen PNG (*.png)")
        if ruta != "":
            self.sc.guardar(ruta)

    def cerrar_sesion(self):
        self.__ventanaPadre.show()
        self.close()
