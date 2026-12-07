# -*- coding: utf-8 -*-
"""
Created on Thu Dec  3 10:14:16 2026

@author: emmaa
"""

import socket
import json 
from datetime import datetime, date

# Entrada de datos del usuario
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

# Comunicación con el servidor

HOST = "127.0.0.1"
PORT = 5000


def recibir_linea(conexion):
    """Lee del socket hasta encontrar el salto de línea que marca el fin del mensaje. Recibe el socket conectado y devuelve el mensaje como texto, sin el salto de línea."""
    acumulador = b""
    while not acumulador.endswith(b"\n"):
        trozo = conexion.recv(1024)
        if trozo == b"":
            break
        acumulador += trozo
    return acumulador.decode().strip()

def consultar_servidor(consulta):
    """Envía la consulta al servidor por un socket TCP y devuelve la lista de vuelos que responde. Recibe un diccionario con origen, destino y fecha. Si no puede conectar o la respuesta llega vacía, devuelve una lista vacía."""
    cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        cliente.connect((HOST,PORT))
        mensaje = json.dumps(consulta) + "\n"
        cliente.sendall(mensaje.encode())
        respuesta = recibir_linea(cliente)
        if respuesta == "":
            return []
        return json.loads(respuesta)
    except ConnectionRefusedError:
        print("No se puede conectar con el servidor. ¿Está encendido?")
        return []
    finally:
        cliente.close()
        
def mostrar_resultados(vuelos, umbral):
    """Muestra por pantalla todos los vuelos y marca los que están por debajo del umbral. Recibe la lista de vuelos y el umbral. Si ninguno lo cumple, indica cuál es el más barato. No devuelve nada."""
    if not vuelos:
        print("No se han encontrado vuelos para los criterios seleccionados.")
    else:
        print(f"\n--- RESULTADOS ({len(vuelos)} vuelos, del más barato al más caro) ---")
        encontrados_bajo_umbral = False

        for vuelo in vuelos:
            precio = vuelo['precio_eur']
            linea = f"[{vuelo['fuente']}] {vuelo['aerolinea']} | {vuelo['origen']} -> {vuelo['destino']} | {vuelo['fecha']} {vuelo['hora_salida']} | {precio:.2f} €"
            if precio <= umbral:
                print(f"{linea}  <-- ¡Por debajo de tu umbral!")
                encontrados_bajo_umbral = True
            else:
                print(linea)

        if not encontrados_bajo_umbral:
            mas_barato = vuelos[0]   # la lista ya viene ordenada por precio
            print(f"\nNingún vuelo baja de {umbral:.2f} €. El más barato es {mas_barato['precio_eur']:.2f} € ({mas_barato['aerolinea']}, vía {mas_barato['fuente']}).")
        

def main():
    """Pide los datos al usuario, envía la consulta al servidor y muestra los resultados."""
    print("=== RASTREADOR DE VUELOS CON UMBRAL ===")
    origen = pedir_codigo("Código de origen: ")
    destino = pedir_codigo("Código de destino: ")         
    fecha = pedir_fecha()
    umbral = pedir_umbral()

    consulta = {"origen": origen, "destino": destino, "fecha": fecha}         
    print("Buscando vuelos, esto puede tardar unos segundos...")
    vuelos = consultar_servidor(consulta)
    mostrar_resultados(vuelos, umbral)


if __name__ == "__main__":
    main()           
            
        
        