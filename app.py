"""Avenix Logística: ¿qué despachos llegan atrasados y por qué?

Proyecto final C&P 3 intensivo. Los datos son FICTICIOS (ver generar_datos.py).
Ejecutar:  streamlit run app.py

Estructura del archivo
    0. Configuración y estilo
    1. Datos (carga y limpieza con Pandas)
    2. Filtros (controles interactivos)
    3. Funciones de IA generativa (prompts, proveedores y plan B sin IA)
    4. Interfaz (pestañas)
"""
import base64
import os
import time
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

# ============================================================ 0. CONFIGURACIÓN
BASE = Path(__file__).parent
ASSETS = BASE / "assets"
MARINO, AZUL, TEAL = "#1f3e6d", "#2b70ab", "#1d6f80"  # paleta Avenix
TRANSPORTISTAS_VALIDOS = ["RapidoSur", "TransAndes", "LogiCentro", "ExpressNorte"]

st.set_page_config(
    page_title="Avenix Logística",
    page_icon=str(ASSETS / "logo-avenix-isotipo.svg"),
    layout="wide",
)
st.logo(str(ASSETS / "logo-avenix.svg"), icon_image=str(ASSETS / "logo-avenix-isotipo.svg"))

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap');
    html, body, [class*="css"], .stMarkdown, .stButton button { font-family: 'Plus Jakarta Sans', sans-serif; }
    h1, h2, h3 { color: #1f3e6d; font-weight: 800; letter-spacing: -0.01em; }
    [data-testid="stMetric"] {
        background: #ffffff; border: 1px solid #e3e9f2; border-radius: 16px;
        padding: 14px 18px; box-shadow: 0 4px 16px rgba(20, 35, 63, 0.05);
    }
    [data-testid="stMetricLabel"] p { color: #4a566e; font-weight: 600; }
    [data-testid="stMetricValue"] { color: #1f3e6d; font-weight: 800; font-size: 1.9rem; }
    [data-testid="stMetricValue"] > div { overflow: visible; text-overflow: clip; white-space: nowrap; }
    .stButton button, .stDownloadButton button {
        background: #1f3e6d; color: #fff; border: 0; border-radius: 12px; font-weight: 700; padding: .6rem 1.2rem;
    }
    .stButton button:hover, .stDownloadButton button:hover { background: #2b70ab; color: #fff; }
    [data-testid="stSidebar"] { border-right: 1px solid #e3e9f2; }
    .aviso-ia {
        background: #fff1d6; color: #7a4b00; border-radius: 12px; padding: 10px 14px; font-size: .9rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def logo_base64(nombre: str) -> str:
    """Devuelve el logo en base64 para incrustarlo en el HTML."""
    return base64.b64encode((ASSETS / nombre).read_bytes()).decode()


def fmt_clp(valor: float) -> str:
    """Formatea un número como pesos chilenos: 1234567 -> $1.234.567."""
    return "$" + f"{valor:,.0f}".replace(",", ".")


# ================================================================== 1. DATOS
@st.cache_data
def cargar_datos() -> tuple[pd.DataFrame, dict]:
    """Lee despachos.csv, lo limpia con Pandas y devuelve (datos, informe de limpieza)."""
    crudo = pd.read_csv(BASE / "despachos.csv")
    informe = {"filas_originales": len(crudo)}

    # 1) Duplicados
    df = crudo.drop_duplicates(subset="id_despacho").copy()
    informe["duplicados_eliminados"] = len(crudo) - len(df)

    # 2) Nombres de transportista inconsistentes ("rapidosur ", "TRANSANDES")
    antes = df["transportista"].copy()
    mapa = {t.lower(): t for t in TRANSPORTISTAS_VALIDOS}
    limpio = df["transportista"].str.strip().str.lower().map(mapa)
    df["transportista"] = limpio.fillna(df["transportista"].str.strip())
    informe["nombres_corregidos"] = int((df["transportista"] != antes).sum())

    # 3) Pesos vacíos: se imputan con la mediana (y se cuenta cuántos)
    informe["pesos_imputados"] = int(df["peso_kg"].isna().sum())
    df["peso_kg"] = df["peso_kg"].fillna(df["peso_kg"].median())

    # 4) Fechas como fechas
    for col in ["fecha_despacho", "fecha_comprometida", "fecha_entrega"]:
        df[col] = pd.to_datetime(df[col])

    # 5) Columnas calculadas
    df["dias_atraso"] = (df["fecha_entrega"] - df["fecha_comprometida"]).dt.days
    df["motivo_atraso"] = df["motivo_atraso"].fillna("")
    df["costo_por_kg"] = (df["costo_clp"] / df["peso_kg"]).round(0)

    informe["filas_finales"] = len(df)
    return df, informe


df, informe_limpieza = cargar_datos()

# ================================================================ 2. FILTROS
st.sidebar.header("Filtros")
transportistas = st.sidebar.multiselect(
    "Transportista", sorted(df["transportista"].unique()), default=sorted(df["transportista"].unique())
)
destinos = st.sidebar.multiselect("Destino", sorted(df["destino"].unique()), default=sorted(df["destino"].unique()))
productos = st.sidebar.multiselect(
    "Producto", sorted(df["producto"].unique()), default=sorted(df["producto"].unique())
)
tolerancia = st.sidebar.slider(
    "Tolerancia de atraso (días)", 0, 5, 0,
    help="Un despacho cuenta como 'atrasado' solo si supera esta tolerancia.",
)
f_min, f_max = df["fecha_despacho"].min().date(), df["fecha_despacho"].max().date()
rango = st.sidebar.date_input("Fecha de despacho", (f_min, f_max), min_value=f_min, max_value=f_max)

filtrado = df[df["transportista"].isin(transportistas) & df["destino"].isin(destinos) & df["producto"].isin(productos)]
if isinstance(rango, tuple) and len(rango) == 2:
    filtrado = filtrado[
        (filtrado["fecha_despacho"].dt.date >= rango[0]) & (filtrado["fecha_despacho"].dt.date <= rango[1])
    ]
filtrado = filtrado.assign(atrasado=filtrado["dias_atraso"] > tolerancia)


# ============================================================== 3. IA GENERATIVA
# Prompts documentados: cada uno define ROL, OBJETIVO, CONTEXTO, RESTRICCIONES y FORMATO.
PROMPTS = {
    "Resumen ejecutivo": (
        "ROL: eres analista de logística de una empresa de distribución en Chile.\n"
        "OBJETIVO: explicar a la jefa de operaciones qué está fallando en los despachos y qué hacer.\n"
        "CONTEXTO (datos agregados y ficticios, tolerancia de atraso = {tolerancia} días):\n{contexto}\n"
        "RESTRICCIONES: usa solo los datos entregados; no inventes cifras; si la muestra es pequeña, dilo; "
        "no menciones personas.\n"
        "FORMATO: en español, máximo 160 palabras, con 3 hallazgos, 2 acciones concretas y 1 advertencia "
        "sobre los límites de los datos, todo en viñetas."
    ),
    "Preguntar a los datos": (
        "ROL: eres analista de datos de logística.\n"
        "OBJETIVO: responder la pregunta de la usuaria usando únicamente los datos entregados.\n"
        "CONTEXTO (datos agregados y ficticios, tolerancia de atraso = {tolerancia} días):\n{contexto}\n"
        "PREGUNTA: {pregunta}\n"
        "RESTRICCIONES: si los datos no permiten responder, dilo claramente; cita las cifras que usas; "
        "no inventes información.\n"
        "FORMATO: en español, máximo 120 palabras."
    ),
    "Correo al transportista": (
        "ROL: eres coordinador de logística y escribes con tono profesional y cordial.\n"
        "OBJETIVO: redactar un correo al transportista {peor} por sus atrasos recientes.\n"
        "CONTEXTO (datos agregados y ficticios, tolerancia de atraso = {tolerancia} días):\n{contexto}\n"
        "RESTRICCIONES: menciona solo cifras de los datos; propone una reunión de revisión; no amenaces; "
        "no inventes nombres ni contratos.\n"
        "FORMATO: asunto en una línea y cuerpo de máximo 120 palabras, en español."
    ),
}


def contexto_datos(d: pd.DataFrame) -> str:
    """Resume los datos filtrados en texto. Solo se envían AGREGADOS, nunca filas individuales."""
    por_t = d.groupby("transportista").agg(
        despachos=("id_despacho", "count"),
        pct_atrasados=("atrasado", lambda s: round(100 * s.mean(), 1)),
        costo_prom_clp=("costo_clp", lambda s: int(s.mean())),
    )
    por_d = d.groupby("destino")["atrasado"].mean().mul(100).round(1).sort_values(ascending=False).head(3)
    motivos = d.loc[d["atrasado"], "motivo_atraso"].value_counts().to_dict()
    return (
        f"- Total de despachos: {len(d)}; atrasados: {int(d['atrasado'].sum())}.\n"
        f"- Por transportista:\n{por_t.to_string()}\n"
        f"- Destinos con más atrasos (% atrasados): {por_d.to_dict()}\n"
        f"- Motivos de atraso (cantidad): {motivos}"
    )


def peor_transportista(d: pd.DataFrame) -> str:
    """Transportista con mayor porcentaje de despachos atrasados."""
    return d.groupby("transportista")["atrasado"].mean().sort_values(ascending=False).index[0]


def construir_prompt(modo: str, d: pd.DataFrame, pregunta: str = "") -> str:
    """Rellena la plantilla del modo elegido con los datos filtrados."""
    return PROMPTS[modo].format(
        tolerancia=tolerancia, contexto=contexto_datos(d), pregunta=pregunta, peor=peor_transportista(d)
    )


def obtener_secreto(nombre: str) -> str | None:
    """Lee una clave desde st.secrets o variables de entorno (nunca desde el código)."""
    try:
        valor = st.secrets.get(nombre)
    except Exception:  # noqa: BLE001  (no hay archivo secrets.toml)
        valor = None
    return valor or os.environ.get(nombre)


def proveedor_ia() -> str | None:
    """Devuelve 'Claude', 'Gemini' o None según la clave disponible."""
    if obtener_secreto("ANTHROPIC_API_KEY"):
        return "Claude"
    if obtener_secreto("GEMINI_API_KEY"):
        return "Gemini"
    return None


def llamar_ia(prompt: str, proveedor: str) -> str:
    """Envía el prompt al proveedor elegido y devuelve el texto de la respuesta."""
    if proveedor == "Claude":
        import anthropic  # import local: la app corre aunque no esté instalado

        cliente = anthropic.Anthropic(api_key=obtener_secreto("ANTHROPIC_API_KEY"))
        r = cliente.messages.create(
            model="claude-haiku-5-5", max_tokens=700, messages=[{"role": "user", "content": prompt}]
        )
        return r.content[0].text
    # Gemini (REST, sin SDK adicional)
    # Si un modelo está saturado (503/429), se reintenta y se prueba el siguiente.
    ultimo_error = ""
    for modelo in ("gemini-flash-lite-latest", "gemini-flash-latest"):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent"
        for intento in range(2):
            try:
                r = requests.post(
                    url,
                    headers={"x-goog-api-key": obtener_secreto("GEMINI_API_KEY")},
                    json={"contents": [{"parts": [{"text": prompt}]}]},
                    timeout=20,
                )
            except (requests.Timeout, requests.ConnectionError):
                ultimo_error = f"Gemini ({modelo}) no respondió a tiempo"
                break  # pasa al siguiente modelo
            if r.ok:
                partes = r.json()["candidates"][0]["content"]["parts"]
                # Gemini puede repartir la respuesta en varias partes: se unen todas.
                texto = "".join(p.get("text", "") for p in partes if not p.get("thought")).strip()
                if texto:
                    return texto
                ultimo_error = f"Gemini ({modelo}) devolvió una respuesta vacía"
                break
            try:
                detalle = r.json().get("error", {}).get("message", "")
            except ValueError:
                detalle = ""
            ultimo_error = f"Gemini ({modelo}) respondió {r.status_code}: {detalle[:150]}"
            if r.status_code not in (429, 500, 503):
                raise RuntimeError(ultimo_error)  # clave inválida, modelo inexistente, etc.
            time.sleep(2)
    raise RuntimeError(ultimo_error)


def respuesta_sin_ia(modo: str, d: pd.DataFrame, pregunta: str = "") -> str:
    """Plan B: respuestas por reglas simples cuando no hay API key."""
    por_t = d.groupby("transportista")["atrasado"].mean().sort_values(ascending=False)
    peor, mejor = por_t.index[0], por_t.index[-1]
    motivos = d.loc[d["atrasado"], "motivo_atraso"].value_counts()
    top_motivo = motivos.index[0] if len(motivos) else "sin atrasos"
    if modo == "Resumen ejecutivo":
        return (
            f"- Peor cumplimiento: **{peor}** ({por_t.iloc[0]:.0%} atrasados).\n"
            f"- Mejor cumplimiento: **{mejor}** ({por_t.iloc[-1]:.0%} atrasados).\n"
            f"- Motivo de atraso más frecuente: **{top_motivo}**.\n"
            f"- Acción 1: revisar el contrato con {peor}.\n"
            f"- Acción 2: atacar primero el motivo «{top_motivo}».\n"
            f"- Advertencia: son datos ficticios y la muestra es pequeña."
        )
    if modo == "Correo al transportista":
        return (
            f"**Asunto:** Revisión de cumplimiento de entregas\n\n"
            f"Estimado equipo de {peor}: en el período analizado el {por_t.iloc[0]:.0%} de sus despachos "
            f"llegó con atraso, el motivo más frecuente fue «{top_motivo}». Nos gustaría coordinar una "
            f"reunión breve para revisar el caso y acordar mejoras. Quedamos atentos. Saludos cordiales."
        )
    return (
        "El modo **Preguntar a los datos** necesita una API key de IA. Mientras tanto, esta es la "
        f"tabla base: {peor} tiene el mayor % de atrasos ({por_t.iloc[0]:.0%}) y el motivo principal "
        f"es «{top_motivo}»."
    )


# ================================================================ 4. INTERFAZ
st.markdown(
    f"""
    <div style="background: linear-gradient(120deg, {MARINO} 0%, {AZUL} 60%, {TEAL} 100%);
                border-radius: 20px; padding: 28px 32px; margin-bottom: 18px;
                display: flex; align-items: center; justify-content: space-between; gap: 24px;">
        <div>
            <div style="color:#7fd3e2; font-weight:700; letter-spacing:.08em; font-size:.8rem;">AVENIX · LOGÍSTICA</div>
            <div style="color:#fff; font-weight:800; font-size:2rem; line-height:1.15; margin:4px 0;">Control de despachos</div>
            <div style="color:#e3edf7; font-size:.95rem;">¿Qué despachos llegan atrasados y por qué? · Datos ficticios con fines educativos</div>
        </div>
        <img src="data:image/svg+xml;base64,{logo_base64('logo-avenix-blanco.svg')}" style="height:64px;">
    </div>
    """,
    unsafe_allow_html=True,
)

if filtrado.empty:
    st.warning("No hay despachos con estos filtros. Prueba ampliando la selección.")
    st.stop()

tab_resumen, tab_detalle, tab_ia, tab_datos, tab_acerca = st.tabs(
    ["📊 Resumen", "🚚 Transportistas y rutas", "🤖 Análisis con IA", "🧹 Datos y calidad", "ℹ️ Acerca de"]
)

# ---------------------------------------------------------------- Resumen
with tab_resumen:
    total = len(filtrado)
    atrasados = int(filtrado["atrasado"].sum())
    atraso_prom = filtrado.loc[filtrado["atrasado"], "dias_atraso"].mean()

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Despachos", total)
    c2.metric("Cumplimiento", f"{100 * (1 - atrasados / total):.0f}%")
    c3.metric("Atrasados", atrasados)
    c4.metric("Atraso promedio", f"{0 if pd.isna(atraso_prom) else atraso_prom:.1f} días")
    c5.metric("Costo total", fmt_clp(filtrado["costo_clp"].sum()))

    izq, der = st.columns(2)
    with izq:
        st.subheader("Cumplimiento por transportista (%)")
        cump = (
            filtrado.groupby("transportista")["atrasado"].apply(lambda s: 100 * (1 - s.mean())).round(1)
            .rename("cumplimiento (%)")
        )
        st.bar_chart(cump, color=AZUL, x_label="Transportista", y_label="Despachos a tiempo (%)")
    with der:
        st.subheader("Motivos de atraso")
        motivos = filtrado.loc[filtrado["atrasado"] & (filtrado["motivo_atraso"] != ""), "motivo_atraso"]
        if motivos.empty:
            st.info("No hay atrasos con estos filtros.")
        else:
            st.bar_chart(
                motivos.value_counts().rename("despachos atrasados"), color=MARINO,
                x_label="Motivo", y_label="Despachos atrasados",
            )

    st.subheader("Evolución semanal: % de despachos atrasados")
    semanal = (
        filtrado.assign(semana=filtrado["fecha_comprometida"].dt.to_period("W").dt.start_time)
        .groupby("semana")["atrasado"].mean().mul(100).round(1).rename("% atrasados")
    )
    st.line_chart(semanal, color=TEAL, x_label="Semana (fecha comprometida)", y_label="Despachos atrasados (%)")

# --------------------------------------------------- Transportistas y rutas
with tab_detalle:
    st.subheader("Ranking de transportistas")
    ranking = (
        filtrado.groupby("transportista")
        .agg(
            despachos=("id_despacho", "count"),
            pct_atrasados=("atrasado", lambda s: round(100 * s.mean(), 1)),
            atraso_prom_dias=("dias_atraso", lambda s: round(s[s > 0].mean(), 1) if (s > 0).any() else 0.0),
            costo_prom_clp=("costo_clp", lambda s: int(s.mean())),
            costo_por_kg=("costo_por_kg", lambda s: round(s.mean())),
        )
        .sort_values("pct_atrasados", ascending=False)
        .rename(columns={
            "despachos": "Despachos", "pct_atrasados": "% atrasados", "atraso_prom_dias": "Atraso prom. (días)",
            "costo_prom_clp": "Costo prom. (CLP)", "costo_por_kg": "Costo por kg (CLP)",
        })
    )
    st.dataframe(ranking, width="stretch")

    izq, der = st.columns(2)
    with izq:
        st.subheader("Costo promedio por destino (CLP)")
        st.bar_chart(
            filtrado.groupby("destino")["costo_clp"].mean().round(0).rename("costo promedio (CLP)"),
            color=TEAL, x_label="Destino", y_label="Costo promedio (CLP)",
        )
    with der:
        st.subheader("Peso vs. costo")
        st.scatter_chart(
            filtrado, x="peso_kg", y="costo_clp", color="transportista",
            x_label="Peso (kg)", y_label="Costo (CLP)",
        )

    st.subheader("Despachos atrasados")
    cols = ["id_despacho", "transportista", "destino", "fecha_comprometida", "fecha_entrega",
            "dias_atraso", "motivo_atraso", "costo_clp"]
    detalle = filtrado.loc[filtrado["atrasado"], cols].sort_values("dias_atraso", ascending=False)
    st.dataframe(detalle, width="stretch")
    st.download_button(
        "Descargar atrasados (CSV)", detalle.to_csv(index=False).encode("utf-8-sig"),  # utf-8-sig: Excel muestra bien las tildes
        file_name="despachos_atrasados.csv", mime="text/csv",
    )

# ------------------------------------------------------------ Análisis con IA
with tab_ia:
    st.subheader("Análisis con IA generativa")
    proveedor = proveedor_ia()
    if proveedor:
        st.success(f"IA conectada: {proveedor}")
    else:
        st.info("No hay API key configurada: la app responde en **modo básico** (reglas simples, sin IA).")

    modo = st.radio("¿Qué necesitas?", list(PROMPTS), horizontal=True)
    pregunta = ""
    if modo == "Preguntar a los datos":
        pregunta = st.text_input("Tu pregunta", placeholder="¿Qué destino tiene más atrasos y por qué?")

    prompt = construir_prompt(modo, filtrado, pregunta)
    with st.expander("Ver el prompt que se envía (solo datos agregados, sin filas individuales)"):
        st.code(prompt, language="text")

    if st.button("Generar"):
        if modo == "Preguntar a los datos" and not pregunta.strip():
            st.warning("Escribe una pregunta primero.")
        else:
            with st.spinner("Analizando..."):
                try:
                    if proveedor:
                        st.session_state["respuesta_ia"] = (llamar_ia(prompt, proveedor), proveedor)
                    else:
                        st.session_state["respuesta_ia"] = (respuesta_sin_ia(modo, filtrado, pregunta), "básico")
                except Exception as e:  # noqa: BLE001
                    st.error(f"No se pudo usar la IA ({type(e).__name__}: {str(e)[:250]}). Mostrando modo básico.")
                    st.session_state["respuesta_ia"] = (respuesta_sin_ia(modo, filtrado, pregunta), "básico")

    if "respuesta_ia" in st.session_state:
        texto, origen = st.session_state["respuesta_ia"]
        st.markdown(texto)
        st.markdown(
            f'<div class="aviso-ia">Generado en modo <b>{origen}</b>. La IA puede equivocarse: '
            "verifica las cifras con los gráficos antes de tomar decisiones.</div>",
            unsafe_allow_html=True,
        )

# ------------------------------------------------------------ Datos y calidad
with tab_datos:
    st.subheader("De dónde salen los datos")
    st.write(
        "El archivo `despachos.csv` contiene despachos **ficticios** (septiembre a noviembre de 2026), "
        "generados con `generar_datos.py` e imitando una operación desde una bodega en Santiago. "
        "No hay datos reales de personas ni de empresas."
    )
    st.subheader("Limpieza con Pandas")
    a, b, c, d_ = st.columns(4)
    a.metric("Filas originales", informe_limpieza["filas_originales"])
    b.metric("Duplicados eliminados", informe_limpieza["duplicados_eliminados"])
    c.metric("Nombres corregidos", informe_limpieza["nombres_corregidos"])
    d_.metric("Pesos imputados", informe_limpieza["pesos_imputados"])
    st.caption(
        "Se eliminaron filas repetidas, se unificaron nombres como «rapidosur » y «TRANSANDES», "
        "se rellenaron pesos vacíos con la mediana y se calculó `dias_atraso` y `costo_por_kg`."
    )
    with st.expander("Ver datos limpios"):
        st.dataframe(df, width="stretch")

# -------------------------------------------------------------- Acerca de
with tab_acerca:
    st.subheader("Problema y persona usuaria")
    st.write(
        "**Persona:** jefa o jefe de operaciones de una empresa de distribución. "
        "**Problema:** no sabe qué despachos llegan tarde, con qué transportista ni por qué, "
        "y decide por intuición. **Solución:** un panel que muestra cumplimiento, costos y motivos, "
        "con filtros, y un asistente de IA que resume y propone acciones."
    )
    st.subheader("Uso responsable")
    st.markdown(
        "- Los datos son ficticios; las conclusiones **no** aplican a una empresa real.\n"
        "- A la IA solo se le envían **datos agregados**, nunca filas individuales ni datos personales.\n"
        "- La clave de la API vive en `st.secrets` o en variables de entorno, nunca en el código.\n"
        "- La IA puede equivocarse: toda respuesta debe contrastarse con los gráficos.\n"
        "- El modo básico permite usar la app sin enviar nada a servicios externos."
    )
