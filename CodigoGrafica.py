import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("vuelos_limpio.csv")

antelacion = df.groupby("dias_antelacion")["precio_eur"].median()
escalas = df.groupby("num_escalas")["precio_eur"].median()

fig, ax = plt.subplots(1, 2, figsize=(9, 3.3))
ax[0].bar(antelacion.index.astype(str), antelacion.values)
ax[0].set_xlabel("Días de antelación")
ax[0].set_ylabel("Precio mediano (€)")
ax[1].bar(["Directo", "1 escala", "2 escalas"], escalas.values)
ax[1].set_xlabel("Número de escalas")
plt.tight_layout()
plt.savefig("grafica_precio.png", dpi=200)
plt.show()
