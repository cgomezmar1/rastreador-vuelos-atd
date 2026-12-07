# -*- coding: utf-8 -*-
"""
Created on Thu Dec  3 10:09:06 2026

@author: Camino
"""

import json
import socket

from historico import guardar_historico
from limpieza import limpiar_vuelos
from scraper_google import buscar_google
from scraper_ryanair import buscar_ryanair


HOST = "127.0.0.1"
PORT = 5000


def recibir_linea(conexion):
    """Lee bytes de un socket TCP hasta detectar el delimitador '\\n'.

    Recibe: conexion (socket.socket) del cliente conectado.
    Devuelve: str con el mensaje completo decodificado en UTF-8 y sin espacios laterales.
    """
    datos = b""
    while not datos.endswith(b"\n"):
        trozo = conexion.recv(1024)
        if not trozo:
            break
        datos += trozo
    return datos.decode("utf-8").strip()


def procesar_consulta(origen, destino, fecha):
    """Consulta las fuentes de vuelos, limpia los resultados y guarda el histórico.

    Recibe: origen (str), destino (str) y fecha (str en formato AAAA-MM-DD).
    Devuelve: list[dict] con los vuelos homogeneizados y ordenados por precio.
    """
    try:
        vuelos_ryanair = buscar_ryanair(origen, destino, fecha)
    except Exception as e:
        print(f"Error inesperado en Ryanair: {e}")
        vuelos_ryanair = []

    try:
        vuelos_google = buscar_google(origen, destino, fecha)
    except Exception as e:
        print(f"Error inesperado en Google Flights: {e}")
        vuelos_google = []

    vuelos_brutos = vuelos_ryanair + vuelos_google
    vuelos_limpios = limpiar_vuelos(vuelos_brutos)

    if vuelos_limpios:
        try:
            guardar_historico(vuelos_limpios)
        except Exception as e:
            print(f"Aviso: no se pudo guardar el histórico ({e})")
    return vuelos_limpios


def main():
    """Inicia el servidor TCP en HOST:PORT y atiende peticiones de clientes en bucle.

    Recibe: nada.
    Devuelve: nada (permanece en escucha activa hasta detener el proceso).
    """
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind((HOST, PORT))
    servidor.listen()
    print(f"Servidor escuchando en {HOST}:{PORT}...")

    try:
        while True:
            conexion, direccion = servidor.accept()
            conexion.settimeout(60)
            print(f"Cliente conectado desde {direccion}")
            try:
                linea = recibir_linea(conexion)
                if not linea:
                    raise ValueError("El cliente se desconectó sin enviar datos.")

                consulta = json.loads(linea)
                origen = consulta["origen"]
                destino = consulta["destino"]
                fecha = consulta["fecha"]

                vuelos = procesar_consulta(origen, destino, fecha)

                respuesta = (json.dumps(vuelos) + "\n").encode("utf-8")
                conexion.sendall(respuesta)
            except Exception as e:
                print(f"Error atendiendo al cliente: {e}")
                try:
                    conexion.sendall((json.dumps([]) + "\n").encode("utf-8"))
                except OSError:
                    pass
            finally:
                conexion.close()
    finally:
        servidor.close()


if __name__ == "__main__":
    main()

        
    
    
            
