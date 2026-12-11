# Ficha del proyecto: Avenix Logística, control de despachos

**Integrante(s):** Anaís Vásquez · C&P 3 intensivo · Proyecto final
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

**Prompts de la app, copiados tal cual** (cada uno tiene ROL, OBJETIVO, CONTEXTO, RESTRICCIONES y FORMATO; `{...}` se rellena con los datos filtrados):
1. **Resumen ejecutivo:** «ROL: eres analista de logística de una empresa de distribución en Chile. OBJETIVO: explicar a la jefa de operaciones qué está fallando en los despachos y qué hacer. CONTEXTO (datos agregados y ficticios, tolerancia de atraso = {tolerancia} días): {contexto}. RESTRICCIONES: usa solo los datos entregados; no inventes cifras; si la muestra es pequeña, dilo; no menciones personas. FORMATO: en español, máximo 160 palabras, con 3 hallazgos, 2 acciones concretas y 1 advertencia sobre los límites de los datos, todo en viñetas.»
2. **Preguntar a los datos:** «ROL: eres analista de datos de logística. OBJETIVO: responder la pregunta de la usuaria usando únicamente los datos entregados. CONTEXTO (datos agregados y ficticios, tolerancia de atraso = {tolerancia} días): {contexto}. PREGUNTA: {pregunta}. RESTRICCIONES: si los datos no permiten responder, dilo claramente; cita las cifras que usas; no inventes información. FORMATO: en español, máximo 120 palabras.»
3. **Correo al transportista:** «ROL: eres coordinador de logística y escribes con tono profesional y cordial. OBJETIVO: redactar un correo al transportista {peor} por sus atrasos recientes. CONTEXTO (datos agregados y ficticios, tolerancia de atraso = {tolerancia} días): {contexto}. RESTRICCIONES: menciona solo cifras de los datos; propone una reunión de revisión; no amenaces; no inventes nombres ni contratos. FORMATO: asunto en una línea y cuerpo de máximo 120 palabras, en español.»

**b) Para construir el código (vibe coding).** Mensajes que escribí a la IA, copiados tal cual:
1. «se puede hacer algun tipo de proyecto con el de control de rrhh avenix o crear uno de control logistico ??»
2. «hagamos el de control logistico»
3. «puede quedar mejor con la tematica de avenix y su logo ?»
4. «mejoralo con las cosas que pide el proyecto final y el analisis de ia»

**Lo que corregí o decidí a mano:**
- Elegí el problema (control de despachos) y que los datos fueran ficticios, para poder compartir la app sin exponer datos reales.
- Pedí darle la identidad visual de Avenix (logo, colores y tipografía), porque quería que se viera como un producto propio.
- Al publicar, Streamlit no me dejaba usar el repositorio porque estaba en otra cuenta de GitHub. Lo resolví haciendo un fork en la cuenta que usa Streamlit y sincronizándolo cada vez que cambio el código.
- La IA (Gemini) fallaba a veces con error 503 por alta demanda de Google. Decidí que la app reintentara, usara un modelo de respaldo y, si igual falla, mostrara el modo básico en vez de romperse.
- Probé yo misma los filtros, los tres modos de IA y los casos límite (filtros vacíos, pregunta vacía) antes de entregar.

## 4. Qué verifiqué
- Que las cifras de los indicadores coinciden con el CSV (revisé un transportista a mano).
- Que la app corre de principio a fin y que los filtros vacíos no la rompen.
- Que los tres modos de IA funcionan y que, si la IA falla o no hay clave, la app cae al modo básico.
- Que el prompt enviado no incluye identificadores de despachos ni datos personales.
- Que la API key no está en el código (se lee de `st.secrets` o variables de entorno).
- Que la IA real (Gemini) responde en la app publicada: el resumen ejecutivo salió con datos coherentes con los gráficos (25 de 90 atrasados, LogiCentro con 56 % de atrasos, «Falla del vehículo» como motivo principal).

## 5. Qué aprendí
- Lo más difícil no fue programar la app sino publicarla: permisos entre cuentas de GitHub, secretos y una API externa que a veces falla. Aprendí que una app que depende de un servicio externo necesita un plan B.
- La IA ayuda mucho a avanzar rápido, pero hay que revisar sus resultados: cada cifra del resumen la contrasté con los gráficos.
- Aprendí a no pegar claves en el código ni en chats: la clave va en `st.secrets`, y si se expone hay que cambiarla.
- Lo haría distinto: empezaría antes por la publicación y dejaría mejor documentadas las decisiones que tomé a mano.

## Límites
Los datos son simulados: las conclusiones no aplican a una empresa real. La IA puede equivocarse y toda respuesta debe contrastarse con los gráficos.
