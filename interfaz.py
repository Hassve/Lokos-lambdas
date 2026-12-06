from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QTabWidget, QLabel,
    QLineEdit, QPushButton, QComboBox, QDoubleSpinBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QInputDialog, QFileDialog, QGroupBox, QPlainTextEdit,
    QAbstractItemView,
)
from PyQt5.QtCore import Qt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas

import analisis
import archivos
import graficos

NOMBRE_PROYECTO = "DataLab Hub"
NOMBRE_GRUPO = "LokosLambda"
SUBTITULO = "Exploración de datos de pingüinos de Palmer"
TITULO_TAB_GRAFICOS = "Gráficos"

# (título de la pestaña, función que genera la figura)
GRAFICOS = (
    ("Registros por isla", graficos.figura_registros_por_isla),
    ("Aleta vs. masa", graficos.figura_aleta_vs_masa),
    ("Masa por sexo", graficos.figura_masa_por_sexo),
)

ESTILO = """
QMainWindow, QWidget { background: #f4f6fa; font-size: 13px; }
QLabel { background: transparent; }
QLabel#titulo { font-size: 22px; font-weight: bold; color: white; }
QLabel#subtitulo { font-size: 12px; color: #d6e4ff; }
QWidget#cabecera { background: #1f3a5f; }
QGroupBox { font-weight: bold; border: 1px solid #c5cfe0; border-radius: 6px; margin-top: 10px; padding: 8px; background: white; }
QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 4px; color: #1f3a5f; }
QPushButton { background: #2e6fd1; color: white; border: none; border-radius: 4px; padding: 6px 12px; }
QPushButton:hover { background: #2559a8; }
QPushButton:disabled { background: #a9b4c6; color: #eef1f6; }
QPushButton#salir { background: #c0392b; }
QPushButton#salir:hover { background: #962d22; }
QPushButton#secundario { background: #5b6b82; }
QPushButton#secundario:hover { background: #46546a; }
QLineEdit, QComboBox, QDoubleSpinBox { background: white; border: 1px solid #c5cfe0; border-radius: 4px; padding: 3px 6px; }
QLineEdit:focus, QComboBox:focus, QDoubleSpinBox:focus { border: 1px solid #2e6fd1; }
QTabWidget::pane { border: 1px solid #c5cfe0; background: #f4f6fa; }
QTableWidget { background: white; alternate-background-color: #eef3fa; gridline-color: #d8dfeb; }
QHeaderView::section { background: #1f3a5f; color: white; padding: 4px; border: none; }
QLabel#estado { color: #1f3a5f; font-weight: bold; }
"""


class VentanaDataLab(QMainWindow):
    """Ventana principal: solo arma la interfaz y delega los cálculos a `analisis` y `archivos`."""

    def __init__(self, df, encabezados, filas):
        super().__init__()
        self.df = df
        self.encabezados = encabezados
        self.filas = filas
        # Último resultado mostrado en la tabla (lo usan guardar y exportar)
        self.enc_actual = []
        self.filas_actuales = []
        self._graficos_cargados = False

        self.setWindowTitle(f"{NOMBRE_PROYECTO} - Grupo {NOMBRE_GRUPO}")
        self.resize(1100, 720)
        self.setStyleSheet(ESTILO)

        central = QWidget()
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 8)
        layout.addWidget(self._crear_cabecera())

        self.pestanas = QTabWidget()
        self.pestanas.addTab(self._crear_tab_consultas(), "Consultas")
        self.indice_graficos = self.pestanas.addTab(self._crear_tab_graficos(), TITULO_TAB_GRAFICOS)
        self.pestanas.addTab(self._crear_tab_historial(), "Historial y resumen")
        self.pestanas.currentChanged.connect(self._al_cambiar_pestana)
        layout.addWidget(self.pestanas, 1)

        fila_salir = QHBoxLayout()
        fila_salir.setContentsMargins(10, 0, 10, 0)
        fila_salir.addStretch()
        fila_salir.addWidget(self._boton("Salir", self.close, "salir"))
        layout.addLayout(fila_salir)

        self.setCentralWidget(central)
        self.statusBar().showMessage(
            f"Dataset cargado: {len(filas)} registros, {len(encabezados)} columnas")

    # ---------- Helpers de construcción ----------

    def _boton(self, texto, funcion, nombre_objeto=None):
        """Crea un botón ya conectado a su función y con el estilo indicado."""
        boton = QPushButton(texto)
        if nombre_objeto:
            boton.setObjectName(nombre_objeto)
        boton.clicked.connect(funcion)
        return boton

    def _combo(self, opciones):
        combo = QComboBox()
        combo.addItems(opciones)
        return combo

    def _crear_tabla(self):
        """Tabla de solo lectura con filas alternadas y columnas que ocupan todo el ancho."""
        tabla = QTableWidget()
        tabla.setEditTriggers(QAbstractItemView.NoEditTriggers)
        tabla.setSelectionBehavior(QAbstractItemView.SelectRows)
        tabla.setAlternatingRowColors(True)
        tabla.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        return tabla

    def _crear_cabecera(self):
        cabecera = QWidget()
        cabecera.setObjectName("cabecera")
        caja = QVBoxLayout(cabecera)
        titulo = QLabel(f"{NOMBRE_PROYECTO}  ·  Grupo {NOMBRE_GRUPO}")
        titulo.setObjectName("titulo")
        subtitulo = QLabel(SUBTITULO)
        subtitulo.setObjectName("subtitulo")
        caja.addWidget(titulo)
        caja.addWidget(subtitulo)
        return cabecera

    # ---------- Pestaña: Consultas ----------

    def _crear_tab_consultas(self):
        pagina = QWidget()
        layout = QVBoxLayout(pagina)

        caja = QGroupBox("Consultas")
        grilla = QGridLayout(caja)

        # Fila 0: búsqueda por texto
        self.txt_buscar = QLineEdit()
        self.txt_buscar.setPlaceholderText("Ej. Papua, Biscoe, HEMBRA")
        self.txt_buscar.setClearButtonEnabled(True)
        self.txt_buscar.returnPressed.connect(self.accion_buscar)
        grilla.addWidget(QLabel("Buscar término:"), 0, 0)
        grilla.addWidget(self.txt_buscar, 0, 1, 1, 4)
        grilla.addWidget(self._boton("Buscar", self.accion_buscar), 0, 5)

        # Fila 1: filtro numérico
        self.cmb_filtro = self._combo(analisis.CAMPOS_NUMERICOS)
        self.cmb_filtro.setCurrentText("masa_corporal_g")
        self.spin_umbral = QDoubleSpinBox()
        self.spin_umbral.setRange(0, 100000)
        self.spin_umbral.setDecimals(1)
        self.spin_umbral.setValue(5000)
        grilla.addWidget(QLabel("Filtrar (mayor a):"), 1, 0)
        grilla.addWidget(self.cmb_filtro, 1, 1, 1, 2)
        grilla.addWidget(self.spin_umbral, 1, 3, 1, 2)
        grilla.addWidget(self._boton("Filtrar", self.accion_filtrar), 1, 5)

        # Fila 2: estadísticas
        self.cmb_stats = self._combo(analisis.CAMPOS_NUMERICOS)
        grilla.addWidget(QLabel("Estadísticas de:"), 2, 0)
        grilla.addWidget(self.cmb_stats, 2, 1, 1, 4)
        grilla.addWidget(self._boton("Estadísticas", self.accion_estadisticas), 2, 5)

        # Fila 3: agrupar
        self.cmb_agrupar = self._combo(analisis.CAMPOS_TEXTO)
        grilla.addWidget(QLabel("Agrupar por:"), 3, 0)
        grilla.addWidget(self.cmb_agrupar, 3, 1, 1, 4)
        grilla.addWidget(self._boton("Agrupar", self.accion_agrupar), 3, 5)

        # Filas 4-5: comparar dos grupos
        self.cmb_comp_campo = self._combo(analisis.CAMPOS_TEXTO)
        self.cmb_comp_a = QComboBox()
        self.cmb_comp_b = QComboBox()
        self.cmb_comp_num = self._combo(analisis.CAMPOS_NUMERICOS)
        self.btn_comparar = self._boton("Comparar", self.accion_comparar)

        # Las conexiones se hacen antes de llenar los combos para que el botón
        # quede bien habilitado/deshabilitado desde el inicio.
        self.cmb_comp_campo.currentTextChanged.connect(self.actualizar_valores_comparacion)
        self.cmb_comp_a.currentTextChanged.connect(self._actualizar_boton_comparar)
        self.cmb_comp_b.currentTextChanged.connect(self._actualizar_boton_comparar)
        self.actualizar_valores_comparacion()
        self._actualizar_boton_comparar()

        grilla.addWidget(QLabel("Comparar:"), 4, 0)
        grilla.addWidget(self.cmb_comp_campo, 4, 1)
        grilla.addWidget(self.cmb_comp_a, 4, 2)
        grilla.addWidget(QLabel("vs."), 4, 3, Qt.AlignCenter)
        grilla.addWidget(self.cmb_comp_b, 4, 4)
        grilla.addWidget(self.btn_comparar, 4, 5)
        grilla.addWidget(QLabel("Campo numérico:"), 5, 0)
        grilla.addWidget(self.cmb_comp_num, 5, 1, 1, 4)
        grilla.setColumnStretch(1, 1)
        layout.addWidget(caja)

        self.lbl_estado = QLabel("Realiza una consulta para ver resultados.")
        self.lbl_estado.setObjectName("estado")
        layout.addWidget(self.lbl_estado)

        self.tabla = self._crear_tabla()
        layout.addWidget(self.tabla, 1)

        fila = QHBoxLayout()
        for texto, funcion in (("Guardar resultado", self.accion_guardar),
                               ("Cargar resultado guardado", self.accion_cargar),
                               ("Exportar a CSV", self.accion_exportar)):
            fila.addWidget(self._boton(texto, funcion, "secundario"))
        fila.addStretch()
        layout.addLayout(fila)
        return pagina

    def _actualizar_boton_comparar(self, *_):
        """Habilita 'Comparar' solo si hay dos valores distintos seleccionados."""
        a = self.cmb_comp_a.currentText()
        b = self.cmb_comp_b.currentText()
        self.btn_comparar.setEnabled(bool(a) and bool(b) and a != b)

    # ---------- Pestaña: Gráficos (carga diferida) ----------

    def _crear_tab_graficos(self):
        """Devuelve el contenedor vacío; los gráficos se generan al abrir la pestaña."""
        self.tabs_graficos = QTabWidget()
        return self.tabs_graficos

    def _al_cambiar_pestana(self, indice):
        if indice == self.indice_graficos:
            self._cargar_graficos()

    def _cargar_graficos(self):
        if self._graficos_cargados:
            return
        self._graficos_cargados = True
        for titulo, funcion in GRAFICOS:
            try:
                contenido = FigureCanvas(funcion(self.df))
            except Exception as error:  # un gráfico fallido no debe tumbar la app
                contenido = QLabel(f"No se pudo generar el gráfico:\n{error}")
                contenido.setAlignment(Qt.AlignCenter)
                contenido.setWordWrap(True)
            self.tabs_graficos.addTab(contenido, titulo)

    # ---------- Pestaña: Historial y resumen ----------

    def _crear_tab_historial(self):
        pagina = QWidget()
        layout = QHBoxLayout(pagina)

        caja_hist = QGroupBox("Historial de consultas")
        v = QVBoxLayout(caja_hist)
        self.tabla_historial = self._crear_tabla()
        v.addWidget(self.tabla_historial)
        v.addWidget(self._boton("Actualizar historial", self.actualizar_historial))
        layout.addWidget(caja_hist, 3)

        caja_res = QGroupBox("Resumen del dataset (resumen.json)")
        v = QVBoxLayout(caja_res)
        self.txt_resumen = QPlainTextEdit()
        self.txt_resumen.setReadOnly(True)
        v.addWidget(self.txt_resumen)
        layout.addWidget(caja_res, 2)

        self.actualizar_historial()
        self.mostrar_resumen()
        return pagina

    def _mostrar_tabla(self, tabla, encabezados, filas):
        tabla.clear()
        tabla.setColumnCount(len(encabezados))
        tabla.setHorizontalHeaderLabels(encabezados)
        tabla.setRowCount(len(filas))
        for i, fila in enumerate(filas):
            for j, valor in enumerate(fila):
                tabla.setItem(i, j, QTableWidgetItem(str(valor)))

    def _mostrar_resultado(self, encabezados, filas, mensaje):
        self.enc_actual = encabezados
        self.filas_actuales = filas
        self._mostrar_tabla(self.tabla, encabezados, filas)
        self.lbl_estado.setText(mensaje)

    def actualizar_valores_comparacion(self):
        campo = self.cmb_comp_campo.currentText()
        unicos = analisis.valores_unicos(self.encabezados, self.filas, campo)
        for combo in (self.cmb_comp_a, self.cmb_comp_b):
            combo.clear()
            combo.addItems(unicos)
        if self.cmb_comp_b.count() > 1:
            self.cmb_comp_b.setCurrentIndex(1)

    def actualizar_historial(self):
        entradas = archivos.leer_historial()
        self._mostrar_tabla(self.tabla_historial, ["Fecha y hora", "Consulta", "Resultados"], entradas)

    def mostrar_resumen(self):
        try:
            resumen = archivos.cargar_json(archivos.ARCHIVO_RESUMEN)
        except FileNotFoundError:
            self.txt_resumen.setPlainText("No se encontró resumen.json.")
            return
        lineas = [f"Total de registros: {resumen['total_registros']}", "", "Valores distintos:"]
        lineas += [f"  {campo}: {n}" for campo, n in resumen["valores_unicos"].items()]
        lineas += ["", "Campos numéricos:"]
        for campo, d in resumen["numericos"].items():
            lineas.append(f"  {campo}: máx {d['maximo']} · mín {d['minimo']} · prom {d['promedio']}")
        self.txt_resumen.setPlainText("\n".join(lineas))

    def accion_buscar(self):
        termino = self.txt_buscar.text().strip()
        if termino == "":
            QMessageBox.warning(self, "Buscar", "Escribe un término para buscar.")
            return
        resultados = analisis.buscar(self.filas, termino)
        archivos.registrar_historial(f"buscar: {termino}", len(resultados))
        self._mostrar_resultado(self.encabezados, resultados, f"Se encontraron {len(resultados)} registros.")
        self.actualizar_historial()

    def accion_filtrar(self):
        campo = self.cmb_filtro.currentText()
        umbral = self.spin_umbral.value()
        resultados = analisis.filtrar_mayor_que(self.encabezados, self.filas, campo, umbral)
        archivos.registrar_historial(f"{campo} mayor a {umbral}", len(resultados))
        self._mostrar_resultado(self.encabezados, resultados,
                                f"{len(resultados)} registros con {campo} mayor a {umbral}.")
        self.actualizar_historial()

    def accion_estadisticas(self):
        campo = self.cmb_stats.currentText()
        maximo, minimo, promedio = analisis.estadisticas(self.encabezados, self.filas, campo)
        fila = [campo, f"{maximo}", f"{minimo}", f"{promedio:.1f}"]
        self._mostrar_resultado(["campo", "maximo", "minimo", "promedio"], [fila],
                                f"Estadísticas de {campo}")

    def accion_agrupar(self):
        campo = self.cmb_agrupar.currentText()
        pares = analisis.agrupar_por(self.encabezados, self.filas, campo)
        filas = [[categoria, cantidad] for categoria, cantidad in pares]
        self._mostrar_resultado([campo, "cantidad"], filas, f"Registros agrupados por {campo}")

    def accion_comparar(self):
        campo = self.cmb_comp_campo.currentText()
        a = self.cmb_comp_a.currentText()
        b = self.cmb_comp_b.currentText()
        num = self.cmb_comp_num.currentText()
        if a == b:
            QMessageBox.warning(self, "Comparar", "Elige dos valores distintos.")
            return
        res = analisis.comparar_grupos(self.encabezados, self.filas, campo, a, b, num)
        filas = [[g, d["cantidad"], d["maximo"], d["minimo"], f"{d['promedio']:.1f}"] for g, d in res.items()]
        self._mostrar_resultado([campo, "cantidad", "maximo", "minimo", "promedio"], filas,
                                f"Comparación de {num}: {a} vs. {b}")

    def accion_guardar(self):
        if not self.filas_actuales:
            QMessageBox.information(self, "Guardar", "No hay resultados para guardar.")
            return
        nombre, aceptado = QInputDialog.getText(self, "Guardar resultado", "Nombre del archivo (ej. grandes):")
        if not aceptado:
            return
        ruta = archivos.guardar_resultado(nombre, self.enc_actual, self.filas_actuales)
        if ruta is None:
            QMessageBox.warning(self, "Guardar", "Nombre no válido, no se guardó.")
        else:
            QMessageBox.information(self, "Guardar", f"Guardado en {ruta}")

    def accion_cargar(self):
        guardados = archivos.listar_resultados()
        if not guardados:
            QMessageBox.information(self, "Cargar", "No hay resultados guardados todavía.")
            return
        ruta, aceptado = QInputDialog.getItem(self, "Cargar resultado", "Resultado guardado:", guardados, 0, False)
        if aceptado:
            encabezados, filas = archivos.cargar_csv(ruta)
            self._mostrar_resultado(encabezados, filas, f"Cargado {ruta}: {len(filas)} registros.")

    def accion_exportar(self):
        if not self.filas_actuales:
            QMessageBox.information(self, "Exportar", "No hay resultados para exportar.")
            return
        ruta, _ = QFileDialog.getSaveFileName(self, "Exportar a CSV", "resultados.csv", "Archivos CSV (*.csv)")
        if ruta:
            archivos.guardar_csv(ruta, self.enc_actual, self.filas_actuales)
            self.statusBar().showMessage(f"Resultados exportados a {ruta}", 5000)
