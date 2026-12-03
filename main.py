# -*- coding: utf-8 -*-
"""
Created on Tue Nov 17 12:17:49 2026

@author: Camino
"""

from datetime import datetime, date
from scraper_ryanair import buscar_ryanair
from scraper_google import buscar_google
from limpieza import limpiar_vuelos
from historico import guardar_historico


def pedir_codigo(mensaje):
    """Pide y valida que el código tenga exactamente 3 letras."""
    while True:
        codigo = input(mensaje).strip().upper()
        if len(codigo) == 3 and codigo.isalpha():
            return codigo
        print("Error: El código de aeropuerto debe tener exactamente 3 letras (ej. VLC). Vuelve a intentarlo.")


def pedir_fecha():
    """Pide la fecha, valida formato, asegura que no sea pasada y la devuelve normalizada."""
    while True:
        texto = input("Introduce la fecha del vuelo (formato AAAA-MM-DD): ").strip()
        try:
            fecha_dt = datetime.strptime(texto, "%Y-%m-%d").date()
            if fecha_dt < date.today():
                print("Error: La fecha no puede ser anterior a hoy. Vuelve a intentarlo.")
                continue
            return fecha_dt.strftime("%Y-%m-%d")
        except ValueError:
            print("Error: Formato incorrecto o fecha inexistente (recuerda AAAA-MM-DD). Vuelve a intentarlo.")


def pedir_umbral():
    """Pide un precio máximo, acepta coma decimal y valida que sea mayor que 0."""
    while True:
        texto = input("Introduce tu precio máximo de umbral (ej. 150 o 150,50): ").strip()
        texto = texto.replace(',', '.')
        try:
            umbral = float(texto)
            if umbral <= 0:
                print("Error: El umbral debe ser un valor mayor que 0. Vuelve a intentarlo.")
                continue
            return umbral
        except ValueError:
            print("Error: Introduce un número válido (ej. 150 o 150.50). Vuelve a intentarlo.")


def main():
    print("=== RASTREADOR DE VUELOS CON UMBRAL ===")

    # 1. Entradas validadas
    origen = pedir_codigo("Código de origen (ej. VLC): ")
    destino = pedir_codigo("Código de destino (ej. STN): ")
    fecha = pedir_fecha()
    umbral = pedir_umbral()

    print(f"\nBuscando vuelos de {origen} a {destino} para el día {fecha} (umbral máx: {umbral:.2f} €)...")

    # 2. Adquisición: las dos fuentes con los mismos datos, y unión de las listas
    vuelos_ryanair = buscar_ryanair(origen, destino, fecha)
    vuelos_google = buscar_google(origen, destino, fecha)
    resultados = vuelos_ryanair + vuelos_google

    # 3. Homogeneización: precios numéricos, horas unificadas, sin duplicados, ordenados por precio
    resultados = limpiar_vuelos(resultados)

    # 4. Decisión: comparar con el umbral y mostrar
    if not resultados:
        print("No se han encontrado vuelos para los criterios seleccionados.")
    else:
        print(f"\n--- RESULTADOS ({len(resultados)} vuelos, del más barato al más caro) ---")
        encontrados_bajo_umbral = False

        for vuelo in resultados:
            precio = vuelo['precio_eur']
            linea = f"[{vuelo['fuente']}] {vuelo['aerolinea']} | {vuelo['origen']} -> {vuelo['destino']} | {vuelo['fecha']} {vuelo['hora_salida']} | {precio:.2f} €"
            if precio <= umbral:
                print(f"{linea}  <-- ¡Por debajo de tu umbral!")
                encontrados_bajo_umbral = True
            else:
                print(linea)

        if not encontrados_bajo_umbral:
            mas_barato = resultados[0]   # la lista ya viene ordenada por precio
            print(f"\nNingún vuelo baja de {umbral:.2f} €. El más barato es {mas_barato['precio_eur']:.2f} € ({mas_barato['aerolinea']}, vía {mas_barato['fuente']}).")

        # 5. Almacenamiento
        guardar_historico(resultados)
        print("Consulta guardada en historico_precios.csv.")


if __name__ == "__main__":
    main()