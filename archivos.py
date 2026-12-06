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

def nombre_seguro(texto):
    limpio = ""
    for c in texto.strip().lower():
        if c.isalnum() or c == "_":
            limpio += c
        elif c == " ":
            limpio += "_"
    return limpio


def guardar_resultado(nombre, encabezados, filas):
    nombre = nombre_seguro(nombre)
    if nombre == "":
        return None
    ruta = PREFIJO_RESULTADO + nombre + ".csv"
    guardar_csv(ruta, encabezados, filas)
    return ruta


def listar_resultados():
    archivos = []
    for nombre in os.listdir("."):
        if nombre.startswith(PREFIJO_RESULTADO) and nombre.endswith(".csv"):
            archivos.append(nombre)
    archivos.sort()
    return archivos


def registrar_historial(consulta, cantidad, ruta=ARCHIVO_HISTORIAL):
    es_nuevo = not os.path.exists(ruta)
    with open(ruta, "a", encoding="utf-8", newline="") as archivo:
        escritor = csv.writer(archivo)
        if es_nuevo:
            escritor.writerow(["fecha", "consulta", "resultados"])
        ahora = datetime.now().strftime("%Y-%m-%d %H:%M")
        escritor.writerow([ahora, consulta, cantidad])


def leer_historial(ruta=ARCHIVO_HISTORIAL):
    if not os.path.exists(ruta):
        return []
    _, filas = cargar_csv(ruta)
    return filas



def cargar_dataframe(ruta):
    return pd.read_csv(ruta)


def dataframe_a_listas(df):
    encabezados = list(df.columns)
    filas = df.astype(str).values.tolist()
    return encabezados, filas
