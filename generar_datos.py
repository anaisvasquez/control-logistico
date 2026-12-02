"""Genera despachos.csv con datos FICTICIOS de despachos logísticos.

Ejecutar una vez:  python generar_datos.py
"""
import random
from datetime import date, timedelta

import pandas as pd

random.seed(42)

# transportista: (probabilidad de atraso, atraso máximo en días, factor de costo)
TRANSPORTISTAS = {
    "RapidoSur": (0.15, 2, 1.00),
    "TransAndes": (0.30, 4, 0.90),
    "LogiCentro": (0.45, 6, 0.85),
    "ExpressNorte": (0.20, 3, 1.15),
}
# destino: (región, días de tránsito, costo base por kg en CLP)
DESTINOS = {
    "Santiago": ("RM", 1, 180),
    "Valparaíso": ("Valparaíso", 2, 220),
    "Concepción": ("Biobío", 3, 300),
    "Temuco": ("Araucanía", 4, 350),
    "Antofagasta": ("Antofagasta", 5, 450),
    "Puerto Montt": ("Los Lagos", 5, 480),
}
PRODUCTOS = ["Electrónica", "Ropa", "Alimentos secos", "Repuestos", "Muebles"]
MOTIVOS = ["Tráfico", "Clima", "Falla del vehículo", "Dirección incorrecta", "Falta de stock"]

filas = []
inicio = date(2026, 9, 1)
for i in range(1, 91):
    transp = random.choice(list(TRANSPORTISTAS))
    p_atraso, max_atraso, f_costo = TRANSPORTISTAS[transp]
    destino = random.choice(list(DESTINOS))
    region, transito, costo_kg = DESTINOS[destino]
    peso = round(random.uniform(20, 800), 1)
    despacho = inicio + timedelta(days=random.randint(0, 85))
    comprometida = despacho + timedelta(days=transito)

    atraso = random.randint(1, max_atraso) if random.random() < p_atraso else 0
    # algunas entregas llegan un día antes
    if atraso == 0 and random.random() < 0.15:
        atraso = -1
    real = comprometida + timedelta(days=atraso)
    motivo = random.choice(MOTIVOS) if atraso > 0 else ""
    costo = int(peso * costo_kg * f_costo * random.uniform(0.9, 1.1))

    filas.append(
        {
            "id_despacho": f"D-{i:03d}",
            "transportista": transp,
            "origen": "Bodega Santiago",
            "destino": destino,
            "region": region,
            "producto": random.choice(PRODUCTOS),
            "peso_kg": peso,
            "fecha_despacho": despacho.isoformat(),
            "fecha_comprometida": comprometida.isoformat(),
            "fecha_entrega": real.isoformat(),
            "costo_clp": costo,
            "motivo_atraso": motivo,
        }
    )

df = pd.DataFrame(filas)

# Un poco de "suciedad" para que la limpieza con Pandas tenga sentido
df.loc[[7, 33], "transportista"] = ["rapidosur ", "TRANSANDES"]
df.loc[[15, 60], "peso_kg"] = float("nan")
df = pd.concat([df, df.iloc[[20]]], ignore_index=True)  # una fila duplicada

df.to_csv("despachos.csv", index=False, encoding="utf-8")
print(f"despachos.csv generado: {len(df)} filas")
