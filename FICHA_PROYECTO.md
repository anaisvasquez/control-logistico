# Ficha del proyecto: Avenix Logística, control de despachos

**Integrante(s):** _[tu nombre / pareja]_ · C&P 3 intensivo · Proyecto final
**App:** https://control-lo-nhp4kxvegzxprhrypexezn.streamlit.app/
**Código:** https://github.com/anaisvasquezdiaz-del/control-logistico

## 1. Problema y persona usuaria
**Persona:** jefa o jefe de operaciones de una empresa de distribución.
**Problema:** no sabe qué despachos llegan tarde, con qué transportista ni por qué, y decide por intuición.
**Solución:** un panel con filtros que muestra cumplimiento, costos, evolución semanal y motivos de atraso, y un asistente de IA que resume, responde preguntas y redacta un correo al transportista con peor cumplimiento.

## 2. Datos
- `despachos.csv`: 90 despachos **ficticios** (sep–nov 2026), generados con `generar_datos.py`. No hay datos reales de ninguna empresa ni persona. (Uso la identidad visual de Avenix, un proyecto propio, pero ningún dato suyo.)
- Columnas: id, transportista, origen, destino, región, producto, peso, fechas (despacho, comprometida, entrega), costo, motivo de atraso.
- **Limpieza con Pandas** (se ve en la pestaña "Datos y calidad"):
  - se eliminó 1 fila duplicada;
  - se corrigieron 2 nombres de transportista mal escritos («rapidosur », «TRANSANDES»);
  - se imputaron 2 pesos vacíos con la mediana;
  - se convirtieron las fechas y se calcularon `dias_atraso` y `costo_por_kg`.

## 3. Uso de IA generativa
**a) Dentro de la app.** Tres modos (resumen ejecutivo, preguntar a los datos, correo al transportista). Cada prompt define rol, objetivo, contexto, restricciones y formato, y se puede ver en la app antes de enviarlo (están en `PROMPTS`, en `app.py`). A la IA solo se le envían datos agregados, nunca filas individuales. Funciona con Claude o Gemini; sin API key usa un modo básico por reglas.

**b) Para construir el código (vibe coding).** Prompts que escribí, copiados tal cual:
1. «se puede hacer algun tipo de proyecto con el de control de rrhh avenix o crear uno de control logistico ??»
2. «hagamos el de control logistico»
3. «puede quedar mejor con la tematica de avenix y su logo ?»
4. «mejoralo con las cosas que pide el proyecto final y el analisis de ia»

**Lo que corregí o decidí a mano:** _[completa con lo tuyo, por ejemplo: qué cambiaste en los filtros o colores, el problema de las dos cuentas de GitHub, qué probaste en la demo]_.

## 4. Qué verifiqué
- Que las cifras de los indicadores coinciden con el CSV (revisé un transportista a mano).
- Que la app corre de principio a fin y que los filtros vacíos no la rompen.
- Que los tres modos de IA funcionan y que, si la IA falla o no hay clave, la app cae al modo básico.
- Que el prompt enviado no incluye identificadores de despachos ni datos personales.
- Que la API key no está en el código (se lee de `st.secrets` o variables de entorno).

## 5. Qué aprendí
_[2 o 3 líneas con tus palabras: qué fue lo más difícil, qué harías distinto, qué límites tiene la IA.]_

## Límites
Los datos son simulados: las conclusiones no aplican a una empresa real. La IA puede equivocarse y toda respuesta debe contrastarse con los gráficos.
