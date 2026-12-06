import csv
import json
import os
from datetime import datetime

import pandas as pd

ARCHIVO_HISTORIAL = "historial.csv"
ARCHIVO_RESUMEN = "resumen.json"
PREFIJO_RESULTADO = "resultado_"


def cargar_csv(ruta):
    filas = []
    with open(ruta, "r", encoding="utf-8", newline="") as archivo:
        lector = csv.reader(archivo)
        encabezados = next(lector)
        for fila in lector:
            if fila:
                filas.append(fila)
    return encabezados, filas


def guardar_csv(ruta, encabezados, filas):
    with open(ruta, "w", encoding="utf-8", newline="") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(encabezados)
        escritor.writerows(filas)


def guardar_json(ruta, datos):
    with open(ruta, "w", encoding="utf-8") as archivo:
        json.dump(datos, archivo, ensure_ascii=False, indent=2)


def cargar_json(ruta):
    with open(ruta, "r", encoding="utf-8") as archivo:
        return json.load(archivo)





def cargar_dataframe(ruta):
    return pd.read_csv(ruta)


def dataframe_a_listas(df):
    encabezados = list(df.columns)
    filas = df.astype(str).values.tolist()
    return encabezados, filas
