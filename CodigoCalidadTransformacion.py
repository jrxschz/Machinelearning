import pandas as pd

df = pd.read_csv("vuelos_nuevos.csv", on_bad_lines="skip")
festivos = pd.read_csv("festivos_aeropuertos.csv", encoding="utf-8-sig")

print("duplicados:", df.duplicated().sum())
df = df.drop_duplicates()

df["precio_eur"] = df["precio"].str.replace(r"\D", "", regex=True).astype(int)
h = df["duracion"].str.extract(r"(\d+) h")[0].astype(float).fillna(0)
m = df["duracion"].str.extract(r"(\d+) min")[0].astype(float).fillna(0)
df["duracion_min"] = h * 60 + m
df["co2_kg"] = df["co2"].str.extract(r"(\d+)")[0].astype(float)
df["hora_salida"] = df["salida"].str.split(":").str[0].astype(int)
df["llega_dia_siguiente"] = df["llegada"].str.contains("+", regex=False).astype(int)
df["fecha"] = pd.to_datetime(df["fecha"])
df["fecha_consulta"] = pd.to_datetime(df["fecha_consulta"])
df["dias_antelacion"] = (df["fecha"] - df["fecha_consulta"]).dt.days

df = df[(df["precio_eur"] > 0) & (df["duracion_min"] >= 20) & (df["dias_antelacion"] >= 0) & (df["origen"] != df["destino"])]

for c in ["wifi", "enchufes", "pantallas", "equipaje_mano"]:
    df[c] = df[c].map({"si": 1, "no": 0})
df["num_escalas"] = df["escalas"].replace("Directo", "0").str[0].astype(int)
df["aerolinea_limpia"] = df["aerolinea"].str.split("Operado por").str[0].str.split(",").str[0]
df["aerolinea_limpia"] = df["aerolinea_limpia"].str.replace(r"([a-z])([A-Z]).*", r"\1", regex=True).str.strip()
df = df.drop(columns=["suele_retrasarse", "precio", "co2"])

df["ruta"] = df["origen"] + "-" + df["destino"]
df["percentil_precio"] = (df.groupby("ruta")["precio_eur"].rank(pct=True) * 100).round(1)
df["categoria_precio"] = pd.cut(df["percentil_precio"], [0, 25, 75, 100], labels=["bajo", "normal", "alto"], include_lowest=True)

festivos["fecha"] = pd.to_datetime(festivos["fecha"])
cols = ["es_festivo", "es_puente", "finde_largo", "dias_hasta_festivo"]
df = df.merge(festivos[["fecha", "dia_semana", "es_fin_de_semana"]].drop_duplicates("fecha"), on="fecha", how="left")
for lado in ["origen", "destino"]:
    f = festivos[["fecha", "aeropuerto"] + cols]
    f.columns = ["fecha", lado] + [lado + "_" + c for c in cols]
    df = df.merge(f, on=["fecha", lado], how="left")

df.to_csv("vuelos_limpio.csv", index=False, encoding="utf-8-sig")

df2 = pd.read_csv("vuelos_limpio.csv")
print(df2.shape)
print(df2.duplicated().sum())
print(df2.isna().sum())
