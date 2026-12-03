# -*- coding: utf-8 -*-
"""
Created on Thu Nov 12 11:13:16 2026

@author: gomar
"""

from selenium import webdriver
from selenium.webdriver.common.by import By #proporciona localizadores para encontrar elementos en el navegador simulado por Selenium
from selenium.webdriver.support.ui import WebDriverWait #intruye al navegador para que espere un tiempo maximo, ahce que el script sea muy rapido si la web carga enseguida pero que no falle si la ocnexion va muy lenta
from selenium.webdriver.support import expected_conditions as EC #catalogo de reglas que debe vigilar el cronometro
from selenium.common.exceptions import TimeoutException 
from bs4 import BeautifulSoup
from urllib.parse import quote
from selenium.webdriver.chrome.options import Options
import re

def buscar_google(origen, destino, fecha):
    print(" 1. Iniciando navegador Chrome...")
    opciones = Options()
    opciones.add_argument("--disable-blink-features=AutomationControlled")
    opciones.add_experimental_option("excludeSwitches", ["enable-automation"])
    opciones.add_experimental_option("useAutomationExtension", False)
    #inicializar el navegador y maximizar la pantalla
    driver = webdriver.Chrome(options=opciones)
    driver.maximize_window()
    
    try:
        consulta = f"One way flights {origen} to {destino} on {fecha}"
        url_busqueda = "https://www.google.com/travel/flights?q=" + quote(consulta)
        driver.get(url_busqueda)
    
        print(" 2. Esperando y gestionando el pop up de cookies") 
        try:
            wait = WebDriverWait(driver, 5)
            boton_cookies = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[.//span[text()='Aceptar todo']]"))) #espera hasta que un boton no solo sea visible, sino que su animacion haya terminado y ya admita clics sin dar error
            boton_cookies.click()
            print("Cookies aceptadas")
        except TimeoutException:
            print("No saltaron las cookies o no se encontro el boton")
            
        print(" 3. Esperando a carguen los resultados dinamicos")
        #Tiempo para que el Javascript traiga los datos
        try:
            WebDriverWait(driver, 30).until(EC.presence_of_element_located((By.XPATH, "//span[contains(@aria-label, 'euros')]")))
        except TimeoutException:
            print(" --> Error: Los resultados no cargaron a timepo.")
            return[]
        
        print(" 4. Volcando el HTML renderizado a BeautifulSoup")
        #Extraemos el codigo fuente ya procesado por el navegador
        html_renderizado = driver.page_source
        
    finally:
        driver.quit() #cerrar el navegador
        
    #usar beautifulsoup para analizar el html completo
    soup = BeautifulSoup(html_renderizado, "html.parser")
    vuelos_encontrados = []
        
    #buscamos cualquier etiqueta
    elementos_html = soup.find_all(True)
        
    for elemento in elementos_html:
        texto_tarjeta = elemento.get("aria-label")
            
        #Filtramos logicamente: si el texto existe y contiene las palabras clave de un vuelo
        if texto_tarjeta and "euros" in texto_tarjeta and "Sale de" in texto_tarjeta:
            m_precio = re.search(r"A partir de ([\d.]+) euros", texto_tarjeta)
            m_hora = re.search(r"Sale de .+? a las (\d{1,2}:\d{2})", texto_tarjeta)
            m_aerolinea = re.search(r"Vuelo .+? de ([^.]+)\.", texto_tarjeta)

            vuelo = {
                "fuente": "Google Flights",
                "aerolinea": m_aerolinea.group(1).strip() if m_aerolinea else None,
                "origen": origen,
                "destino": destino,
                "fecha": fecha,
                "hora_salida": m_hora.group(1) if m_hora else None,
                "precio_eur": m_precio.group(1) if m_precio else None,
                "info_bruta": texto_tarjeta
                }
            if vuelo not in vuelos_encontrados:
                vuelos_encontrados.append(vuelo)
    print(f" --> Se han extraido  {len(vuelos_encontrados)} tarjetas de vuelos únicas.")
        
    return vuelos_encontrados
    #imprimimos las 3 primeras para comprobar que ha funcionado

if __name__ == "__main__":
    resultados = buscar_google("MAD", "BCN", "2026-11-26")
    for v in resultados[:3]:
        print(v)
    


        
