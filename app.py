"""Control logístico: ¿qué despachos llegan atrasados y por qué?

Proyecto final C&P 3 intensivo. Datos FICTICIOS (ver generar_datos.py).
Ejecutar:  streamlit run app.py
"""
import base64
from pathlib import Path

import pandas as pd
import streamlit as st

BASE = Path(__file__).parent
ASSETS = BASE / "assets"

# Paleta de la marca Avenix
MARINO, AZUL, TEAL = "#1f3e6d", "#2b70ab", "#1d6f80"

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
    /* Tarjetas de indicadores */
    [data-testid="stMetric"] {
        background: #ffffff; border: 1px solid #e3e9f2; border-radius: 16px;
        padding: 14px 18px; box-shadow: 0 4px 16px rgba(20, 35, 63, 0.05);
    }
    [data-testid="stMetricLabel"] p { color: #4a566e; font-weight: 600; }
    [data-testid="stMetricValue"] { color: #1f3e6d; font-weight: 800; }
    /* Botón principal */
    .stButton button { background: #1f3e6d; color: #fff; border: 0; border-radius: 12px; font-weight: 700; padding: .6rem 1.2rem; }
    .stButton button:hover { background: #2b70ab; color: #fff; }
    [data-testid="stSidebar"] { border-right: 1px solid #e3e9f2; }
    </style>
    """,
    unsafe_allow_html=True,
)


def logo_base64(nombre: str) -> str:
    """Devuelve el logo en base64 para poder incrustarlo en el HTML."""
    return base64.b64encode((ASSETS / nombre).read_bytes()).decode()


# ---------------------------------------------------------------- 1. DATOS
@st.cache_data
def cargar_datos() -> pd.DataFrame:
    """Lee el CSV y lo limpia con Pandas."""
    df = pd.read_csv(Path(__file__).parent / "despachos.csv")

    # Limpieza: duplicados, textos inconsistentes, nulos y fechas
    df = df.drop_duplicates(subset="id_despacho")
    df["transportista"] = df["transportista"].str.strip()
    mapa = {t.lower(): t for t in ["RapidoSur", "TransAndes", "LogiCentro", "ExpressNorte"]}
    df["transportista"] = df["transportista"].str.lower().map(mapa).fillna(df["transportista"])
    df["peso_kg"] = df["peso_kg"].fillna(df["peso_kg"].median())
    for col in ["fecha_despacho", "fecha_comprometida", "fecha_entrega"]:
        df[col] = pd.to_datetime(df[col])

    # Columnas nuevas
    df["dias_atraso"] = (df["fecha_entrega"] - df["fecha_comprometida"]).dt.days
    df["motivo_atraso"] = df["motivo_atraso"].fillna("")
    df["mes"] = df["fecha_despacho"].dt.to_period("M").astype(str)
    return df


df = cargar_datos()

# ------------------------------------------------------------ 2. CONTROLES
st.sidebar.header("Filtros")
transportistas = st.sidebar.multiselect(
    "Transportista", sorted(df["transportista"].unique()), default=sorted(df["transportista"].unique())
)
destinos = st.sidebar.multiselect(
    "Destino", sorted(df["destino"].unique()), default=sorted(df["destino"].unique())
)
tolerancia = st.sidebar.slider(
    "Tolerancia de atraso (días)", 0, 5, 0,
    help="Un despacho cuenta como 'atrasado' solo si supera esta tolerancia.",
)
f_min, f_max = df["fecha_despacho"].min().date(), df["fecha_despacho"].max().date()
rango = st.sidebar.date_input("Fecha de despacho", (f_min, f_max), min_value=f_min, max_value=f_max)

filtrado = df[df["transportista"].isin(transportistas) & df["destino"].isin(destinos)]
if isinstance(rango, tuple) and len(rango) == 2:
    filtrado = filtrado[
        (filtrado["fecha_despacho"].dt.date >= rango[0]) & (filtrado["fecha_despacho"].dt.date <= rango[1])
    ]
filtrado = filtrado.assign(atrasado=filtrado["dias_atraso"] > tolerancia)

# --------------------------------------------------------------- 3. PÁGINA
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

total = len(filtrado)
atrasados = int(filtrado["atrasado"].sum())
cumplimiento = 100 * (1 - atrasados / total)
atraso_prom = filtrado.loc[filtrado["atrasado"], "dias_atraso"].mean()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Despachos", total)
c2.metric("Cumplimiento", f"{cumplimiento:.0f}%")
c3.metric("Atrasados", atrasados)
c4.metric("Atraso promedio", f"{0 if pd.isna(atraso_prom) else atraso_prom:.1f} días")

izq, der = st.columns(2)
with izq:
    st.subheader("Cumplimiento por transportista (%)")
    cump = (
        filtrado.groupby("transportista")["atrasado"].apply(lambda s: 100 * (1 - s.mean())).round(1)
    )
    st.bar_chart(cump, color=AZUL)
with der:
    st.subheader("Motivos de atraso")
    motivos = filtrado.loc[filtrado["atrasado"] & (filtrado["motivo_atraso"] != ""), "motivo_atraso"]
    if motivos.empty:
        st.info("No hay atrasos con estos filtros.")
    else:
        st.bar_chart(motivos.value_counts(), color=MARINO)

st.subheader("Costo promedio por destino (CLP)")
st.bar_chart(filtrado.groupby("destino")["costo_clp"].mean().round(0), color=TEAL)

with st.expander("Ver detalle de despachos atrasados"):
    cols = ["id_despacho", "transportista", "destino", "fecha_comprometida", "fecha_entrega",
            "dias_atraso", "motivo_atraso", "costo_clp"]
    st.dataframe(filtrado.loc[filtrado["atrasado"], cols].sort_values("dias_atraso", ascending=False),
                 width="stretch")

# ------------------------------------------------------- 4. IA GENERATIVA
st.divider()
st.subheader("🤖 Análisis con IA")


def resumen_datos(d: pd.DataFrame) -> str:
    """Convierte los datos filtrados en un texto corto para el prompt."""
    por_transp = d.groupby("transportista").agg(
        despachos=("id_despacho", "count"), atrasados=("atrasado", "sum"), costo_prom=("costo_clp", "mean")
    ).round(0)
    motivos_txt = d.loc[d["atrasado"], "motivo_atraso"].value_counts().to_dict()
    return (
        f"Despachos: {len(d)}. Atrasados (tolerancia {tolerancia} días): {int(d['atrasado'].sum())}.\n"
        f"Por transportista:\n{por_transp.to_string()}\nMotivos de atraso: {motivos_txt}"
    )


def analisis_local(d: pd.DataFrame) -> str:
    """Plan B sin IA: reglas simples, para que la app funcione sin API key."""
    por_t = d.groupby("transportista")["atrasado"].mean().sort_values(ascending=False)
    peor, mejor = por_t.index[0], por_t.index[-1]
    motivo = d.loc[d["atrasado"], "motivo_atraso"].value_counts()
    top_motivo = motivo.index[0] if len(motivo) else "sin atrasos"
    return (
        f"**Hallazgos (modo sin IA)**\n- Peor cumplimiento: **{peor}** ({por_t.iloc[0]:.0%} atrasados).\n"
        f"- Mejor cumplimiento: **{mejor}** ({por_t.iloc[-1]:.0%} atrasados).\n"
        f"- Motivo de atraso más frecuente: **{top_motivo}**.\n\n"
        f"**Recomendación:** revisar el contrato con {peor} y atacar primero el motivo «{top_motivo}»."
    )


def analisis_ia(d: pd.DataFrame) -> str:
    """Llama a un modelo de Claude. Requiere ANTHROPIC_API_KEY en st.secrets."""
    import anthropic  # import local: la app corre aunque no esté instalado

    cliente = anthropic.Anthropic(api_key=st.secrets["ANTHROPIC_API_KEY"])
    prompt = (
        "Eres analista de logística. Con los datos de abajo entrega: "
        "1) tres hallazgos, 2) dos acciones concretas para reducir atrasos, "
        "3) una advertencia sobre los límites de estos datos. "
        "Máximo 150 palabras, en español, formato de viñetas.\n\n" + resumen_datos(d)
    )
    r = cliente.messages.create(
        model="claude-haiku-5-5", max_tokens=600, messages=[{"role": "user", "content": prompt}]
    )
    return r.content[0].text


if st.button("Generar análisis y recomendaciones"):
    with st.spinner("Analizando..."):
        try:
            if "ANTHROPIC_API_KEY" in st.secrets:
                st.markdown(analisis_ia(filtrado))
            else:
                st.info("No hay API key configurada: mostrando análisis básico sin IA.")
                st.markdown(analisis_local(filtrado))
        except Exception as e:  # noqa: BLE001
            st.error(f"No se pudo usar la IA ({type(e).__name__}). Mostrando análisis básico.")
            st.markdown(analisis_local(filtrado))
