# Flight.AI

Predicción del precio de vuelos. Cada carpeta corresponde a una entrega.
Ejecuta cada script desde dentro de su propia carpeta (las rutas son relativas).

## Entrega 2 - Dataset

| Orden | Script | Lee | Genera |
|---|---|---|---|
| 1 | `CodigoScrapeoVuelos.py` | — | `vuelos_nuevos.csv` |
| 2 | `CodigoFestivos.py` | — | `festivos_aeropuertos.csv` |
| 3 | `CodigoMerge.py` | `vuelos.csv`, `vuelos_nuevos.csv`, `festivos_aeropuertos.csv` | `vuelos_festivos.csv` |
| 4 | `CodigoCalidadTransformacion.py` | `vuelos_nuevos.csv`, `festivos_aeropuertos.csv` | `vuelos_limpio.csv` |
| 5 | `CodigoGrafica.py` | `vuelos_limpio.csv` | `grafica_precio.png` |

`vuelos.csv` es el primer scrapeo (datos originales).

## Entrega 3 - EDA

`EDA_FlightAI.ipynb` lee `vuelos_festivos.csv` (copia del de la Entrega 2) y genera:

- `vuelos_eda.csv`: dataset limpio y legible (sin one-hot).
- `vuelos_preparado.csv`: dataset final para los modelos (con one-hot).
- `figuras/`: gráficas usadas en el informe.
