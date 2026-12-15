# =============================================================
# "La tarjeta se apaga antes". Proyecto Final ADM-3083
# Caso B, Banco. Grupo 1: Sofía Auz, Adriana Folleco, Alexis Cruz
# Correr con:  streamlit run proyecto_grupo1_app.py
# =============================================================

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

st.set_page_config(
    page_title="La tarjeta se apaga antes",
    layout="wide",
)

# -------------------------------------------------------------
# 1. Paleta propia (la misma en toda la app)
# -------------------------------------------------------------
ROJO = "#C8102E"        # el hallazgo: quien cancela, lo que importa
ROJO_SUAVE = "#E8A2AC"
ARENA = "#D8C8A8"       # la referencia: quien sigue, el resto
ARENA_CLARA = "#EFE7D6"
GRIS = "#9A9A9A"        # sin dato / contexto
GRIS_CLARO = "#E4E4E4"
TINTA = "#1E1E1E"       # texto principal
TINTA_2 = "#5A5A5A"     # texto secundario
FUENTE = "Barlow, 'Barlow', Arial, sans-serif"

COLOR_ESTADO = {"Canceló": ROJO, "Sigue": ARENA}
ROJO_PORTADA = "#E8203F"  # un rojo un poco más vivo para que resalte sobre el fondo oscuro
ARENA_OSCURA = "#8A7650"  # arena para texto (la arena clara no se lee sobre blanco)


def rgba(hex_color, alfa):
    """'#C8102E' + 0.3 -> 'rgba(200,16,46,0.3)' (para rellenos suaves)."""
    h = hex_color.lstrip("#")
    return f"rgba({int(h[0:2], 16)},{int(h[2:4], 16)},{int(h[4:6], 16)},{alfa})"


# Template propio de Plotly: todos los gráficos heredan la misma tipografía,
# colores, ejes casi invisibles y hover en español. Así se ven como una sola familia.
pio.templates["banco_editorial"] = go.layout.Template(
    layout=dict(
        font=dict(family=FUENTE, size=14, color=TINTA),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        colorway=[ROJO, ARENA, GRIS, ROJO_SUAVE, TINTA_2],
        separators=".,",
        bargap=0.38,
        showlegend=False,
        hovermode="closest",
        hoverlabel=dict(bgcolor="#FFFFFF", bordercolor=GRIS_CLARO, align="left",
                        font=dict(family=FUENTE, size=13, color=TINTA)),
        xaxis=dict(showgrid=False, zeroline=False, showline=False, ticks="", automargin=True,
                   tickfont=dict(size=13, color=TINTA_2), title=dict(font=dict(size=12, color=TINTA_2))),
        yaxis=dict(showgrid=False, zeroline=False, showline=False, ticks="", automargin=True,
                   tickfont=dict(size=13, color=TINTA_2), title=dict(font=dict(size=12, color=TINTA_2))),
        annotationdefaults=dict(font=dict(family=FUENTE, size=13, color=TINTA_2), arrowcolor=TINTA_2,
                                arrowwidth=1, arrowhead=0),
    )
)
# Esquinas suaves en las barras (Plotly 5.19 o más nuevo; si es más viejo, se ignora)
try:
    pio.templates["banco_editorial"].layout.barcornerradius = 3
except ValueError:
    pass
pio.templates.default = "banco_editorial"

# -------------------------------------------------------------
# 2. Estilo de la página (CSS propio)
# -------------------------------------------------------------
st.markdown(
    f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600;700;800&family=Barlow+Condensed:wght@600;700;800&display=swap');

html, body, .stApp :where(*:not([data-testid="stIconMaterial"]):not([class*="material"]):not(code):not(pre)) {{
    font-family: {FUENTE} !important;
}}
.stApp {{ background: #FFFFFF; color: {TINTA}; }}
.block-container {{ padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1400px; }}

/* Portada: franja oscura como la apertura de un especial de datos */
.portada {{ background: {TINTA}; color: #FFFFFF; padding: 30px 38px 26px 38px; margin: 0 0 14px 0;
    border-top: 8px solid {ROJO}; display: flex; gap: 44px; align-items: stretch; flex-wrap: wrap; }}
.portada .izq {{ flex: 2.4; min-width: 420px; }}
.portada .der {{ flex: 1; min-width: 260px; border-left: 1px solid #3A3A3A; padding-left: 34px; }}
.portada .antetitulo {{ font-family: 'Barlow Condensed', {FUENTE} !important; font-weight: 700;
    letter-spacing: .16em; text-transform: uppercase; color: #FFFFFF; font-size: .9rem; }}
.portada .antetitulo .caso {{ background: {ROJO}; color: #FFFFFF; padding: 3px 9px 2px 9px; margin-right: 12px; }}
.portada h1 {{ font-family: 'Barlow Condensed', {FUENTE} !important; font-weight: 800; font-size: 3.9rem;
    line-height: .98; color: #FFFFFF; margin: 12px 0 14px 0; padding: 0; letter-spacing: -.01em; }}
.portada h1 span {{ color: {ROJO_PORTADA}; }}
.portada .bajada {{ font-size: 1.15rem; color: #D6D6D6; max-width: 860px; line-height: 1.5; }}
.portada .bajada b {{ color: #FFFFFF; }}
.credito > div:first-child {{ flex: 1 1 360px; }}
.credito {{ display: flex; gap: 40px; flex-wrap: wrap; border-top: 1px solid #3A3A3A;
    margin-top: 20px; padding-top: 12px; }}
.credito .por {{ font-family: 'Barlow Condensed', {FUENTE} !important; font-weight: 700; font-size: .8rem;
    letter-spacing: .16em; text-transform: uppercase; color: {ROJO_PORTADA}; margin-right: 8px; }}
.credito .nombres {{ font-family: 'Barlow Condensed', {FUENTE} !important; font-weight: 700; font-size: 1.12rem;
    letter-spacing: .05em; text-transform: uppercase; color: #FFFFFF; }}
.credito .curso {{ font-size: .84rem; color: #A8A8A8; margin-top: 3px; line-height: 1.35; }}
/* Gráfico de unidades de la portada: 100 cuadritos, uno por cada 100 clientes */
.unidades .et {{ font-family: 'Barlow Condensed', {FUENTE} !important; font-weight: 700; letter-spacing: .16em;
    text-transform: uppercase; color: #A8A8A8; font-size: .8rem; }}
.unidades .cifra {{ font-family: 'Barlow Condensed', {FUENTE} !important; font-weight: 800; font-size: 4.6rem;
    line-height: .9; color: #FFFFFF; margin: 8px 0 4px 0; }}
.unidades .cifra span {{ color: {ROJO_PORTADA}; font-size: 6rem; }}
.unidades .cifra small {{ display: block; font-size: 1.7rem; font-weight: 700; margin-top: 6px; }}
.unidades .rejilla {{ display: grid; grid-template-columns: repeat(10, 1fr); gap: 4px; max-width: 220px; margin: 14px 0 10px 0; }}
.unidades .rejilla i {{ display: block; aspect-ratio: 1 / 1; background: #3A3A3A; }}
.unidades .rejilla i.r {{ background: {ROJO_PORTADA}; }}
.unidades .txt {{ font-size: .92rem; color: #D6D6D6; line-height: 1.4; max-width: 260px; }}

/* Métricas: sin recuadro, con una regla gruesa arriba como en una tabla de resultados */
[data-testid="stMetric"] {{ background: #FFFFFF; padding: 10px 2px 4px 2px; border-top: 3px solid {TINTA}; }}
[data-testid="stMetricLabel"] p {{ font-family: 'Barlow Condensed', {FUENTE} !important; text-transform: uppercase;
    letter-spacing: .08em; font-size: .85rem !important; color: {TINTA_2}; font-weight: 700; }}
[data-testid="stMetricValue"] {{ font-family: 'Barlow Condensed', {FUENTE} !important; font-weight: 800;
    font-size: 2.9rem !important; color: {TINTA}; line-height: 1.05; }}
[data-testid="stVerticalBlockBorderWrapper"] {{ border-radius: 4px; }}

/* Pestañas como índice de capítulos */
.stTabs [data-baseweb="tab-list"] {{ gap: 10px; border-bottom: 1px solid {GRIS_CLARO}; }}
.stTabs [data-baseweb="tab"] {{ flex: 1; justify-content: flex-start; font-family: 'Barlow Condensed', {FUENTE} !important;
    font-weight: 700; padding: 12px 4px 10px 4px; background: #FFFFFF; border-radius: 0;
    border-top: 5px solid {GRIS_CLARO}; color: {GRIS}; }}
.stTabs [data-baseweb="tab"] p {{ font-family: 'Barlow Condensed', {FUENTE} !important; font-size: 1.3rem !important;
    font-weight: 700; letter-spacing: .02em; }}
.stTabs [data-baseweb="tab"]:hover {{ color: {TINTA}; border-top-color: {ARENA}; }}
.stTabs [aria-selected="true"] {{ border-top-color: {ROJO} !important; color: {TINTA} !important; }}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {{ display: none; }}

/* Apertura de capítulo: número grande, pregunta y entrada */
.apertura {{ display: flex; gap: 26px; align-items: flex-end; margin: 26px 0 8px 0;
    padding-bottom: 14px; border-bottom: 3px solid {TINTA}; }}
.apertura .num {{ font-family: 'Barlow Condensed', {FUENTE} !important; font-weight: 800; font-size: 7.5rem;
    line-height: .78; color: {ROJO}; letter-spacing: -.03em; }}
.apertura .kicker {{ font-family: 'Barlow Condensed', {FUENTE} !important; font-weight: 700; letter-spacing: .16em;
    text-transform: uppercase; color: {ROJO}; font-size: .92rem; }}
.apertura .preg {{ font-family: 'Barlow Condensed', {FUENTE} !important; font-weight: 800; font-size: 2.7rem;
    line-height: 1.02; color: {TINTA}; margin-top: 4px; }}
.seccion {{ font-family: 'Barlow Condensed', {FUENTE} !important; font-weight: 800; font-size: 2rem; color: {TINTA};
    border-top: 3px solid {TINTA}; padding-top: 10px; margin: 30px 0 6px 0; line-height: 1.05; }}
.seccion small {{ display: block; font-size: .92rem; letter-spacing: .16em; text-transform: uppercase;
    color: {ROJO}; font-weight: 700; margin-bottom: 4px; }}
.entrada {{ font-size: 1.14rem; line-height: 1.6; color: #2E2E2E; max-width: 980px; margin: 12px 0 18px 0; }}
.entrada b {{ color: {TINTA}; }}

/* Hallazgo con cifra destacada a la izquierda */
.hallazgo {{ display: flex; gap: 26px; align-items: center; border-top: 1px solid {TINTA};
    border-bottom: 1px solid {TINTA}; padding: 16px 4px; margin: 8px 0 18px 0; }}
.hallazgo .h-cifra {{ flex: 0 0 210px; border-right: 4px solid {ROJO}; padding-right: 20px; }}
.hallazgo .h-num {{ font-family: 'Barlow Condensed', {FUENTE} !important; font-weight: 800; font-size: 3.6rem;
    line-height: .9; color: {ROJO}; }}
.hallazgo .h-et {{ font-size: .86rem; color: {TINTA_2}; line-height: 1.3; margin-top: 6px; }}
.hallazgo .h-txt {{ font-size: 1.08rem; line-height: 1.55; color: {TINTA}; }}
.hallazgo .h-txt b {{ color: {TINTA}; }}
.hallazgo .h-txt .marca {{ background: {ARENA_CLARA}; padding: 0 3px; }}
.nota {{ font-size: .85rem; color: {TINTA_2}; line-height: 1.4; }}

/* Panel "Los dos extremos": sin caja, como una ficha de marcador */
.extremos {{ display: flex; gap: 0; margin: 4px 0 10px 0; }}
.extremos div {{ flex: 1; padding: 0; }}
.extremos > div {{ border-top: 3px solid {TINTA}; padding: 10px 0 16px 0; }}
.extremos .alto {{ border-top-color: {ROJO}; }}
.extremos .bajo {{ border-top-color: {ARENA}; margin-top: 10px; }}
.extremos .et {{ font-family: 'Barlow Condensed', {FUENTE} !important; text-transform: uppercase;
    letter-spacing: .14em; font-size: .8rem; color: {TINTA_2}; font-weight: 700; }}
.extremos .gr {{ font-size: 1.1rem; font-weight: 700; color: {TINTA}; margin-top: 4px; }}
.extremos .va {{ font-family: 'Barlow Condensed', {FUENTE} !important; font-size: 3.4rem; font-weight: 800; line-height: 1; margin-top: 4px; }}
.extremos .alto .va {{ color: {ROJO}; }}
.extremos .bajo .va {{ color: {ARENA_OSCURA}; }}

/* Recomendaciones */
.reco {{ border-top: 3px solid {TINTA}; padding: 12px 2px 4px 2px; height: 100%; }}
.reco .num {{ font-family: 'Barlow Condensed', {FUENTE} !important; font-size: 2.6rem; font-weight: 800;
    color: {ROJO}; line-height: 1; }}
.reco .tit {{ font-weight: 700; font-size: 1.08rem; margin: 6px 0 4px 0; }}
.reco .txt {{ font-size: .98rem; line-height: 1.45; color: {TINTA}; }}

/* Módulo de gráfico como en un medio: etiqueta numerada, título-conclusión, bajada y fuente */
.graf-kicker {{ font-family: 'Barlow Condensed', {FUENTE} !important; font-weight: 700; font-size: .82rem;
    letter-spacing: .16em; text-transform: uppercase; color: {TINTA_2}; margin-top: 22px;
    border-top: 1px solid {TINTA}; padding-top: 8px; }}
.graf-kicker .tipo {{ color: {ROJO}; border-left: 1px solid {GRIS}; margin-left: 10px; padding-left: 10px; }}
.graf-kicker i {{ display: inline-block; width: 10px; height: 10px; background: {ROJO}; margin-right: 8px; }}
.graf-tit {{ font-family: 'Barlow Condensed', {FUENTE} !important; font-weight: 800; font-size: 1.6rem;
    line-height: 1.1; color: {TINTA}; margin-top: 6px; }}
.graf-sub {{ font-size: .95rem; color: {TINTA_2}; margin: 4px 0 0 0; line-height: 1.4; }}
.graf-fuente {{ font-size: .76rem; color: {GRIS}; border-top: 1px solid {GRIS_CLARO}; padding-top: 6px;
    margin: -6px 0 10px 0; line-height: 1.35; }}
.graf-fuente b {{ font-family: 'Barlow Condensed', {FUENTE} !important; letter-spacing: .1em; text-transform: uppercase;
    color: {TINTA_2}; font-weight: 700; margin-right: 4px; }}
.filtros-activos {{ font-size: .9rem; color: {TINTA_2}; margin: 0 0 12px 0; }}
.filtros-activos b {{ color: {TINTA}; }}

/* Barra lateral */
[data-testid="stSidebar"] {{ background: #FAF7F1; border-right: 1px solid {GRIS_CLARO}; }}
[data-testid="stSidebar"] h2 {{ font-family: 'Barlow Condensed', {FUENTE} !important; font-weight: 800; }}
.sb-tit {{ font-family: 'Barlow Condensed', {FUENTE} !important; font-weight: 800; font-size: 1.9rem; color: {TINTA};
    border-top: 6px solid {ROJO}; padding-top: 8px; line-height: 1; }}
.sb-sub {{ font-size: .9rem; color: {TINTA_2}; margin: 6px 0 14px 0; line-height: 1.4; }}
[data-testid="stSidebar"] label p {{ font-family: 'Barlow Condensed', {FUENTE} !important; font-weight: 700;
    text-transform: uppercase; letter-spacing: .08em; font-size: .85rem !important; color: {TINTA}; }}
#MainMenu, footer {{ visibility: hidden; }}
</style>
""",
    unsafe_allow_html=True,
)


# -------------------------------------------------------------
# 3. Funciones de apoyo
# -------------------------------------------------------------
def pct(x, dec=1):
    """Fracción -> texto en porcentaje (0.161 -> '16.1%')."""
    v = round(x * 100, dec)
    return f"{int(v)}%" if dec == 0 else f"{v}%"


def pp(x, dec=1):
    """Diferencia de fracciones en puntos porcentuales."""
    v = round(x * 100, dec)
    return f"{int(v)} pp" if dec == 0 else f"{v} pp"


def mil(x):
    return f"{int(round(x)):,}"


def estilo(fig, alto=420, titulo=None, subtitulo=None):
    """Aplica el estilo de la casa: fondo blanco, sin cuadrícula, bordes ni leyenda.
    El título no va dentro de Plotly (no hace saltos de línea y se corta): se guarda
    en meta y mostrar() lo escribe arriba del gráfico como texto de la página."""
    m = fig.layout.margin  # respeta el espacio que pidió linea_ref
    fig.update_layout(
        template="banco_editorial",
        height=alto,
        title_text="",
        showlegend=False,
        margin=dict(l=12, r=max(28, m.r or 0), t=max(30, m.t or 0), b=48),
        meta={"titulo": titulo or "", "subtitulo": subtitulo or ""},
    )
    fig.update_xaxes(showgrid=False, zeroline=False, showline=False, ticks="", automargin=True)
    fig.update_yaxes(showgrid=False, zeroline=False, showline=False, ticks="", automargin=True)
    return fig


def linea_ref(fig, valor, texto, eje="y", color=TINTA):
    """Línea punteada de referencia con su etiqueta afuera, a la derecha (no tapa las barras)."""
    # layer="below": la línea pasa por detrás de las barras y solo se ve en los espacios
    if eje == "y":
        fig.add_hline(y=valor, line_dash="dot", line_color=color, line_width=1, layer="below")
        fig.add_annotation(x=1, xref="paper", xanchor="left", y=valor, yref="y", yanchor="middle",
                           text=texto, showarrow=False, xshift=8, align="left",
                           font=dict(size=12, color=color, family=FUENTE))
        fig.update_layout(margin=dict(r=110))
    else:
        fig.add_vline(x=valor, line_dash="dot", line_color=color, line_width=1, layer="below")
        fig.add_annotation(x=valor, xref="x", xanchor="center", y=1, yref="paper", yanchor="bottom",
                           text=texto, showarrow=False, yshift=6,
                           font=dict(size=12, color=color, family=FUENTE))
        fig.update_layout(margin=dict(t=40))
    return fig


def _version_st():
    partes = st.__version__.split(".")
    try:
        return int(partes[0]), int(partes[1])
    except (ValueError, IndexError):
        return 1, 0


VERSION_ST = _version_st()


def tipo_grafico(fig):
    """Nombre del tipo de gráfico para la etiqueta (sale del propio gráfico de Plotly)."""
    if not fig.data:
        return ""
    t = fig.data[0].type
    if t == "bar":
        return "Barras horizontales" if fig.data[0].orientation == "h" else "Barras"
    if t in ("scatter", "scattergl"):
        if "lines" in (fig.data[0].mode or ""):
            return "Línea"
        if any(sh.type == "line" and sh.x0 == 0 for sh in fig.layout.shapes):
            return "Paletas (lollipop)"
        return "Dispersión"
    return {"heatmap": "Mapa de calor", "violin": "Violín", "funnel": "Embudo",
            "indicator": "Indicador de bala (bullet)"}.get(t, "")


def linea_base(fig, eje="y"):
    """Línea base negra en el cero, como en los gráficos de prensa."""
    if eje == "y":
        fig.add_hline(y=0, line_color=TINTA, line_width=1.5)
    else:
        fig.add_vline(x=0, line_color=TINTA, line_width=1.5)
    return fig


# Numeración de capítulos y gráficos (Gráfico 1.1, 1.2, ...), como en un especial de datos
_NUMERO = {"cap": 0, "graf": 0}


def apertura(num, nombre, pregunta, entrada):
    """Abre un capítulo: número grande en rojo, pregunta y párrafo de entrada."""
    _NUMERO["cap"], _NUMERO["graf"] = num, 0
    st.markdown(
        f'<div class="apertura"><div class="num">{num:02d}</div><div>'
        f'<div class="kicker">Capítulo {num}. {nombre}</div><div class="preg">{pregunta}</div></div></div>'
        f'<div class="entrada">{entrada}</div>', unsafe_allow_html=True)


def hallazgo(cifra, etiqueta, texto):
    """Hallazgo con la cifra clave grande a la izquierda y la explicación a la derecha."""
    st.markdown(
        f'<div class="hallazgo"><div class="h-cifra"><div class="h-num">{cifra}</div>'
        f'<div class="h-et">{etiqueta}</div></div><div class="h-txt">{texto}</div></div>',
        unsafe_allow_html=True)


def mostrar(fig, fuente=None):
    """Muestra el gráfico como un módulo de medio: etiqueta numerada, título-conclusión, bajada,
    el gráfico a todo el ancho (Streamlit viejo o nuevo) y la fuente al pie."""
    meta = fig.layout.meta or {}
    _NUMERO["graf"] += 1
    if meta.get("titulo"):
        st.markdown(f'<div class="graf-kicker"><i></i>Gráfico {_NUMERO["cap"]}.{_NUMERO["graf"]}<span class="tipo">{tipo_grafico(fig)}</span></div>'
                    f'<div class="graf-tit">{meta["titulo"]}</div>'
                    f'<div class="graf-sub">{meta.get("subtitulo", "")}</div>', unsafe_allow_html=True)
    config = {"displayModeBar": False}
    if VERSION_ST >= (1, 50):
        st.plotly_chart(fig, width="stretch", config=config)
    else:
        st.plotly_chart(fig, use_container_width=True, config=config)
    if fuente is None:
        fuente = (f"Kaggle, \"Credit card customers\" (BankChurners), {mil(n)} clientes con los filtros "
                  f"activos. Cálculos del Grupo 1.")
    st.markdown(f'<div class="graf-fuente"><b>Fuente</b>{fuente}</div>', unsafe_allow_html=True)


def tasa_por(d, col, min_n=30):
    """% de cancelación por grupo. Se descartan grupos con menos de min_n clientes."""
    t = (d.groupby(col, observed=True)["cancelo"]
           .agg(tasa="mean", clientes="size", cancelaron="sum")
           .reset_index())
    # Se redondea a 0.1% para que las diferencias en pp cuadren con las tasas que se muestran
    t["tasa"] = t["tasa"].round(3)
    return t[t["clientes"] >= min_n]


# -------------------------------------------------------------
# 4. Datos: carga, limpieza y variables calculadas
# -------------------------------------------------------------
ORDEN_INGRESO = ["Menos de $40K", "$40K–60K", "$60K–80K", "$80K–120K", "$120K o más", "Sin dato"]
ORDEN_EDU = ["Sin estudios", "Secundaria", "College", "Universitario", "Posgrado", "Doctorado", "Sin dato"]
ORDEN_CIVIL = ["Soltero/a", "Casado/a", "Divorciado/a", "Sin dato"]
ORDEN_EDAD = ["26–35", "36–45", "46–55", "56–65", "66–73"]
ORDEN_TARJETA = ["Blue", "Silver", "Gold", "Platinum"]


def quintiles(serie, dec=0):
    """Divide en 5 tramos con la misma cantidad de clientes y les pone una etiqueta legible."""
    tramos, cortes = pd.qcut(serie, 5, retbins=True, duplicates="drop")
    etiquetas = [f"{round(cortes[i], dec):g}–{round(cortes[i + 1], dec):g}" for i in range(len(cortes) - 1)]
    return pd.qcut(serie, 5, labels=etiquetas, duplicates="drop").astype(str)


@st.cache_data
def cargar_datos():
    df = pd.read_csv("BankChurners.csv")

    # Las dos últimas columnas (Naive_Bayes_Classifier_...) son de un modelo, no del cliente
    df = df.drop(columns=[c for c in df.columns if c.startswith("Naive_Bayes")])

    # Cancelación como 1/0 para poder sacar porcentajes con el promedio
    df["cancelo"] = (df["Attrition_Flag"] == "Attrited Customer").astype(int)
    df["estado"] = df["cancelo"].map({1: "Canceló", 0: "Sigue"})

    # Categorías en español. "Unknown" se queda como un grupo más: "Sin dato"
    df["ingreso"] = df["Income_Category"].map({
        "Less than $40K": "Menos de $40K", "$40K - $60K": "$40K–60K", "$60K - $80K": "$60K–80K",
        "$80K - $120K": "$80K–120K", "$120K +": "$120K o más", "Unknown": "Sin dato"})
    df["educacion"] = df["Education_Level"].map({
        "Uneducated": "Sin estudios", "High School": "Secundaria", "College": "College",
        "Graduate": "Universitario", "Post-Graduate": "Posgrado", "Doctorate": "Doctorado",
        "Unknown": "Sin dato"})
    df["estado_civil"] = df["Marital_Status"].map({
        "Single": "Soltero/a", "Married": "Casado/a", "Divorced": "Divorciado/a", "Unknown": "Sin dato"})
    df["genero"] = df["Gender"].map({"F": "Mujer", "M": "Hombre"})

    # Variable calculada 1: rango de edad
    df["rango_edad"] = pd.cut(df["Customer_Age"], bins=[25, 35, 45, 55, 65, 75], labels=ORDEN_EDAD)
    df["rango_edad"] = df["rango_edad"].astype(str)

    # Variable calculada 2: ticket promedio = monto del año / número de transacciones
    df["ticket_promedio"] = df["Total_Trans_Amt"] / df["Total_Trans_Ct"]

    # Variable calculada 3: tramos de uso (quintiles fijos sobre todo el banco)
    df["tramo_trans"] = quintiles(df["Total_Trans_Ct"], dec=0)
    df["tramo_cambio"] = quintiles(df["Total_Ct_Chng_Q4_Q1"], dec=2)

    # Variable calculada 4: ¿usa saldo de la tarjeta? (utilización 0 = tarjeta guardada)
    df["sin_uso_saldo"] = (df["Avg_Utilization_Ratio"] == 0).astype(int)
    return df


df = cargar_datos()
TASA_BANCO = df["cancelo"].mean()

# -------------------------------------------------------------
# 5. Barra lateral: filtros que afectan a TODA la app
# -------------------------------------------------------------
st.sidebar.markdown('<div class="sb-tit">Filtros</div>'
                    '<div class="sb-sub">Elige a qué clientes mira la investigación. Cambian todas las métricas, '
                    'textos y gráficos de la app.</div>', unsafe_allow_html=True)

f_ingreso = st.sidebar.multiselect(
    "Rango de ingreso anual", ORDEN_INGRESO, default=ORDEN_INGRESO,
    help="'Sin dato' agrupa a los clientes sin ingreso registrado (Unknown en el CSV).")

edad_min, edad_max = int(df["Customer_Age"].min()), int(df["Customer_Age"].max())
f_edad = st.sidebar.slider("Edad del cliente", edad_min, edad_max, (edad_min, edad_max))

f_tarjeta = st.sidebar.selectbox("Tipo de tarjeta", ["Todas"] + ORDEN_TARJETA)

f_genero = st.sidebar.radio("Género", ["Todos", "Mujer", "Hombre"], horizontal=True)

d = df[
    df["ingreso"].isin(f_ingreso)
    & df["Customer_Age"].between(f_edad[0], f_edad[1])
]
if f_tarjeta != "Todas":
    d = d[d["Card_Category"] == f_tarjeta]
if f_genero != "Todos":
    d = d[d["genero"] == f_genero]

with st.sidebar.expander("Qué hicimos con los datos"):
    n_sin = int(((df["Income_Category"] == "Unknown") | (df["Education_Level"] == "Unknown")
                 | (df["Marital_Status"] == "Unknown")).sum())
    st.markdown(
        f"- Borramos las dos columnas *Naive_Bayes_Classifier*: son resultados de un modelo, no datos del cliente.\n"
        f"- **Unknown pasa a 'Sin dato'.** {mil(n_sin)} clientes ({pct(n_sin / len(df))}) tienen al menos un Unknown en "
        f"ingreso, educación o estado civil. Si los borráramos perderíamos casi un tercio del banco, y su tasa de "
        f"cancelación es parecida al promedio. Por eso quedan como un grupo más, en gris y al final.\n"
        f"- **CLIENTNUM** es solo un identificador: no se suma ni se grafica; aparece solo en la lista de alerta.\n"
        f"- **Ojo con género e ingreso:** en el CSV ninguna mujer tiene ingreso de $60K o más. Por eso, "
        f"al filtrar 'Mujer', esos rangos desaparecen de los gráficos.\n"
        f"- Los grupos con menos de 30 clientes no se comparan en los gráficos de tasas, porque un porcentaje "
        f"con tan pocos casos cambia mucho por uno o dos clientes.")

with st.sidebar.expander("Variables calculadas"):
    st.markdown(
        "- **cancelo** = 1 si Attrition_Flag es *Attrited Customer*, 0 si no. Su promedio es la tasa de cancelación.\n"
        "- **rango_edad**: Customer_Age en tramos de 10 años.\n"
        "- **ticket_promedio** = Total_Trans_Amt / Total_Trans_Ct: cuánto gasta el cliente por compra.\n"
        "- **sin_uso_saldo** = 1 si Avg_Utilization_Ratio es 0: tiene la tarjeta pero no usa crédito.\n"
        "- **señales de alerta** (pestaña 3): cuántas de las tres señales tiene el cliente (0 a 3).")

if len(d) < 100:
    st.warning("Con estos filtros quedan menos de 100 clientes. Amplía los filtros para que las comparaciones tengan sentido.")
    st.stop()

# Cifras base del filtro activo
n = len(d)
canc = int(d["cancelo"].sum())
tasa = d["cancelo"].mean()
hay_dos_grupos = d["estado"].nunique() == 2
med = d.groupby("estado")["Total_Trans_Ct"].median()
med_amt = d.groupby("estado")["Total_Trans_Amt"].median()

# -------------------------------------------------------------
# 6. Portada (titular calculado con el filtro activo)
# -------------------------------------------------------------
_ti = tasa_por(d, "ingreso")
if len(_ti) >= 2:
    _b = _ti["tasa"].max() - _ti["tasa"].min()
    frase_ingreso = (f"Su ingreso, en cambio, casi no lo delata: la cancelación cambia solo {pp(_b)} entre rangos."
                     if _b < 0.08 else f"Entre rangos de ingreso la cancelación cambia {pp(_b)}.")
else:
    frase_ingreso = "Con estos filtros no hay rangos de ingreso para comparar."
if hay_dos_grupos:
    menos_uso = 1 - med["Canceló"] / med["Sigue"]
    titular = (f"Nadie se va de golpe: <span>la tarjeta se apaga antes.</span>")
    bajada = (f"Quien cancela hizo <b>{pct(menos_uso, 0)} menos transacciones</b> en el último año "
              f"({int(med['Canceló'])} frente a {int(med['Sigue'])}). {frase_ingreso} "
              f"Esta app sigue la pista: de quiénes son los clientes que se van a cómo dejan de usar la tarjeta, "
              f"y a cómo verlo venir.")
else:
    titular = "Nadie se va de golpe: <span>la tarjeta se apaga antes.</span>"
    bajada = "Con estos filtros solo queda un tipo de cliente (todos siguen o todos cancelaron). Amplía los filtros para comparar."

# Qué filtros están activos (así se sabe de dónde sale cada cifra)
activos = []
if len(f_ingreso) < len(ORDEN_INGRESO):
    activos.append("ingreso: " + ", ".join(f_ingreso))
if (f_edad[0], f_edad[1]) != (edad_min, edad_max):
    activos.append(f"edad: {f_edad[0]} a {f_edad[1]} años")
if f_tarjeta != "Todas":
    activos.append(f"tarjeta: {f_tarjeta}")
if f_genero != "Todos":
    activos.append(f"género: {f_genero}")
# Gráfico de unidades de la portada: de cada 100 clientes, cuántos cancelaron
de_cada_100 = int(round(tasa * 100))
cuadritos = "".join('<i class="r"></i>' if k < de_cada_100 else "<i></i>" for k in range(100))
quienes_100 = "clientes del filtro" if activos else "clientes del banco"

st.markdown(
    f"""
<div class="portada">
  <div class="izq">
    <div class="antetitulo"><span class="caso">Caso B</span>Banco: investigación de retención</div>
    <h1>{titular}</h1>
    <div class="bajada">{bajada}</div>
    <div class="credito">
      <div><span class="por">Por</span><span class="nombres">Sofía Auz, Adriana Folleco y Alexis Cruz</span>
        <div class="curso">Grupo 1. Herramientas y Visualización (ADM-3083), Universidad San Francisco de Quito, diciembre de 2026</div></div>
      <div><span class="por">Datos</span><span class="nombres">{mil(len(df))} clientes</span>
        <div class="curso">Tarjetas de crédito de un banco, publicados en Kaggle</div></div>
    </div>
  </div>
  <div class="der unidades">
    <div class="et">De cada 100 {quienes_100}</div>
    <div class="cifra"><span>{de_cada_100}</span><small>cancelaron su tarjeta</small></div>
    <div class="rejilla">{cuadritos}</div>
    <div class="txt">Cada cuadrito es 1 de cada 100 clientes. En rojo, los que cancelaron su tarjeta en el año ({pct(tasa)}).</div>
  </div>
</div>
""",
    unsafe_allow_html=True,
)

if activos:
    st.markdown(f'<div class="filtros-activos">Filtros activos: <b>{"; ".join(activos)}</b>. '
                f'Todas las cifras de la app son de este grupo de {mil(n)} clientes.</div>', unsafe_allow_html=True)
else:
    st.markdown(f'<div class="filtros-activos">Sin filtros: <b>toda la base, {mil(n)} clientes</b>.</div>',
                unsafe_allow_html=True)

# -------------------------------------------------------------
# 7. Métricas principales
# -------------------------------------------------------------
m1, m2, m3, m4 = st.columns(4)
with m1:
    with st.container():
        st.metric("Clientes en el filtro", mil(n), f"{pct(n / len(df))} del banco", delta_color="off")
with m2:
    with st.container():
        st.metric("Cancelaron su tarjeta", mil(canc))
with m3:
    with st.container():
        st.metric("Tasa de cancelación", pct(tasa),
                  f"{round((tasa - TASA_BANCO) * 100, 1):+} pp vs. banco ({pct(TASA_BANCO)})",
                  delta_color="inverse")
with m4:
    with st.container():
        if hay_dos_grupos:
            st.metric("Transacciones/año (mediana)",
                      f"{int(med['Canceló'])} vs {int(med['Sigue'])}",
                      "quien canceló vs quien sigue", delta_color="off")
        else:
            st.metric("Transacciones/año (mediana)", int(d["Total_Trans_Ct"].median()))

st.write("")

tab1, tab2, tab3, tab4 = st.tabs([
    "01  La sospecha",
    "02  El giro",
    "03  La alarma",
    "04  El veredicto",
])

# =============================================================
# PESTAÑA 1: Hipótesis demográfica
# =============================================================
with tab1:
    apertura(1, "La sospecha", "¿Quiénes se van?",
             'Dentro del banco se sospecha que se van los clientes de menores ingresos o de ciertas '
             'edades. Aquí comparamos el <b>porcentaje</b> de cada grupo que canceló (no el número de clientes, porque los '
             'grupos tienen tamaños muy distintos). La línea punteada es el promedio del filtro: una barra lejos de ella '
             'sería una pista. Elige abajo con qué variable comparar.')

    # Filtro que solo afecta a esta pestaña
    opciones = {"Ingreso": ("ingreso", ORDEN_INGRESO), "Educación": ("educacion", ORDEN_EDU),
                "Estado civil": ("estado_civil", ORDEN_CIVIL), "Rango de edad": ("rango_edad", ORDEN_EDAD)}
    eleccion = st.radio("Comparar la cancelación por:", list(opciones.keys()), horizontal=True, key="var_demo")
    col, orden = opciones[eleccion]

    t = tasa_por(d, col)
    t[col] = pd.Categorical(t[col], categories=orden, ordered=True)
    t = t.sort_values(col)

    if len(t) >= 2:
        alto = t.loc[t["tasa"].idxmax()]
        bajo = t.loc[t["tasa"].idxmin()]
        brecha_demo = alto["tasa"] - bajo["tasa"]

        izq, der = st.columns([2.2, 1])
        with izq:
            colores = [ROJO if g == alto[col] else (GRIS_CLARO if g == "Sin dato" else ARENA) for g in t[col]]
            fig = px.bar(t, x=col, y="tasa", text=t["tasa"].map(lambda v: f"<b>{pct(v)}</b>"),
                         category_orders={col: orden},
                         custom_data=["clientes", "cancelaron"])
            fig.update_traces(marker_color=colores, marker_line_width=0,
                              textposition="inside", insidetextanchor="end",
                              textfont=dict(size=17, family=FUENTE,
                                            color=["#FFFFFF" if c == ROJO else TINTA for c in colores]),
                              hovertemplate="<b>%{x}</b><br>Cancelación: %{y:.1%}<br>"
                                            "Clientes: %{customdata[0]:,}<br>Cancelaron: %{customdata[1]:,}<extra></extra>")
            linea_ref(fig, tasa, f"Promedio<br>del filtro<br><b>{pct(tasa)}</b>")
            # Llamada editorial sobre la barra que más cancela
            fig.add_annotation(x=alto[col], y=alto["tasa"], yanchor="bottom", yshift=6, showarrow=False,
                               text="▼ el más alto", font=dict(size=12, color=ROJO, family=FUENTE))
            fig.update_yaxes(visible=False, range=[0, max(t["tasa"].max() * 1.32, tasa * 1.1)])
            linea_base(fig)
            lejos = (t["tasa"] - tasa).abs().max()
            fig.add_annotation(x=0, y=1, xref="paper", yref="paper", xanchor="left", yanchor="top",
                               showarrow=False, align="left",
                               text=(f"<b>Ningún grupo se aleja más de {pp(lejos)} del promedio</b><br>"
                                     f"<span style='color:{TINTA_2}'>Si el {eleccion.lower()} explicara la "
                                     f"cancelación, una barra se dispararía</span>"),
                               font=dict(size=13, color=TINTA))
            # Etiqueta de cada grupo con su tamaño debajo, en gris
            fig.update_xaxes(title_text="", tickmode="array", tickvals=list(t[col]),
                             ticktext=[f"<b>{g}</b><br><span style='font-size:11px;color:{GRIS}'>"
                                       f"{mil(nc)} clientes</span>" for g, nc in zip(t[col], t["clientes"])],
                             tickfont=dict(size=13, color=TINTA))
            estilo(fig, alto=430,
                   titulo=(f"Por {eleccion.lower()}, la cancelación "
                           f"{'solo ' if brecha_demo < 0.08 else ''}se mueve {pp(brecha_demo)} entre grupos"),
                   subtitulo="% de clientes de cada grupo que cancelaron su tarjeta")
            mostrar(fig)
        with der:
            st.markdown(
                f"""
<div class="extremos" style="flex-direction:column;">
  <div class="alto"><div class="et">El que más cancela</div><div class="gr">{alto[col]}</div>
     <div class="va">{pct(alto['tasa'])}</div><div class="nota">{mil(alto['cancelaron'])} de {mil(alto['clientes'])} clientes</div></div>
  <div class="bajo"><div class="et">El que menos cancela</div><div class="gr">{bajo[col]}</div>
     <div class="va">{pct(bajo['tasa'])}</div><div class="nota">{mil(bajo['cancelaron'])} de {mil(bajo['clientes'])} clientes</div></div>
</div>
<div class="nota">Los dos extremos. Diferencia: <b>{pp(brecha_demo)}</b>.</div>
""", unsafe_allow_html=True)

        veredicto = "es pequeña" if brecha_demo < 0.08 else "es considerable"
        hallazgo(pp(brecha_demo), f"de diferencia por {eleccion.lower()}, entre el grupo que más y el que menos cancela",
                 f'Con los filtros actuales, entre el grupo de {eleccion.lower()} que más cancela '
                 f'(<b>{alto[col]}, {pct(alto["tasa"])}</b>) y el que menos (<b>{bajo[col]}, {pct(bajo["tasa"])}</b>) hay '
                 f'<b>{pp(brecha_demo)}</b> de diferencia. Frente a lo que veremos en el capítulo 2, '
                 f'<span class="marca">esa diferencia {veredicto}</span>.')
    else:
        st.info("Con estos filtros no hay al menos dos grupos de 30 clientes o más para comparar.")

    # Lollipop por edad + mapa de calor ingreso x edad
    c1 = st.container()
    c2 = st.container()
    with c1:
        te = tasa_por(d, "rango_edad")
        te["rango_edad"] = pd.Categorical(te["rango_edad"], categories=ORDEN_EDAD, ordered=True)
        te = te.sort_values("rango_edad")
        if len(te) >= 2:
            maxe = te.loc[te["tasa"].idxmax(), "rango_edad"]
            mine = te.loc[te["tasa"].idxmin(), "rango_edad"]
            fig = go.Figure()
            for _, r in te.iterrows():
                fig.add_shape(type="line", x0=0, x1=r["tasa"], y0=r["rango_edad"], y1=r["rango_edad"],
                              line=dict(color=ROJO if r["rango_edad"] == maxe else ARENA, width=2.5))
            fig.add_trace(go.Scatter(
                x=te["tasa"], y=te["rango_edad"].astype(str), mode="markers+text",
                marker=dict(size=[20 if g == maxe else 15 for g in te["rango_edad"]],
                            color=[ROJO if g == maxe else ARENA for g in te["rango_edad"]],
                            opacity=1, line=dict(color="#FFFFFF", width=2)),
                text=[f"<b>{pct(v)}</b>" if g == maxe else pct(v) for g, v in zip(te["rango_edad"], te["tasa"])],
                textposition="middle right",
                textfont=dict(size=15, family=FUENTE,
                              color=[ROJO if g == maxe else TINTA_2 for g in te["rango_edad"]]),
                customdata=te[["clientes", "rango_edad"]].astype(object).values,
                hovertemplate="<b>%{customdata[1]} años</b><br>Cancelación: %{x:.1%}<br>Clientes: %{customdata[0]:,}<extra></extra>"))
            linea_ref(fig, tasa, f"Promedio {pct(tasa)}", eje="x")
            linea_base(fig, eje="x")
            fig.update_xaxes(visible=False, range=[0, te["tasa"].max() * 1.35])
            fig.update_yaxes(categoryorder="array", categoryarray=[str(x) for x in ORDEN_EDAD][::-1], title_text="",
                             ticksuffix=" años   ", tickfont=dict(size=14, color=TINTA))
            estilo(fig, alto=340,
                   titulo=f"Por edad, de {pct(te['tasa'].min())} a {pct(te['tasa'].max())}",
                   subtitulo=f"% que canceló por rango de edad. Todas las edades caben en "
                             f"{pp(te['tasa'].max() - te['tasa'].min())}; la línea es el promedio, {pct(tasa)}")
            mostrar(fig)
    with c2:
        # Tasa por celda (edad x ingreso), solo celdas con 30 clientes o más
        celdas = (d.groupby(["rango_edad", "ingreso"])["cancelo"]
                    .agg(tasa="mean", clientes="size").reset_index())
        celdas = celdas[celdas["clientes"] >= 30]
        filas_hm = [e for e in ORDEN_EDAD if e in set(celdas["rango_edad"])]
        cols_hm = [i for i in ORDEN_INGRESO if i in set(celdas["ingreso"])]
        if len(filas_hm) >= 1 and len(cols_hm) >= 1:
            buscar = {(r.rango_edad, r.ingreso): (r.tasa, r.clientes) for r in celdas.itertuples()}
            z, txt, n_celda = [], [], []
            for e in filas_hm:
                fila_z, fila_t, fila_n = [], [], []
                for i in cols_hm:
                    v = buscar.get((e, i))
                    fila_z.append(v[0] if v else None)
                    fila_t.append(pct(v[0]) if v else "")
                    fila_n.append([int(v[1]) if v else 0, f"{e} años", i])
                z.append(fila_z); txt.append(fila_t); n_celda.append(fila_n)
            fig = go.Figure(go.Heatmap(
                z=z, x=cols_hm, y=[f"{e} años" for e in filas_hm], customdata=n_celda,
                colorscale=[[0, "#FBF8F2"], [0.4, ARENA_CLARA], [0.62, ARENA], [0.82, ROJO_SUAVE], [1, ROJO]],
                zmin=0.08, zmax=0.24, showscale=False, xgap=5, ygap=5,
                hovertemplate="Edad %{customdata[1]}, ingreso %{customdata[2]}<br>Cancelación: %{z:.1%}"
                              "<br>Clientes: %{customdata[0]:,}<extra></extra>"))
            # Etiquetas de ingreso en dos líneas y rectas, para que no se giren ni se monten
            corto = {"Menos de $40K": "Menos de<br>$40K", "$40K–60K": "$40K<br>a $60K", "$60K–80K": "$60K<br>a $80K",
                     "$80K–120K": "$80K<br>a $120K", "$120K o más": "$120K<br>o más"}
            fig.update_xaxes(title_text="", side="top", tickangle=0, tickmode="array", tickvals=cols_hm,
                             ticktext=[corto.get(c, c) for c in cols_hm], tickfont=dict(size=13, color=TINTA))
            fig.update_yaxes(title_text="", autorange="reversed", tickfont=dict(size=13, color=TINTA),
                             ticksuffix="  ")
            celda_max = celdas.loc[celdas["tasa"].idxmax()]
            # Números dentro de cada celda: blancos sobre los rojos fuertes, tinta sobre los claros
            for yi_, e in enumerate(filas_hm):
                for xi_, i in enumerate(cols_hm):
                    if z[yi_][xi_] is not None:
                        fuerte = z[yi_][xi_] >= 0.215  # el tramo rojo de la escala
                        fig.add_annotation(x=xi_, y=yi_, text=f"<b>{txt[yi_][xi_]}</b>" if fuerte else txt[yi_][xi_],
                                           showarrow=False, font=dict(size=13, family=FUENTE,
                                                                      color="#FFFFFF" if fuerte else TINTA))
            # Marco negro alrededor de la celda más alta
            xi = cols_hm.index(celda_max["ingreso"]); yi = filas_hm.index(celda_max["rango_edad"])
            fig.add_shape(type="rect", x0=xi - 0.5, x1=xi + 0.5, y0=yi - 0.5, y1=yi + 0.5,
                          line=dict(color=TINTA, width=2.5), fillcolor="rgba(0,0,0,0)")
            estilo(fig, alto=430,
                   titulo=f"Cruzando ingreso y edad, la celda más alta llega a {pct(celda_max['tasa'])}",
                   subtitulo=f"% que canceló. Más rojo, más cancelación; vacío, menos de 30 clientes. "
                             f"Máximo: {celda_max['rango_edad']} años con {celda_max['ingreso']}")
            mostrar(fig)

# =============================================================
# PESTAÑA 2: Hipótesis de comportamiento
# =============================================================
with tab2:
    apertura(2, "El giro", "¿Cómo usan la tarjeta?",
             'El giro de la historia: si no es quiénes son, ¿es cómo usan la tarjeta? Aquí '
             'comparamos el número y el monto de transacciones del último año entre quienes cancelaron (rojo) y quienes '
             'siguen (arena), y qué pasa con la cancelación a medida que suben los meses sin usar la tarjeta.')

    if not hay_dos_grupos:
        st.info("Con estos filtros solo hay un tipo de cliente; amplía los filtros para comparar.")
    else:
        menos_ct = 1 - med["Canceló"] / med["Sigue"]
        menos_amt = 1 - med_amt["Canceló"] / med_amt["Sigue"]
        tk = d.groupby("estado")["ticket_promedio"].median()
        hallazgo(f"−{pct(menos_ct, 0)}", "transacciones al año de quien canceló frente a quien sigue (mediana)",
                 f'Con los filtros actuales, quien canceló hizo en mediana <b>{int(med["Canceló"])} '
                 f'transacciones</b> al año frente a <b>{int(med["Sigue"])}</b> de quien sigue (<b>{pct(menos_ct, 0)} menos</b>), '
                 f'y movió <b>${mil(med_amt["Canceló"])}</b> frente a <b>${mil(med_amt["Sigue"])}</b> ({pct(menos_amt, 0)} menos). '
                 f'Por compra gastan casi lo mismo (ticket promedio ${mil(tk["Canceló"])} vs ${mil(tk["Sigue"])}): '
                 f'no compran más barato, <span class="marca"><b>compran menos veces</b></span>.')

        _izq, c1, _der = st.columns([1, 3, 1])
        c2 = st.container()
        with c1:
            fig = px.violin(d, x="estado", y="Total_Trans_Ct", color="estado", box=True, points=False,
                            color_discrete_map=COLOR_ESTADO, category_orders={"estado": ["Sigue", "Canceló"]})
            fig.update_traces(meanline_visible=False, width=0.85, line_width=1.5, spanmode="hard",
                              hoveron="violins", hovertemplate="%{x}<br>Transacciones: %{y}<extra></extra>")
            for tr in fig.data:  # relleno suave y caja fina del color de cada grupo
                c = ROJO if tr.name == "Canceló" else ARENA_OSCURA
                tr.update(fillcolor=rgba(ROJO if tr.name == "Canceló" else ARENA, 0.28), line_color=c,
                          box=dict(visible=True, width=0.12, fillcolor="#FFFFFF", line=dict(color=c, width=1.5)))
            for g in ["Sigue", "Canceló"]:
                c = ROJO if g == "Canceló" else ARENA_OSCURA
                fig.add_annotation(x=g, y=med[g], text=f"<b>{int(med[g])}</b> mediana", showarrow=True,
                                   ax=(-50 if g == "Sigue" else 50), ay=0, arrowcolor=c,
                                   xanchor=("right" if g == "Sigue" else "left"),
                                   bgcolor="rgba(255,255,255,0.9)", font=dict(size=14, color=c))
            # Corchete entre las dos medianas: la brecha en transacciones
            for y_ in (med["Sigue"], med["Canceló"]):
                fig.add_shape(type="line", x0=0.5, x1=0.56, y0=y_, y1=y_, xref="x", yref="y",
                              line=dict(color=TINTA, width=1.5))
            fig.add_shape(type="line", x0=0.5, x1=0.5, y0=med["Canceló"], y1=med["Sigue"], xref="x", yref="y",
                          line=dict(color=TINTA, width=1.5))
            fig.add_annotation(x=0.5, y=(med["Sigue"] + med["Canceló"]) / 2, xref="x", yref="y",
                               xanchor="left", xshift=4, showarrow=False, align="left",
                               text=f"<b>−{int(med['Sigue'] - med['Canceló'])}</b>",
                               font=dict(size=20, color=TINTA, family="'Barlow Condensed', " + FUENTE))
            fig.update_xaxes(title_text="", tickfont=dict(size=15, color=TINTA), range=[-0.8, 1.8])
            fig.update_yaxes(title="Transacciones en el año")
            estilo(fig, alto=460, titulo=f"Quien cancela usa la tarjeta {pct(menos_ct, 0)} menos",
                   subtitulo="Distribución del número de transacciones en 12 meses")
            mostrar(fig)
        with c2:
            orden_sc = d.sort_values("cancelo")  # los rojos al frente
            fig = px.scatter(orden_sc, x="Total_Trans_Ct", y="Total_Trans_Amt", color="estado",
                             color_discrete_map=COLOR_ESTADO,
                             custom_data=["estado", "ticket_promedio"])
            for tr in fig.data:  # quien sigue queda de fondo; quien cancela, al frente y más visible
                cancela = tr.name == "Canceló"
                tr.update(marker=dict(size=4 if cancela else 3, opacity=0.5 if cancela else 0.25,
                                      line=dict(width=0)),
                          hovertemplate="<b>%{customdata[0]}</b><br>Transacciones: %{x}<br>"
                                        "Monto: $%{y:,.0f}<br>Ticket promedio: $%{customdata[1]:,.0f}<extra></extra>")
            # Zona "de poco uso": por debajo de la mediana de quien sigue en número y monto
            x_lim, y_lim = med["Sigue"], med_amt["Sigue"]
            en_zona = (d["Total_Trans_Ct"] < x_lim) & (d["Total_Trans_Amt"] < y_lim)
            pz_c = en_zona[d["estado"] == "Canceló"].mean()
            pz_s = en_zona[d["estado"] == "Sigue"].mean()
            fig.add_shape(type="rect", x0=0, x1=x_lim, y0=0, y1=y_lim, layer="below",
                          fillcolor=rgba(ROJO, 0.06), line=dict(color=ROJO, width=1, dash="dot"))
            fig.add_annotation(x=0.01, y=0.99, xref="paper", yref="paper", xanchor="left", yanchor="top",
                               showarrow=False, align="left",
                               text=f"<b>Zona de poco uso</b><br>aquí está el {pct(pz_c, 0)} de los que cancelan"
                                    f"<br>y solo el {pct(pz_s, 0)} de los que siguen",
                               font=dict(size=13, color=ROJO))
            fig.update_xaxes(title="Número de transacciones en el año", rangemode="tozero")
            fig.update_yaxes(title="Monto del año (USD)", tickprefix="$", tickformat=",.0f", rangemode="tozero")
            estilo(fig, alto=540,
                   titulo=f"El {pct(pz_c, 0)} de los que se van vive en la esquina de poco uso",
                   subtitulo="Cada punto es un cliente: en rojo quien canceló, en arena quien sigue. "
                             "La zona queda debajo de la mediana de quien sigue, en número y en monto")
            mostrar(fig)

    ti = tasa_por(d, "Months_Inactive_12_mon").sort_values("Months_Inactive_12_mon")
    if len(ti) >= 2:
        pico = ti.loc[ti["tasa"].idxmax()]
        uno = ti[ti["Months_Inactive_12_mon"] == 1]
        fig = px.line(ti, x="Months_Inactive_12_mon", y="tasa", markers=True,
                      custom_data=["clientes", "cancelaron"])
        fig.update_traces(line=dict(color=TINTA, width=2.5), fill="tozeroy", fillcolor=rgba(ARENA, 0.22),
                          marker=dict(size=10, color="#FFFFFF", line=dict(color=TINTA, width=2)),
                          hovertemplate="<b>%{x} meses inactivo</b><br>Cancelación: %{y:.1%}<br>"
                                        "Clientes: %{customdata[0]:,}<extra></extra>")
        # Valor junto a cada punto (el pico va aparte, en rojo)
        for _, r in ti.iterrows():
            if r["Months_Inactive_12_mon"] != pico["Months_Inactive_12_mon"]:
                fig.add_annotation(x=r["Months_Inactive_12_mon"], y=r["tasa"], yshift=16, showarrow=False,
                                   text=pct(r["tasa"]), font=dict(size=13, color=TINTA_2))
        fig.add_trace(go.Scatter(x=[pico["Months_Inactive_12_mon"]], y=[pico["tasa"]], mode="markers",
                                 marker=dict(size=16, color=ROJO, line=dict(color="#FFFFFF", width=3)),
                                 hoverinfo="skip"))
        fig.add_annotation(x=pico["Months_Inactive_12_mon"], y=pico["tasa"],
                           text=f"<b>Aquí se dispara: {pct(pico['tasa'])}</b><br>con "
                                f"{int(pico['Months_Inactive_12_mon'])} meses sin usarla",
                           showarrow=True, ax=-90, ay=-30, arrowcolor=ROJO, xanchor="right", align="right",
                           font=dict(size=14, color=ROJO))
        linea_ref(fig, tasa, f"Promedio<br><b>{pct(tasa)}</b>", color=TINTA_2)
        linea_base(fig)
        fig.update_xaxes(title="Meses sin usar la tarjeta en el último año", dtick=1,
                         tickfont=dict(size=14, color=TINTA))
        fig.update_yaxes(visible=False, range=[0, ti["tasa"].max() * 1.45])
        sub_titulo = "% que canceló según los meses inactivos (solo grupos con 30 clientes o más)"
        if len(uno):
            titulo_ina = (f"Con 1 mes inactivo cancela el {pct(uno['tasa'].iloc[0])}; "
                          f"con {int(pico['Months_Inactive_12_mon'])} meses, el {pct(pico['tasa'])}")
        else:
            titulo_ina = f"La cancelación llega a su pico con {int(pico['Months_Inactive_12_mon'])} meses inactivo"
        estilo(fig, alto=380, titulo=titulo_ina, subtitulo=sub_titulo)
        mostrar(fig)
        despues = ti[ti["Months_Inactive_12_mon"] > pico["Months_Inactive_12_mon"]]
        if len(despues):
            st.markdown(
                f'<div class="nota">Después del pico la curva baja: de {pct(pico["tasa"])} a '
                f'{pct(despues["tasa"].iloc[-1])} con {int(despues["Months_Inactive_12_mon"].iloc[-1])} meses sin usarla. '
                f'Una lectura posible es que quien lleva tanto tiempo sin usarla y no cancela la dejó olvidada, '
                f'pero los datos no lo confirman. Lo que sí muestran es que la inactividad sola no basta como señal.</div>',
                unsafe_allow_html=True)

# =============================================================
# PESTAÑA 3: Pregunta propia: alerta temprana
# =============================================================
with tab3:
    apertura(3, "La alarma, nuestra pregunta", "¿Se puede ver venir una cancelación?",
        '<b>Cómo surgió.</b> En el capítulo 2 vimos que quien cancela deja de usar la tarjeta. '
        'Si eso pasa <i>antes</i> de cancelar, el banco puede actuar a tiempo. <b>Para qué sirve.</b> En vez de una '
        'campaña para todos, la gerencia tiene una lista concreta de clientes a llamar. Combinamos tres señales que el '
        'banco ya registra: <b>(1)</b> la caída de transacciones entre el primer y el último trimestre '
        '(Total_Ct_Chng_Q4_Q1: 1 = igual, 0.5 = la mitad), <b>(2)</b> los contactos del cliente con el banco en el año, '
        'y <b>(3)</b> tener la tarjeta sin usar crédito (utilización 0). Mueve los controles: son los criterios de la alerta '
        'y solo cambian esta pestaña.')

    k1, k2 = st.columns(2)
    with k1:
        umbral = st.slider("Señal 1. Alerta si las transacciones del último trimestre caen por debajo de "
                           "(× el primer trimestre)", 0.30, 1.00, 0.60, 0.05, key="umbral_caida")
    with k2:
        min_contactos = st.slider("Señal 2. Alerta si el cliente contactó al banco al menos (veces en el año)",
                                  1, 6, 3, 1, key="min_contactos")

    s1 = d["Total_Ct_Chng_Q4_Q1"] < umbral
    s2 = d["Contacts_Count_12_mon"] >= min_contactos
    s3 = d["sin_uso_saldo"] == 1
    en_riesgo = s1 & s2                                       # la alerta: señal 1 y señal 2 a la vez
    senales = s1.astype(int) + s2.astype(int) + s3.astype(int)  # variable calculada: 0 a 3 señales

    n_r = int(en_riesgo.sum())
    if n_r == 0 or n_r == n:
        st.info("Con estos criterios la alerta marca a nadie o a todos. Mueve los controles.")
    else:
        tasa_r = d.loc[en_riesgo, "cancelo"].mean()
        tasa_resto = d.loc[~en_riesgo, "cancelo"].mean()
        capta = d.loc[en_riesgo, "cancelo"].sum() / canc if canc else 0
        veces = tasa_r / tasa_resto if tasa_resto > 0 else float("nan")

        a1, a2, a3, a4 = st.columns(4)
        with a1:
            with st.container():
                st.metric("Clientes en alerta", mil(n_r), f"{pct(n_r / n)} del filtro", delta_color="off")
        with a2:
            with st.container():
                st.metric("Cancelan en alerta", pct(tasa_r), f"{round((tasa_r - tasa_resto) * 100, 1):+} pp vs. el resto",
                          delta_color="inverse")
        with a3:
            with st.container():
                st.metric("Cancelaciones que captura", pct(capta), f"{mil(d.loc[en_riesgo, 'cancelo'].sum())} de {mil(canc)}",
                          delta_color="off")
        with a4:
            with st.container():
                st.metric("Riesgo frente al resto", f"{round(veces, 1)}×", f"resto: {pct(tasa_resto)}", delta_color="off")

        hallazgo(pct(tasa_r), "de los clientes en alerta cancela su tarjeta",
                 f'Con caída por debajo de <b>{umbral:.2f}</b> y <b>{min_contactos}+ contactos</b>, '
                 f'la alerta marca a <b>{mil(n_r)} clientes</b> ({pct(n_r / n)} del filtro). De ellos cancela el '
                 f'<b>{pct(tasa_r)}</b>, {round(veces, 1)} veces más que el resto ({pct(tasa_resto)}). '
                 f'<span class="marca">Llamando solo a ese {pct(n_r / n, 0)} de clientes, el banco llega al '
                 f'<b>{pct(capta)}</b> de todas las cancelaciones.</span>')

        c1 = st.container()
        c2 = st.container()
        with c1:
            # Embudo: cada señal deja menos clientes, pero con más cancelación
            n_s1 = int(s1.sum())
            t_s1 = d.loc[s1, "cancelo"].mean()
            etapas = ["Todos los clientes", "Con la señal 1: su uso cae", "En alerta: señal 1 y señal 2"]
            valores = [n, n_s1, n_r]
            tasas_et = [tasa, t_s1, tasa_r]
            fig = go.Figure(go.Funnel(
                y=etapas, x=valores,
                text=[f"<b>{mil(v)}</b> clientes ({pct(v / n, 0)})" for v in valores],
                textinfo="text", textposition=["inside", "inside", "outside"],
                marker=dict(color=[GRIS_CLARO, ARENA, ROJO], line=dict(width=0)),
                connector=dict(fillcolor="#F6F3EC", line=dict(width=0)),
                textfont=dict(family=FUENTE, size=15, color=[TINTA, TINTA, ROJO]),
                hovertemplate="<b>%{y}</b><br>Clientes: %{x:,}<extra></extra>"))
            # A la derecha: qué % de cada grupo cancela (sube en cada paso)
            for et, tz, col in zip(etapas, tasas_et, [TINTA_2, TINTA_2, ROJO]):
                fig.add_annotation(x=1, xref="paper", xanchor="left", y=et, yref="y", yanchor="middle",
                                   xshift=14, showarrow=False, align="left",
                                   text=f"<b>{pct(tz)}</b><br><span style='font-size:12px'>cancela</span>",
                                   font=dict(size=24, color=col, family="'Barlow Condensed', " + FUENTE))
            fig.add_annotation(x=1, xref="paper", xanchor="left", y=1.0, yref="paper", yanchor="bottom",
                               xshift=14, showarrow=False, text="<b>De cada grupo</b>",
                               font=dict(size=12, color=TINTA_2))
            estilo(fig, alto=360,
                   titulo=f"Cada señal deja menos clientes y más cancelación: de {pct(tasa)} a {pct(tasa_r)}",
                   subtitulo=f"Clientes que quedan en cada paso. La alerta final es el {pct(n_r / n, 0)} del filtro "
                             f"y junta el {pct(capta, 0)} de sus cancelaciones")
            fig.update_yaxes(title_text="", tickfont=dict(size=14, color=TINTA))
            fig.update_layout(funnelgap=0.18, margin=dict(r=130))
            mostrar(fig)
        with c2:
            # Bullet: tasa de cancelación en alerta y fuera de alerta, misma escala, contra el promedio
            X0, X1 = 0.22, 0.70
            rng = max(tasa_r, tasa_resto, tasa) * 100 * 1.25
            prom = round(tasa * 100, 1)
            fig = go.Figure()
            for fila, (nombre, val, col, y0, y1) in enumerate([
                    ("En alerta", tasa_r, ROJO, 0.56, 0.86), ("Fuera de alerta", tasa_resto, ARENA, 0.10, 0.40)]):
                fig.add_trace(go.Indicator(
                    mode="gauge", value=round(val * 100, 1),
                    title=dict(text=f"<span style='font-size:14px;color:{TINTA}'><b>{nombre}</b></span>"),
                    gauge=dict(
                        shape="bullet",
                        axis=dict(range=[0, rng], ticksuffix="%", tickfont=dict(size=12, color=TINTA_2),
                                  visible=(fila == 1)),
                        bar=dict(color=col, thickness=0.7),
                        bgcolor="#FFFFFF", borderwidth=0,
                        steps=[dict(range=[0, prom], color=ARENA_CLARA)],
                        threshold=dict(line=dict(color=TINTA, width=3), thickness=0.95, value=prom)),
                    domain=dict(x=[X0, X1], y=[y0, y1])))
                fig.add_annotation(x=X1 + 0.05, y=(y0 + y1) / 2 + 0.04, xref="paper", yref="paper",
                                   xanchor="left", yanchor="middle", showarrow=False, text=f"<b>{pct(val)}</b>",
                                   font=dict(size=40, color=ROJO if fila == 0 else ARENA_OSCURA,
                                             family="'Barlow Condensed', " + FUENTE))
            fig.add_annotation(x=X0 + (X1 - X0) * prom / rng, y=0.90, xref="paper", yref="paper", showarrow=False,
                               yanchor="bottom", text=f"Promedio del filtro {pct(tasa)}", font=dict(size=13, color=TINTA))
            estilo(fig, alto=270,
                   titulo=f"En alerta cancela el {pct(tasa_r)}; fuera de alerta, el {pct(tasa_resto)}",
                   subtitulo=f"{round(veces, 1)} veces más riesgo en alerta. Misma escala en las dos barras; "
                             f"la línea negra es el promedio")
            mostrar(fig)

            # Barras: cancelación según cuántas señales tiene el cliente
            ts = d.assign(senales=senales).groupby("senales")["cancelo"].agg(tasa="mean", clientes="size").reset_index()
            ts = ts[ts["clientes"] >= 30]
            if len(ts) >= 2:
                cols_s = [ROJO if s == ts["senales"].max() else (ROJO_SUAVE if s == 2 else ARENA) for s in ts["senales"]]
                fig = px.bar(ts, x="senales", y="tasa", text=ts["tasa"].map(lambda v: f"<b>{pct(v)}</b>"),
                             custom_data=["clientes"])
                fig.update_traces(marker_color=cols_s, marker_line_width=0, textposition="outside", cliponaxis=False,
                                  textfont=dict(size=15, family=FUENTE,
                                                color=[ROJO if c == ROJO else TINTA_2 for c in cols_s]),
                                  hovertemplate="<b>%{x} señales</b><br>Cancelación: %{y:.1%}<br>"
                                                "Clientes: %{customdata[0]:,}<extra></extra>")
                fig.update_xaxes(title_text="", tickmode="array", tickvals=list(ts["senales"]),
                                 ticktext=[f"<b>{int(v)} {'señal' if v == 1 else 'señales'}</b><br>"
                                           f"<span style='font-size:11px;color:{GRIS}'>{mil(c)} clientes</span>"
                                           for v, c in zip(ts["senales"], ts["clientes"])],
                                 tickfont=dict(size=13, color=TINTA))
                fig.update_yaxes(visible=False, range=[0, ts["tasa"].max() * 1.25])
                fig.update_layout(bargap=0.45)
                linea_base(fig)
                if ts["tasa"].iloc[0] > 0:
                    fig.add_annotation(x=0, y=1, xref="paper", yref="paper", xanchor="left", yanchor="top",
                                       showarrow=False, align="left",
                                       text=(f"<b>{round(ts['tasa'].iloc[-1] / ts['tasa'].iloc[0], 0):.0f} veces más</b> "
                                             f"cancelación<br><span style='color:{TINTA_2}'>con {int(ts['senales'].max())} "
                                             f"señales que sin ninguna</span>"),
                                       font=dict(size=14, color=ROJO))
                estilo(fig, alto=300,
                       titulo=f"Con {int(ts['senales'].max())} señales cancela el {pct(ts['tasa'].iloc[-1])}; "
                              f"sin ninguna, el {pct(ts['tasa'].iloc[0])}",
                       subtitulo=f"% que canceló según cuántas señales tiene. Promedio del filtro: {pct(tasa)}")
                mostrar(fig)

        # Herramienta: la lista para el equipo de retención
        lista = d.loc[en_riesgo].assign(senales=senales[en_riesgo]).sort_values(
            ["senales", "Total_Ct_Chng_Q4_Q1"], ascending=[False, True])
        lista = lista[["CLIENTNUM", "senales", "Total_Ct_Chng_Q4_Q1", "Contacts_Count_12_mon",
                       "Months_Inactive_12_mon", "Total_Trans_Ct", "ingreso", "Card_Category", "estado"]]
        lista.columns = ["Cliente", "Señales", "Cambio Q4/Q1", "Contactos", "Meses inactivo",
                         "Transacciones", "Ingreso", "Tarjeta", "Estado actual"]
        with st.expander(f"Ver la lista de {mil(n_r)} clientes en alerta (para el equipo de retención)"):
            st.caption("Ordenada por número de señales y por la caída de uso. 'Estado actual' muestra lo que ya pasó "
                       "en los datos; en la operación real la lista se armaría cada trimestre, antes de que cancelen.")
            st.dataframe(lista.head(200), hide_index=True)
            st.download_button("Descargar lista completa (CSV)", lista.to_csv(index=False).encode("utf-8"),
                               file_name="clientes_en_alerta.csv", mime="text/csv")

        st.markdown(
            '<div class="nota"><b>Límite honesto:</b> el dataset es una foto de un año, así que las señales y la '
            'cancelación se miden en el mismo periodo. Para usar la alerta en vivo, el banco tendría que calcular '
            'las señales cada trimestre y comprobar que aparecen antes de la cancelación.</div>',
            unsafe_allow_html=True)

# =============================================================
# PESTAÑA 4: Veredicto: conclusiones y recomendaciones
# =============================================================
with tab4:
    apertura(4, "El veredicto", "¿Qué explica mejor la cancelación?",
        'Para cada variable calculamos la <b>brecha</b>: '
        'la diferencia en puntos porcentuales entre el grupo que más cancela y el que menos. Cuanto más larga la barra, '
        'más separa esa variable a quien se va de quien se queda. Arena: variables demográficas. Rojo: comportamiento. '
        'Las variables numéricas de uso se dividen en 5 tramos con la misma cantidad de clientes, y solo se '
        'comparan grupos de 100 clientes o más, para que un grupo pequeño y extremo no infle la brecha.')

    MIN_VEREDICTO = 100
    factores = [
        ("Ingreso", "ingreso", "Demográfica"), ("Edad", "rango_edad", "Demográfica"),
        ("Educación", "educacion", "Demográfica"), ("Estado civil", "estado_civil", "Demográfica"),
        ("Género", "genero", "Demográfica"), ("Personas a cargo", "Dependent_count", "Demográfica"),
        ("Número de transacciones", "tramo_trans", "Comportamiento"),
        ("Caída de uso Q4/Q1", "tramo_cambio", "Comportamiento"),
        ("Meses inactivo", "Months_Inactive_12_mon", "Comportamiento"),
        ("Contactos con el banco", "Contacts_Count_12_mon", "Comportamiento"),
        ("Productos con el banco", "Total_Relationship_Count", "Comportamiento"),
    ]
    filas = []
    for nombre, colf, tipo in factores:
        tf = tasa_por(d, colf, min_n=MIN_VEREDICTO)
        if len(tf) >= 2:
            filas.append({"factor": nombre, "tipo": tipo, "brecha": tf["tasa"].max() - tf["tasa"].min(),
                          "alto": str(tf.loc[tf["tasa"].idxmax(), colf]), "tasa_alto": tf["tasa"].max(),
                          "bajo": str(tf.loc[tf["tasa"].idxmin(), colf]), "tasa_bajo": tf["tasa"].min()})
    br = pd.DataFrame(filas, columns=["factor", "tipo", "brecha", "alto", "tasa_alto", "bajo", "tasa_bajo"])

    if len(br) >= 2 and br["tipo"].nunique() == 2:
        br = br.sort_values("brecha")
        max_demo = br[br["tipo"] == "Demográfica"]["brecha"].max()
        max_comp = br[br["tipo"] == "Comportamiento"]["brecha"].max()
        top = br.iloc[-1]
        ratio = max_comp / max_demo if max_demo > 0 else float("nan")

        fig = px.bar(br, x="brecha", y="factor", orientation="h", text=br["brecha"].map(lambda v: pp(v)),
                     custom_data=["alto", "tasa_alto", "bajo", "tasa_bajo", "factor"])
        fig.update_traces(marker_color=[ROJO if t_ == "Comportamiento" else ARENA for t_ in br["tipo"]],
                          marker_line_width=0, textposition="outside", cliponaxis=False,
                          textfont=dict(size=14, family=FUENTE,
                                        color=[ROJO if t_ == "Comportamiento" else ARENA_OSCURA for t_ in br["tipo"]]),
                          hovertemplate="<b>%{customdata[4]}</b><br>Brecha: %{x:.1%}<br>Más cancela: %{customdata[0]} "
                                        "(%{customdata[1]:.1%})<br>Menos cancela: %{customdata[2]} "
                                        "(%{customdata[3]:.1%})<extra></extra>")
        fig.update_xaxes(visible=False, range=[0, br["brecha"].max() * 1.22])
        fig.update_yaxes(title_text="", tickfont=dict(size=14, color=TINTA), ticksuffix="  ")
        fig.update_layout(bargap=0.32)
        linea_base(fig, eje="x")
        tipos = list(br["tipo"])
        cortes = [k for k in range(1, len(tipos)) if tipos[k] != tipos[k - 1]]
        if len(cortes) == 1:  # los dos grupos quedan separados: se marca la frontera
            fig.add_hline(y=cortes[0] - 0.5, line_dash="dash", line_color=GRIS, line_width=1)
            fig.add_annotation(x=1, y=cortes[0] - 0.5, xref="paper", yref="y", xanchor="right", yanchor="bottom",
                               showarrow=False, text="<b>Arriba, cómo usan la tarjeta</b>",
                               font=dict(size=12, color=ROJO))
            fig.add_annotation(x=1, y=cortes[0] - 0.5, xref="paper", yref="y", xanchor="right", yanchor="top",
                               showarrow=False, text="<b>Abajo, quiénes son</b>",
                               font=dict(size=12, color=ARENA_OSCURA))
        # Leyenda editorial dentro del gráfico (en vez de una leyenda de Plotly)
        fig.add_annotation(x=1, y=0.02, xref="paper", yref="paper", xanchor="right", yanchor="bottom",
                           showarrow=False, align="right",
                           text=f"<span style='color:{ROJO}'>■</span> Comportamiento     "
                                f"<span style='color:{ARENA}'>■</span> Demográfica",
                           font=dict(size=13, color=TINTA_2))
        estilo(fig, alto=470,
               titulo=f"El comportamiento separa {round(ratio, 1)} veces más que cualquier dato demográfico",
               subtitulo="Brecha de cancelación entre el grupo que más y el que menos cancela, en puntos porcentuales")
        mostrar(fig)
        st.markdown(
            '<div class="nota"><b>Cómo se compara.</b> Todas las variables se miden igual: la diferencia entre su grupo '
            'que más cancela y el que menos. Las de uso (transacciones y caída Q4/Q1) se dividen en 5 tramos para poder '
            'compararlas con las categorías demográficas. Solo cuentan grupos de 100 clientes o más.</div>',
            unsafe_allow_html=True)

        hallazgo(f"{round(ratio, 1)}×", "más separa el comportamiento que el mejor dato demográfico",
                 f'<b>Veredicto:</b> los datos respaldan la <b>hipótesis de comportamiento</b>. '
                 f'La variable demográfica que más separa llega a <b>{pp(max_demo)}</b>; la de comportamiento que más separa, '
                 f'<b>{top["factor"]}</b>, llega a <b>{pp(top["brecha"])}</b> (de {pct(top["tasa_bajo"])} a '
                 f'{pct(top["tasa_alto"])}). <span class="marca">La campaña de retención no debería elegir a quién llamar '
                 f'por ingreso o edad, sino por cómo cambia el uso de la tarjeta.</span>')

        # Recomendaciones con cifras del filtro activo
        s1d = d["Total_Ct_Chng_Q4_Q1"] < 0.6
        s2d = d["Contacts_Count_12_mon"] >= 3
        alerta_def = s1d & s2d
        t_alerta = d.loc[alerta_def, "cancelo"].mean() if alerta_def.any() else 0
        capta_def = d.loc[alerta_def, "cancelo"].sum() / canc if canc else 0
        cont = tasa_por(d, "Contacts_Count_12_mon")
        cont3 = d.loc[d["Contacts_Count_12_mon"] >= 3, "cancelo"].mean()
        cont0 = d.loc[d["Contacts_Count_12_mon"] <= 1, "cancelo"].mean()
        t_sinuso = d.loc[d["sin_uso_saldo"] == 1, "cancelo"].mean()
        n_sinuso = int(d["sin_uso_saldo"].sum())
        t_ing = tasa_por(d, "ingreso")

        st.markdown('<div class="seccion"><small>Recomendaciones</small>Qué haría la gerencia con esto</div>',
                    unsafe_allow_html=True)
        r1, r2, r3, r4 = st.columns(4)
        with r1:
            st.markdown(
                f'<div class="reco"><div class="num">{pp(max_demo, 0)}</div><div class="tit">No segmentar la campaña por ingreso o edad</div>'
                f'<div class="txt">La brecha demográfica más grande es de {pp(max_demo)}. Por ingreso, la cancelación va de '
                f'{pct(t_ing["tasa"].min())} a {pct(t_ing["tasa"].max())}: llamar a "los de menos ingresos" es gastar en '
                f'clientes que cancelan igual que el resto.</div></div>', unsafe_allow_html=True)
        with r2:
            st.markdown(
                f'<div class="reco"><div class="num">{pct(t_alerta, 0)}</div><div class="tit">Activar la alerta temprana cada trimestre</div>'
                f'<div class="txt">Clientes con caída de uso bajo 0.6 y 3 o más contactos: {mil(alerta_def.sum())} '
                f'personas, de las que cancela el {pct(t_alerta)}. Concentran el {pct(capta_def)} de todas las '
                f'cancelaciones. Son la lista prioritaria del equipo de retención.</div></div>', unsafe_allow_html=True)
        with r3:
            st.markdown(
                f'<div class="reco"><div class="num">{pct(cont3, 0)}</div><div class="tit">Tratar el tercer contacto como una alarma</div>'
                f'<div class="txt">Con 3 o más contactos al año cancela el {pct(cont3)}, frente a {pct(cont0)} con 0 o 1. '
                f'Cada contacto repetido es un reclamo sin resolver: al tercero, que llame un ejecutivo de retención y '
                f'no el call center.</div></div>', unsafe_allow_html=True)
        with r4:
            st.markdown(
                f'<div class="reco"><div class="num">{pct(t_sinuso, 0)}</div><div class="tit">Reactivar las tarjetas guardadas</div>'
                f'<div class="txt">{mil(n_sinuso)} clientes tienen la tarjeta sin usar crédito, y de ellos cancela el '
                f'{pct(t_sinuso)}, frente a {pct(tasa)} en promedio. Un beneficio por volver a usarla (cashback, '
                f'meses sin intereses) cuesta menos que ganar un cliente nuevo.</div></div>', unsafe_allow_html=True)
        st.write("")
        st.caption("Todas las cifras se recalculan con los filtros de la barra lateral.")
    else:
        st.info("Con estos filtros no hay suficientes grupos para comparar factores. Amplía los filtros.")

# -------------------------------------------------------------
# 8. Fuentes y uso de IA (al final de la barra lateral)
# -------------------------------------------------------------
with st.sidebar.expander("Fuentes y uso de IA"):
    st.markdown(
        "**Datos:** Sakshigoyal7. (s.f.). *Credit card customers* [Conjunto de datos]. Kaggle. "
        "https://www.kaggle.com/datasets/sakshigoyal7/credit-card-customers")
    st.markdown(
        "**IA:** Anthropic. (2026). *Claude* [Modelo de lenguaje grande]. https://claude.ai")
    st.markdown(
        "**Uso de la IA:** nos ayudó a escribir el código de Streamlit y de los gráficos de Plotly. "
        "El grupo revisó que cada cifra coincida con los datos y que cada título diga lo que muestra su gráfico.")
    st.markdown(
        "**Clase:** Nájera, J. F. (2026). *Datos, gráficos y fuentes* [Diapositivas de clase]. ADM-3083 "
        "Herramientas y Visualización, Universidad San Francisco de Quito.")
