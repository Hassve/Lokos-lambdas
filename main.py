import os
import sys

from PyQt5.QtWidgets import QApplication

import analisis
import archivos
from interfaz import VentanaDataLab

ARCHIVO_DATOS = "pinguinos_completo.csv"


def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    df = archivos.cargar_dataframe(ARCHIVO_DATOS)
    encabezados, filas = archivos.dataframe_a_listas(df)
    archivos.guardar_json(archivos.ARCHIVO_RESUMEN, analisis.generar_resumen(encabezados, filas))

    app = QApplication(sys.argv)
    ventana = VentanaDataLab(df, encabezados, filas)
    ventana.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
