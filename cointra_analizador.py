import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from io import BytesIO

# Configuración de página
st.set_page_config(page_title="Dashboard Experto Excel", layout="wide")

st.title("📊 Dashboard de Análisis de Datos")

# 1. Carga de Archivo Excel
uploaded_file = st.file_uploader("Carga tu archivo Excel", type=["xlsx", "xls"])

if uploaded_file:
    df = pd.read_excel(uploaded_file)
    
    # Sidebar para Filtros y Agregación
    st.sidebar.header("Configuraciones")
    
    # Selector de Función de Agregación
    agg_func = st.sidebar.selectbox(
        "Función de Agregación",
        ["Sumar", "Promedio", "Recuento", "Máximo", "Mínimo"]
    )
    agg_map = {
        "Sumar": "sum", "Promedio": "mean", 
        "Recuento": "count", "Máximo": "max", "Mínimo": "min"
    }

    # Selección de Variables
    all_columns = df.columns.tolist()
    cat_col = st.sidebar.selectbox("Selecciona Variable Categórica (Eje Y/Etiquetas)", all_columns)
    num_col = st.sidebar.selectbox("Selecciona Variable Numérica (Valores)", all_columns)

    # Slider para Filtrar por Rango de Valores (Variable Numérica)
    min_val, max_val = float(df[num_col].min()), float(df[num_col].max())
    range_filter = st.sidebar.slider("Filtrar por rango de valores", min_val, max_val, (min_val, max_val))

    # Filtrado de Datos
    df_filtered = df[(df[num_col] >= range_filter[0]) & (df[num_col] <= range_filter[1])]
    
    # Agregación de datos para los gráficos
    df_grouped = df_filtered.groupby(cat_col)[num_col].agg(agg_map[agg_func]).reset_index()
    df_grouped = df_grouped.sort_values(by=num_col, ascending=False)
    total_val = df_grouped[num_col].sum()

    # --- FUNCIONES DE EXPORTACIÓN ---
    def get_image_download_link(fig, format="pdf"):
        img_bytes = fig.to_image(format=format)
        return img_bytes

    # --- RENDERIZADO DE GRÁFICOS ---

    # 1. Gráfico de Barras Horizontales (Top 10)
    st.subheader("📈 Top 10: Barras Horizontales")
    df_bar = df_grouped.head(10).copy()
    df_bar['pct'] = (df_bar[num_col] / total_val * 100).round(2)
    
    fig_bar = px.bar(
        df_bar, x=num_col, y=cat_col, orientation='h',
        text=df_bar.apply(lambda x: f"{x[num_col]} ({x['pct']}%)", axis=1),
        title=f"{agg_func} de {num_col} por {cat_col}"
    )
    fig_bar.update_traces(textposition='inside')
    
    col1, col2 = st.columns([2, 1])
    with col1:
        st.plotly_chart(fig_bar, use_container_width=True)
        st.download_button("Descargar Barras (PDF)", get_image_download_link(fig_bar), "barras.pdf")
    with col2:
        st.write("Tabla de Datos (Top 10)")
        st.dataframe(df_bar)

    # 2. Gráfico de Líneas con Marcadores (Top 10)
    st.subheader("📉 Top 10: Evolución/Tendencia")
    df_line = df_grouped.head(10).copy()
    df_line['pct'] = (df_line[num_col] / total_val * 100).round(2)
    
    fig_line = px.line(df_line, x=cat_col, y=num_col, markers=True, title="Tendencia con Porcentajes")
    fig_line.update_traces(text=df_line['pct'].astype(str) + '%', textposition="top center", mode="lines+markers+text")
    
    col3, col4 = st.columns([2, 1])
    with col3:
        st.plotly_chart(fig_line, use_container_width=True)
        st.download_button("Descargar Líneas (PNG)", get_image_download_link(fig_line, "png"), "lineas.png")
    with col4:
        st.write("Tabla de Datos (Tendencia)")
        st.dataframe(df_line)

    # 3. Gráfico de Pie (Últimos 5)
    st.subheader("🍰 Últimos 5: Distribución")
    df_pie = df_grouped.tail(5)
    
    fig_pie = px.pie(df_pie, names=cat_col, values=num_col, title="Participación de los menores valores")
    
    col5, col6 = st.columns([2, 1])
    with col5:
        st.plotly_chart(fig_pie, use_container_width=True)
        st.download_button("Descargar Pie (PDF)", get_image_download_link(fig_pie), "pie.pdf")
    with col6:
        st.write("Tabla de Datos (Bottom 5)")
        st.dataframe(df_pie)

else:
    st.info("Por favor, carga un archivo de Excel para comenzar el análisis.")
