"""Analise exploratoria agregada dos voos do Schiphol (sem dados individuais)."""

import pandas as pd

df = pd.read_csv("dados/voos.csv", sep=";")
linhas_brutas = len(df)
df = df[df["flightName"] == df["mainFlight"]].copy()
print("Linhas na API (com codeshares):", linhas_brutas)
df["programado"] = pd.to_datetime(df["scheduleDateTime"], utc=True).dt.tz_convert("Europe/Amsterdam")
df["pouso_real"] = pd.to_datetime(df["actualLandingTime"], utc=True).dt.tz_convert("Europe/Amsterdam")
df["hora"] = df["programado"].dt.hour

print("Total de voos:", len(df))

print("\nVoos por hora (Amsterdam) e direcao (A=chegada, D=partida):")
print(df.pivot_table(index="hora", columns="flightDirection", values="id", aggfunc="count", fill_value=0))

print("\nTop 10 companhias (prefixo IATA):")
print(df["prefixIATA"].value_counts().head(10))

chegadas = df[(df["flightDirection"] == "A") & df["pouso_real"].notna()].copy()
chegadas["atraso_min"] = (chegadas["pouso_real"] - chegadas["programado"]).dt.total_seconds() / 60
total = len(chegadas)
print("\nChegadas com pouso real registrado:", total)
print("Atraso mediano (min):", round(chegadas["atraso_min"].median(), 1))
print("Atraso medio (min):", round(chegadas["atraso_min"].mean(), 1))
print("Pontuais ou adiantadas (ate 15 min de atraso):", round((chegadas["atraso_min"] <= 15).mean() * 100, 1), "%")
print("Atraso acima de 30 min:", round((chegadas["atraso_min"] > 30).mean() * 100, 1), "%")

df["codigo"] = df["route_destinations"].astype(str).str.extract(r"([A-Z]{3})")[0]
print("\nTop 10 destinos (partidas):")
print(df[df["flightDirection"] == "D"]["codigo"].value_counts().head(10))
print("\nTop 10 origens (chegadas):")
print(df[df["flightDirection"] == "A"]["codigo"].value_counts().head(10))
