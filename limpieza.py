# -*- coding: utf-8 -*-
"""
Created on Thu Oct  8 11:36:51 2026

@author: emmaa
"""

# Proyecto ATD limpieza
# Supone que los precios en texto vienen en formato español (1.234,50).
# Los precios que ya son números (Ryanair) no pasan por esta conversión.
from datetime import datetime
def limpiar_precio(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    v = v.replace("€", "")
    v = v.replace("euros", "")
    v = v.strip()
    if v == "":
        return None
    v = v.replace(".", "")
    v = v.replace(",", ".")
    try:
        return float(v)
    except ValueError:
        return None

def limpiar_hora(hora):
    if hora is None:
        return None
    try:
        h = datetime.strptime(hora, "%H:%M")
        return h.strftime("%H:%M")
    except ValueError:
        return None
    
def limpiar_vuelos(vuelos):
    vuelos_limpios = []
    vistos = set()
    
    for vuelo in vuelos:
        precio = limpiar_precio(vuelo.get("precio_eur"))
        if precio is None:
            continue
        nuevo = {
            "fuente": vuelo.get("fuente"),
            "aerolinea": vuelo.get("aerolinea"),
            "origen": vuelo.get("origen"),
            "destino": vuelo.get("destino"),
            "fecha": vuelo.get("fecha"),
            "hora_salida": limpiar_hora(vuelo.get("hora_salida")),
            "precio_eur": precio,
            }
        plantilla = (nuevo["fuente"], nuevo["aerolinea"], nuevo["hora_salida"], nuevo["precio_eur"])
        if plantilla in vistos:
            continue
        vistos.add(plantilla)
        vuelos_limpios.append(nuevo)
    return sorted(vuelos_limpios, key = lambda v:v["precio_eur"])
        

# Pruebas: solo se ejecutan al lanzar este fichero directamente, no al importarlo desde main.py
if __name__ == "__main__":

    # --- Pruebas de limpiar_precio ---
    print("--- limpiar_precio ---")
    print(limpiar_precio("45,50 €"))    # esperado: 45.5
    print(limpiar_precio("156 €"))      # esperado: 156.0
    print(limpiar_precio("1.234 €"))    # esperado: 1234.0
    print(limpiar_precio("45 euros"))   # esperado: 45.0
    print(limpiar_precio(89.99))        # esperado: 89.99
    print(limpiar_precio(None))         # esperado: None
    print(limpiar_precio(""))           # esperado: None

    # --- Pruebas de limpiar_hora ---
    print("\n--- limpiar_hora ---")
    print(limpiar_hora("9:55"))         # esperado: 09:55
    print(limpiar_hora("12:30"))        # esperado: 12:30
    print(limpiar_hora(None))           # esperado: None
    print(limpiar_hora("hola"))         # esperado: None

    # --- Prueba de limpiar_vuelos ---
    vuelos_prueba = [
        # Ryanair: el precio ya viene como número
        {"fuente": "Ryanair", "aerolinea": "Ryanair", "origen": "VLC", "destino": "STN",
         "fecha": "2026-11-25", "hora_salida": "12:30", "precio_eur": 126.48},
        # Google: precio como texto y hora sin cero
        {"fuente": "Google Flights", "aerolinea": "Turkish Airlines", "origen": "VLC", "destino": "STN",
         "fecha": "2026-11-25", "hora_salida": "9:55", "precio_eur": "560", "info_bruta": "A partir de 560 euros..."},
        # Google: precio con punto de miles
        {"fuente": "Google Flights", "aerolinea": "Iberia", "origen": "VLC", "destino": "STN",
         "fecha": "2026-11-25", "hora_salida": "14:55", "precio_eur": "1.185", "info_bruta": "..."},
        # Google: sin precio → debe descartarse
        {"fuente": "Google Flights", "aerolinea": None, "origen": "VLC", "destino": "STN",
         "fecha": "2026-11-25", "hora_salida": None, "precio_eur": None, "info_bruta": "..."},
        # Google: DUPLICADO del de Turkish (hora con cero y otro texto) → debe descartarse
        {"fuente": "Google Flights", "aerolinea": "Turkish Airlines", "origen": "VLC", "destino": "STN",
         "fecha": "2026-11-25", "hora_salida": "09:55", "precio_eur": "560", "info_bruta": "otro texto distinto"},
    ]

    print("\n--- limpiar_vuelos ---")
    print(f"Vuelos de entrada: {len(vuelos_prueba)}")    # esperado: 5
    vuelos_limpios = limpiar_vuelos(vuelos_prueba)
    print(f"Vuelos de salida: {len(vuelos_limpios)}")    # esperado: 3 (sin el de None ni el duplicado)
    for v in vuelos_limpios:
        print(v)
    
    
    

    