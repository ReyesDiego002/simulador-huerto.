# Simulador del sistema de monitoreo de un huerto comunitario
import random, time, csv, os
from datetime import datetime
import pandas as pd
import matplotlib
matplotlib.use("Agg")   # para que guarde la grafica en imagen
import matplotlib.pyplot as plt

# ---------- Tarjeta USB simulada ----------
class TarjetaUSB:
    def __init__(self, puerto="COM3"):
        self.puerto = puerto
        self.conectada = False
        self.temp = 29.0
        self.hum_amb = 70.0
        self.hum_suelo = 45.0

    def conectar(self):
        print("Buscando tarjeta en", self.puerto, "...")
        time.sleep(1)
        self.conectada = True
        print("Tarjeta conectada :)")

    def leer_linea(self):
        # a veces se "desconecta" para simular fallas del cable
        if random.random() < 0.05:
            return "T:0,HA:0,HS:0,EST:Desconectado"
        self.temp += random.uniform(-0.5, 0.5)
        self.hum_amb += random.uniform(-1, 1)
        self.hum_suelo -= random.uniform(0, 0.6)   # el suelo se va secando
        if self.hum_suelo < 30:
            self.hum_suelo = 60   # alguien rego el huerto
        self.temp = max(15, min(40, self.temp))
        self.hum_amb = max(30, min(100, self.hum_amb))
        return f"T:{self.temp:.1f},HA:{self.hum_amb:.0f},HS:{self.hum_suelo:.0f},EST:Conectado"

# ---------- Leer y mostrar ----------
def interpretar(linea):
    datos = {}
    for parte in linea.split(","):
        clave, valor = parte.split(":")
        datos[clave] = valor
    return datos

def mostrar(d):
    print("-----------------------------")
    print("Temperatura ambiental:", d["T"], "°C")
    print("Humedad ambiental:   ", d["HA"], "%")
    print("Humedad del suelo:   ", d["HS"], "%")
    print("Estado del dispositivo:", d["EST"])
    if d["EST"] == "Conectado" and int(d["HS"]) < 35:
        print("Aviso: el suelo esta seco, hay que regar")

# ---------- Monitoreo y guardado ----------
tarjeta = TarjetaUSB()
tarjeta.conectar()

archivo = "huerto_datos.csv"
nuevo = not os.path.exists(archivo)

with open(archivo, "a", newline="") as f:
    w = csv.writer(f)
    if nuevo:
        w.writerow(["fecha_hora", "temperatura", "humedad_amb", "humedad_suelo", "estado"])
    for i in range(20):
        d = interpretar(tarjeta.leer_linea())
        mostrar(d)
        w.writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    d["T"], d["HA"], d["HS"], d["EST"]])
        time.sleep(1)

print("\nDatos guardados en", archivo)

# ---------- Analisis ----------
df = pd.read_csv(archivo)
ok = df[df["estado"] == "Conectado"].reset_index(drop=True)
print("\nResumen:")
print(ok[["temperatura", "humedad_amb", "humedad_suelo"]].describe().round(1))
print("\nVeces desconectado:", len(df) - len(ok))

fig, ax = plt.subplots(3, 1, figsize=(8, 8), sharex=True)
ax[0].plot(ok["temperatura"], color="red");     ax[0].set_ylabel("Temp °C")
ax[1].plot(ok["humedad_amb"], color="blue");    ax[1].set_ylabel("Hum. amb %")
ax[2].plot(ok["humedad_suelo"], color="green"); ax[2].set_ylabel("Hum. suelo %")
ax[2].set_xlabel("Lectura")
fig.suptitle("Monitoreo del huerto comunitario")
plt.savefig("grafica_huerto.png")
print("Grafica guardada en grafica_huerto.png")