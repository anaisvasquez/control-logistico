# Ficha del proyecto: Control logístico

**Integrante(s):** _[tu nombre / pareja]_ · C&P 3 intensivo · Proyecto final

## 1. Problema y persona usuaria
Una jefa o jefe de logística no sabe qué despachos llegan tarde, con qué transportista ni por qué, y decide con intuición. La app muestra el cumplimiento por transportista, los motivos de atraso y el costo por destino, y permite ajustar una tolerancia de atraso.

## 2. Datos
- `despachos.csv`: 90 despachos **ficticios** (sep–nov 2026) generados con `generar_datos.py`. No hay datos reales de ninguna empresa ni persona.
- Columnas: id, transportista, destino, región, producto, peso, fechas (despacho, comprometida, entrega), costo, motivo de atraso.
- Limpieza con Pandas: eliminé una fila duplicada, unifiqué nombres de transportistas mal escritos, rellené 2 pesos vacíos con la mediana y convertí las fechas. Calculé `dias_atraso`.

## 3. Uso de IA generativa
- La app llama a un modelo (Claude) con un resumen de los datos filtrados y devuelve hallazgos y recomendaciones. Si no hay API key, usa un análisis básico sin IA.
- También usé IA para construir el código (vibe coding). Prompts usados (copiados tal cual):
  1. _[Pega aquí tu prompt 1, por ejemplo: el que pedía generar los datos ficticios]_
  2. _[Prompt 2: el de la app Streamlit]_
  3. _[Prompt 3: el del análisis con IA]_
- Lo que corregí a mano: _[ej.: cambié el nombre de columnas, ajusté el slider, arreglé un error de fechas]_.

## 4. Qué verifiqué
- Que las cifras de las métricas coinciden con el CSV (revisé un transportista a mano).
- Que la app corre de principio a fin y que no muestra la API key ni datos personales.
- Que los filtros vacíos no rompen la app.

## 5. Qué aprendí
_[2 o 3 líneas con tus palabras: qué fue lo más difícil, qué harías distinto, qué límites tiene la IA.]_

## Límites
Los datos son simulados: las conclusiones no aplican a una empresa real. El análisis con IA es una ayuda y debe revisarse.
