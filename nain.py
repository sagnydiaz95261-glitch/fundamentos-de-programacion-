
import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# 1. CONFIGURACIÓN
# ==========================================

st.set_page_config(
    page_title="Dashboard de Estudiantes",
    page_icon="🎓",
    layout="wide"
)

# Paleta institucional
ROSA = "#CB7087"
ROSA_MEDIO = "#EDBECA"
ROSA_CLARO = "#FFD6DC"
CREMA = "#FFF1E4"
BLANCO = "#FFFFFF"
TEXTO = "#563D46"

# ==========================================
# 2. ESTILOS CSS
# ==========================================

st.markdown(f"""
<style>

.stApp {{
    background-color: {CREMA};
}}

[data-testid="stSidebar"] {{
    background-color: {ROSA_CLARO};
}}

h1, h2, h3 {{
    color: {TEXTO};
    font-weight: 700;
}}

p {{
    color: {TEXTO};
}}

[data-testid="stMetric"] {{
    background-color: {BLANCO};
    border: 1px solid {ROSA_MEDIO};
    padding: 20px;
    border-radius: 15px;
    box-shadow: 0px 3px 10px rgba(203,112,135,0.10);
}}

[data-testid="stMetricLabel"] {{
    color: {TEXTO};
    font-weight: 600;
}}

[data-testid="stMetricValue"] {{
    color: {ROSA};
    font-weight: 700;
}}

.stTabs [data-baseweb="tab-list"] {{
    gap: 12px;
}}

.stTabs [data-baseweb="tab"] {{
    background-color: {ROSA_CLARO};
    border-radius: 10px;
    padding: 12px 22px;
    color: {TEXTO};
    font-weight: 600;
}}

.stTabs [aria-selected="true"] {{
    background-color: {ROSA};
    color: white;
}}

div[data-testid="stExpander"] {{
    background-color: {BLANCO};
    border-radius: 12px;
    border: 1px solid {ROSA_MEDIO};
}}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. CARGA DE DATOS
# ==========================================

@st.cache_data
def cargar_datos():

    ruta = (
        "database/Estudiantes_Matriculados_en_"
        "Programas_Académicos_-_Institución_"
        "Universitaria_Colegio_Mayor_de_Antioquia_20261126.csv"
    )

    datos = pd.read_csv(ruta)

    columnas = [
        "TIPO INSCRIPCION",
        "PROGRAMA",
        "SEXO BIOLOGICO"
    ]

    for col in columnas:
        datos[col] = datos[col].astype("string").str.strip()

    return datos, columnas


df, columnas_filtro = cargar_datos()


# ==========================================
# 4. ENCABEZADO
# ==========================================

st.markdown(
    f"""
    <div style="
        background: linear-gradient(100deg, {ROSA}, {ROSA_MEDIO});
        padding: 28px;
        border-radius: 18px;
        margin-bottom: 25px;
    ">
        <h1 style="color:white; margin:0;">
            🎓 Dashboard de Estudiantes Matriculados
        </h1>
        <p style="color:white; margin-top:8px; font-size:16px;">
            Institución Universitaria Colegio Mayor de Antioquia
        </p>
    </div>
    """,
    unsafe_allow_html=True
)


# ==========================================
# 5. FILTROS INTERRELACIONADOS
# ==========================================

st.sidebar.markdown(
    f"""
    <h2 style="color:{TEXTO};">
        🔎 Filtros de búsqueda
    </h2>
    <p style="color:{TEXTO};">
        Personaliza la información del dashboard.
    </p>
    """,
    unsafe_allow_html=True
)

filtros = {}

for columna in columnas_filtro:

    df_opciones = df.copy()

    for otra_columna, seleccion in filtros.items():

        if seleccion:
            df_opciones = df_opciones[
                df_opciones[otra_columna].isin(seleccion)
            ]

    opciones = sorted(
        df_opciones[columna].dropna().unique().tolist()
    )

    filtros[columna] = st.sidebar.multiselect(
        columna,
        options=opciones,
        key=f"filtro_{columna}"
    )


# ==========================================
# 6. APLICAR FILTROS
# ==========================================

df_filtrado = df.copy()

for columna, seleccion in filtros.items():

    if seleccion:
        df_filtrado = df_filtrado[
            df_filtrado[columna].isin(seleccion)
        ]


# ==========================================
# 7. INDICADORES GENERALES
# ==========================================

st.subheader("📊 Resumen general")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Total de estudiantes",
        f"{len(df_filtrado):,}"
    )

with col2:
    st.metric(
        "Programas académicos",
        f"{df_filtrado['PROGRAMA'].nunique():,}"
    )

with col3:
    st.metric(
        "Tipos de inscripción",
        f"{df_filtrado['TIPO INSCRIPCION'].nunique():,}"
    )

st.markdown("---")


# ==========================================
# 8. FUNCIÓN PARA CREAR GRÁFICOS
# ==========================================

def grafico_categoria(data, columna, titulo):

    resumen = (
        data[columna]
        .dropna()
        .value_counts()
        .reset_index()
    )

    resumen.columns = [columna, "Cantidad"]

    if resumen.empty:
        st.warning("No hay datos disponibles para esta selección.")
        return

    # Calcular porcentajes
    resumen["Porcentaje"] = (
        resumen["Cantidad"] / resumen["Cantidad"].sum() * 100
    )

    # Ordenar de mayor a menor
    resumen = resumen.sort_values(
        "Cantidad",
        ascending=True
    )

    fig = px.bar(
        resumen,
        x="Cantidad",
        y=columna,
        orientation="h",
        text="Cantidad",
        color="Cantidad",
        color_continuous_scale=[
            ROSA_CLARO,
            ROSA_MEDIO,
            ROSA
        ],
        custom_data=["Porcentaje"],
        title=titulo
    )

    fig.update_traces(
        texttemplate="%{x:,}",
        textposition="outside",
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Cantidad: %{x:,}<br>"
            "Participación: %{customdata[0]:.1f}%"
            "<extra></extra>"
        ),
        marker_line_width=0
    )

    fig.update_layout(
        height=max(400, len(resumen) * 42),
        template="plotly_white",
        paper_bgcolor=BLANCO,
        plot_bgcolor=BLANCO,
        font=dict(
            family="Arial",
            size=12,
            color=TEXTO
        ),
        title=dict(
            font=dict(size=19, color=TEXTO),
            x=0.02
        ),
        xaxis=dict(
            title="Cantidad de estudiantes",
            showgrid=True,
            gridcolor=CREMA,
            zeroline=False
        ),
        yaxis=dict(
            title="",
            showgrid=False
        ),
        coloraxis_showscale=False,
        margin=dict(l=15, r=55, t=70, b=35)
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ==========================================
# 9. PESTAÑAS POR CATEGORÍA
# ==========================================

st.subheader("📈 Análisis por categorías")

tab1, tab2, tab3 = st.tabs([
    "📌 Tipo de inscripción",
    "🎓 Programa académico",
    "👥 Sexo biológico"
])


# ------------------------------------------
# PESTAÑA 1: TIPO DE INSCRIPCIÓN
# ------------------------------------------

with tab1:

    st.markdown("### Tipo de inscripción")

    st.markdown(
        """
        <div style="
            background:#FFD6DC;
            padding:15px;
            border-radius:12px;
            margin-bottom:15px;
        ">
            <p style="margin:0;">
                Analiza cómo se distribuyen los estudiantes según
                su modalidad de inscripción y reconoce cuáles
                categorías tienen mayor participación.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    grafico_categoria(
        df_filtrado,
        "TIPO INSCRIPCION",
        "Distribución por tipo de inscripción"
    )


# ------------------------------------------
# PESTAÑA 2: PROGRAMA
# ------------------------------------------

with tab2:

    st.markdown("### Programa académico")

    st.markdown(
        """
        <div style="
            background:#EDBECA;
            padding:15px;
            border-radius:12px;
            margin-bottom:15px;
        ">
            <p style="margin:0;">
                Explora la distribución de estudiantes entre los
                diferentes programas académicos e identifica
                aquellos con mayor número de matriculados.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    grafico_categoria(
        df_filtrado,
        "PROGRAMA",
        "Distribución por programa académico"
    )


# ------------------------------------------
# PESTAÑA 3: SEXO BIOLÓGICO
# ------------------------------------------

with tab3:

    st.markdown("### Sexo biológico")

    st.markdown(
        """
        <div style="
            background:#FFF1E4;
            padding:15px;
            border-radius:12px;
            margin-bottom:15px;
        ">
            <p style="margin:0;">
                Observa la composición de la población estudiantil
                según el sexo biológico registrado y compara
                la participación de cada categoría.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    grafico_categoria(
        df_filtrado,
        "SEXO BIOLOGICO",
        "Distribución por sexo biológico"
    )


# ==========================================
# 10. TABLA OCULTA Y DESCARGA
# ==========================================

with st.expander("📋 Consultar tabla de datos filtrados"):

    st.dataframe(
        df_filtrado,
        use_container_width=True,
        height=400
    )

    st.download_button(
        "⬇️ Descargar datos filtrados",
        data=df_filtrado.to_csv(
            index=False
        ).encode("utf-8-sig"),
        file_name="estudiantes_filtrados.csv",
        mime="text/csv"
    )


# ==========================================
# 11. PIE DE PÁGINA
# ==========================================

st.markdown(
    f"""
    <div style="
        background:{ROSA_CLARO};
        padding:15px;
        border-radius:12px;
        text-align:center;
        margin-top:30px;
    ">
        <p style="margin:0; color:{TEXTO};">
            Dashboard de Estudiantes Matriculados |
            Institución Universitaria Colegio Mayor de Antioquia
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

