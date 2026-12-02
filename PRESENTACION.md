# Guion de presentación (5 minutos) · Viernes 11 de diciembre, 18:00

Antes de empezar: abre la app, deja los filtros por defecto y entra a la pestaña "Resumen". Ten abierta la ficha por si preguntan.

## 1. Problema (1 min)
- «Una jefa de operaciones de una distribuidora no sabe qué despachos llegan tarde, con quién ni por qué. Decide por intuición.»
- «Armé un panel con datos ficticios de 90 despachos, con la identidad visual de Avenix.»

## 2. Demo (3 min)
1. **Resumen:** «De 90 despachos, el 72 % llegó a tiempo. 25 llegaron atrasados, con 3,1 días de atraso en promedio.»
2. **Filtros:** sube la **tolerancia** a 2 días y muestra cómo cambian los números. Filtra por **transportista**.
3. **Gráficos:** el cumplimiento por transportista (LogiCentro es el peor) y los motivos de atraso (falla del vehículo es el principal).
4. **Transportistas y rutas:** ranking, costo por destino y la tabla de atrasados con el botón de descarga.
5. **Datos y calidad:** «Limpié el CSV con Pandas: 1 duplicado, 2 nombres corregidos, 2 pesos imputados.»
6. **Análisis con IA:**
   - abre «Ver el prompt que se envía» y muestra rol, objetivo, restricciones y formato;
   - genera el **Resumen ejecutivo** y luego el **Correo al transportista**;
   - si no hay API key: «Está en modo básico, sin enviar nada fuera; con una clave usa Claude o Gemini».

## 3. Aprendizajes (1 min)
- Lo que más me costó: _[tu experiencia]_.
- Cómo usé la IA: para generar la base del código, y yo revisé, probé y corregí.
- Límites: datos ficticios, muestra pequeña, y la IA puede equivocarse, por eso enseño el prompt y aviso que hay que verificar.

## Si algo falla en vivo
- La app tarda en cargar («in the oven»): espera 30 segundos. Si sigue, *Manage app → ⋮ → Reboot app*.
- Plan B: ten 3 capturas y el video de 3 a 5 minutos, por si no hay internet.

## Preguntas probables
- *¿Por qué datos ficticios?* Por privacidad y para poder compartir la app.
- *¿Qué hace la IA con tus datos?* Solo recibe agregados (totales y porcentajes), nunca filas individuales.
- *¿Qué mejorarías?* Conectar datos reales con permiso, alertas automáticas y predecir qué despachos se atrasarán.
