import csv
import os
import time
import random
import re
from datetime import date, timedelta
from selenium import webdriver
from selenium.webdriver.common.by import By

aeropuertos = [
    "MAD", "BCN", "AGP", "PMI", "ALC", "VLC", "SVQ", "BIO", "TFN", "LPA"
]

dias_a_buscar = 30

def leer_vuelo(texto):
    lineas = texto.split("\n")

    salida = lineas[0]
    llegada = lineas[2]

    if lineas[3].startswith("+"):
        lineas.pop(3)

    aerolinea = lineas[3]
    duracion = lineas[4]
    escalas = lineas[6]

    co2 = ""
    precio = ""
    for linea in lineas:
        if "CO2e" in linea and co2 == "":
            co2 = linea
        if "€" in linea:
            precio = linea

    return [salida, llegada, aerolinea, duracion, escalas, co2, precio]

def leer_detalles(elemento):
    if "equipaje de mano" in elemento.get_attribute("innerHTML").lower():
        equipaje_mano = "no"
    else:
        equipaje_mano = "si"

    try:
        boton = elemento.find_element(By.XPATH, './/button[contains(@aria-label, "etalles")]')
        driver.execute_script("arguments[0].click();", boton)
        time.sleep(2)
    except:
        return ["", "", "", "", "", "", "", equipaje_mano]

    texto = elemento.text
    num_vuelo = ""
    avion = ""
    piernas = ""

    texto = texto.replace("\xa0", " ").replace(" ", " ")
    encontrado = re.search(r"(?<![A-Z])([A-Z]{2}|[A-Z]\d|\d[A-Z]) (\d{1,4})\b(?! ?kg)", texto)
    if encontrado:
        num_vuelo = encontrado.group(1) + " " + encontrado.group(2)
    encontrado = re.search(r"(Airbus|Boeing|ATR|Embraer|Bombardier|Canadair|De Havilland)[^\n·]*", texto)
    if encontrado:
        avion = encontrado.group(0).strip()
        if num_vuelo != "":
            avion = avion.split(num_vuelo)[0].strip()

    for linea in texto.split("\n"):
        if "piernas" in linea and "cm" in linea and piernas == "":
            piernas = linea.split("(")[-1].replace("cm)", "").strip()

    texto = texto.lower()
    wifi = "si" if "wi-fi" in texto else "no"
    enchufes = "si" if "corriente" in texto or "usb" in texto else "no"
    pantallas = "si" if "vídeo" in texto or "pantalla" in texto else "no"
    retrasos = "si" if "retrasa" in texto else "no"

    return [num_vuelo, avion, piernas, wifi, enchufes, pantallas, retrasos, equipaje_mano]

ruta_csv = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vuelos_nuevos.csv")
existia = os.path.exists(ruta_csv)
archivo = open(ruta_csv, "a", newline="", encoding="utf-8")
escritor = csv.writer(archivo)
if not existia:
    escritor.writerow(["fecha_consulta", "fecha", "origen", "destino", "salida", "llegada",
                       "aerolinea", "duracion", "escalas", "co2", "precio",
                       "num_vuelo", "avion", "piernas_cm", "wifi", "enchufes",
                       "pantallas", "suele_retrasarse", "equipaje_mano"])

hoy = date.today()
fecha_consulta = hoy.isoformat()

driver = webdriver.Chrome()
driver.get("https://www.google.com/travel/flights?hl=es&gl=ES")
time.sleep(5)
try:
    driver.find_element(By.XPATH, '//button[contains(., "Rechazar todo")]').click()
except:
    pass

for dia in range(1, dias_a_buscar + 1):
    fecha = (hoy + timedelta(days=dia)).isoformat()

    for origen in aeropuertos:
        for destino in aeropuertos:
            if origen == destino:
                continue

            url = f"https://www.google.com/travel/flights?hl=es&gl=ES&q=Flights%20from%20{origen}%20to%20{destino}%20on%20{fecha}%20oneway"
            driver.get(url)
            time.sleep(random.uniform(3, 7))

            try:
                driver.find_element(By.XPATH, '//button[contains(., "más vuelos")]').click()
                time.sleep(3)
            except:
                pass

            elementos = driver.find_elements(By.XPATH, '//ul/li')

            for elemento in elementos:
                texto = elemento.text

                if "€" not in texto:
                    continue

                try:
                    datos = leer_vuelo(texto)
                    detalles = leer_detalles(elemento)
                except:
                    continue

                fila = [fecha_consulta, fecha, origen, destino] + datos + detalles
                escritor.writerow(fila)
                archivo.flush()
                print(fila)

archivo.close()
driver.quit()
