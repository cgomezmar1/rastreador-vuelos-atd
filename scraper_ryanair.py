# -*- coding: utf-8 -*-
"""
Created on Tue Nov 17 11:54:48 2026

@author: Camino
"""

import requests

def buscar_ryanair(origen, destino, fecha):
    # 1. Sacar el mes de la fecha → "2026-11-01" (fecha[:7] + "-01")
    mes = fecha[:7] + "-01"
    
    # 2. Hacer la petición con origen, destino y ese mes en la URL
    url = f"https://www.ryanair.com/api/farfnd/v4/oneWayFares/{origen}/{destino}/cheapestPerDay"
    
    parametros = {
        "outboundMonthOfDate": mes,
        "currency": "EUR"
    }
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
    }
    
    # 3. Protegemos la petición ante fallos de red o tiempos de espera excesivos
    try:
        respuesta = requests.get(url, params=parametros, headers=headers, timeout=10)
    except requests.exceptions.RequestException as e:
        print(f"Aviso: no se pudo conectar con Ryanair ({e})")
        return []
    
    if respuesta.status_code != 200:
        print(f"Aviso: La petición para {origen} -> {destino} devolvió el código {respuesta.status_code}")
        return []
        
    datos = respuesta.json()
    fares = datos.get("outbound", {}).get("fares", [])
    
    resultados = []
    
    # 4. Recorrer la lista de días y quedarse SOLO con el de 'fecha'
    for item in fares:
        if item.get("day") == fecha:
            if item.get("unavailable") or item.get("price") is None:
                continue
                
            dep_date = item.get("departureDate")
            hora_salida = dep_date.split("T")[1][:5] if dep_date else None
            
            precio_dict = item.get("price")
            precio_eur = precio_dict.get("value") if precio_dict else None
            
            vuelo = {
                "fuente": "Ryanair",
                "aerolinea": "Ryanair",
                "origen": origen,
                "destino": destino,
                "fecha": fecha,
                "hora_salida": hora_salida,
                "precio_eur": precio_eur
            }
            resultados.append(vuelo)
            
    return resultados

# Esto solo se ejecuta si lanzas ESTE fichero directamente, no al importarlo en main.py
if __name__ == "__main__":
    print("Prueba VLC -> STN:")
    print(buscar_ryanair("VLC", "STN", "2026-11-25"))
    print("\nPrueba MAD -> BGY:")
    print(buscar_ryanair("MAD", "BGY", "2026-11-25"))