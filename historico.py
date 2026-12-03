# -*- coding: utf-8 -*-
"""
Created on Thu Nov 19 10:30:32 2026

@author: Camino
"""

import csv
import os
from datetime import datetime

ARCHIVO_HISTORICO = "historico_precios.csv"

COLUMNAS = [
    "fecha_consulta",
    "fuente",
    "aerolinea",
    "origen",
    "destino",
    "fecha",
    "hora_salida",
    "precio_eur",
]


def guardar_historico(vuelos, ruta_csv=ARCHIVO_HISTORICO):
    """Añade una lista de diccionarios de vuelos al CSV histórico."""
    if not vuelos:
        return

    archivo_existe = os.path.exists(ruta_csv)
    momento_consulta = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(ruta_csv, mode="a", newline="", encoding="utf-8") as fichero:
        escritor = csv.DictWriter(fichero, fieldnames=COLUMNAS)

        if not archivo_existe:
            escritor.writeheader()

        for vuelo in vuelos:
            fila = {
                "fecha_consulta": momento_consulta,
                "fuente": vuelo.get("fuente"),
                "aerolinea": vuelo.get("aerolinea"),
                "origen": vuelo.get("origen"),
                "destino": vuelo.get("destino"),
                "fecha": vuelo.get("fecha"),
                "hora_salida": vuelo.get("hora_salida"),
                "precio_eur": vuelo.get("precio_eur"),
            }
            escritor.writerow(fila)