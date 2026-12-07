# Rastreador Automatizado de Tarifas Aéreas (ATD - UPV)

Sistema cliente-servidor en Python que consulta precios de vuelos de solo ida en **Ryanair** (API interna) y **Google Flights** (Selenium + BeautifulSoup), homogeneiza los resultados, guarda un histórico en CSV y avisa al usuario de las ofertas por debajo de su umbral de precio.

## Integrantes
- Camino De Velasco Cerdá
- Emma Guerenabarrena Román
- Carlota Gómez Martínez

## Estructura del repositorio
- `servidor.py`: servidor TCP (`127.0.0.1:5000`) que recibe la consulta en JSON, ejecuta los scrapers, limpia los datos, guarda el histórico y devuelve los vuelos ordenados por precio.
- `cliente.py`: interfaz de usuario por consola; valida origen, destino, fecha y umbral, envía la consulta al servidor por socket TCP y muestra los resultados.
- `scraper_ryanair.py`: obtención de tarifas desde la API `farfnd` de Ryanair (`requests`).
- `scraper_google.py`: extracción dinámica de vuelos en Google Flights (`selenium`, `BeautifulSoup`, `re`).
- `limpieza.py`: homogeneización de precios y horas, eliminación de duplicados y ordenación por precio.
- `historico.py`: almacenamiento de consultas en `historico_precios.csv` con marca temporal.

## Instalación
Requiere Python 3 y Google Chrome instalado. Instala las dependencias con:

```bash
pip install requests selenium beautifulsoup4
