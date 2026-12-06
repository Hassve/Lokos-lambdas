# DataLab Hub – Pingüinos de Palmer (Entrega Final)

**Grupo:** LokosLambda · **Curso:** Programación de Computadores 2026-2 · Universidad Nacional de Colombia

## Descripción
Aplicación de escritorio con interfaz gráfica (PyQt5) para explorar datos reales de pingüinos del archipiélago de Palmer (especie, isla, medidas de pico y aleta, masa corporal y sexo). Integra todo lo construido en las Entregas 1 y 2 (búsqueda, estadísticas, filtros, agrupación, comparación, historial, guardado de resultados y resumen) y agrega visualizaciones con Matplotlib.

## Preguntas que respondemos
- ¿Qué especie pesa más? → **Papua** (5.092 g en promedio, unos 1.350 g más que las otras dos).
- ¿Cómo cambia el peso entre machos y hembras? → Los **machos pesan más en las tres especies**.
- ¿Qué isla concentra cada especie? → Papua solo en **Biscoe**, Barbijo solo en **Dream**; Adelia vive en las tres islas.

La conclusión visual está en `conclusion_visual.png`.

## Estructura
```
DataLab-Pinguinos/
├── main.py                 ← lanza la interfaz gráfica
├── interfaz.py             ← ventana PyQt5 (solo llama funciones, sin lógica de análisis)
├── analisis.py             ← funciones de análisis (igual que en la Entrega 2)
├── archivos.py             ← lectura/escritura CSV, JSON, historial + carga con Pandas
├── graficos.py             ← figuras de Matplotlib
├── pinguinos_completo.csv  ← dataset (333 registros)
├── requirements.txt
├── historial.csv           ← se genera solo al hacer consultas
├── resumen.json            ← se genera solo al iniciar
├── resultado_<nombre>.csv  ← se generan al guardar resultados
└── README.md
```

## Cómo ejecutar
1. Instala Python 3.
2. Instala las librerías: `pip install -r requirements.txt`
3. Deja todos los archivos en la misma carpeta y ejecuta: `python3 main.py` (en Windows: `python main.py`).

## Qué se puede hacer en la ventana
| Pestaña | Funcionalidad |
|---|---|
| **Consultas** | Buscar un término, filtrar por valor mayor a, estadísticas (máx, mín y promedio), agrupar por categoría y comparar dos grupos. Los resultados salen en una tabla. Botones para **guardar** el resultado, **cargar** uno guardado y **exportar a CSV**. |
| **Gráficos** | 3 gráficos de Matplotlib embebidos: registros por isla y especie (barras), aleta vs. masa (dispersión) y masa promedio por especie y sexo (barras). |
| **Historial y resumen** | Tabla con el historial de consultas y el resumen del dataset (`resumen.json`). |
| **Salir** | Cierra la aplicación. |

## Librerías externas
- **Pandas:** carga del dataset (`archivos.cargar_dataframe`) y agrupaciones para los gráficos.
- **Matplotlib:** gráficos embebidos en la ventana.
- **PyQt5:** interfaz gráfica.

## Separación lógica–interfaz
`interfaz.py` solo construye la ventana y llama a funciones de `analisis.py`, `archivos.py` y `graficos.py`. Ningún bucle de `interfaz.py` recorre el dataset: los recorridos del dataset viven en `analisis.py`.

