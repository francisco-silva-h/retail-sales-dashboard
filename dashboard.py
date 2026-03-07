import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px

# Cargar datos
df = pd.read_csv("dataset_ventas_retail.csv")

# Convertir fechas
df["fecha"] = pd.to_datetime(df["fecha"])

# Título
st.title("📊 Dashboard de Ventas Retail")

# Filtro de región
st.sidebar.header("Filtros")

region = st.sidebar.multiselect(
    "Selecciona región",
    options=df["region"].unique(),
    default=df["region"].unique()
)

producto = st.sidebar.multiselect(
    "Seleccionar producto",
    df["producto"].unique(),
    default=df["producto"].unique()
)

df_filtrado = df[
    (df["region"].isin(region)) &
    (df["producto"].isin(producto))
]

# Filtrar datos
df_filtrado = df[df["region"].isin(region)]

# KPI Principales
st.subheader("Indicadores clave")

col1, col2, col3 = st.columns(3)

ingresos_totales = df_filtrado["ingresos"].sum()
ganancia_total = df_filtrado["ganancia"].sum()
margen_total = (ganancia_total / ingresos_totales) * 100

col1.metric("Ingresos totales", f"${ingresos_totales:,.0f}")
col2.metric("Ganancia total", f"${ganancia_total:,.0f}")
col3.metric("Margen promedio", f"{margen_total:.2f}%")

# Pareto de ganancias por producto
st.subheader("Análisis de Pareto (80/20)")

ganancia_producto = (
    df_filtrado.groupby("producto")["ganancia"]
    .sum()
    .sort_values(ascending=False)
)

porcentaje = ganancia_producto / ganancia_producto.sum() * 100
pareto = porcentaje.cumsum()

fig, ax1 = plt.subplots()

# Barras
ganancia_producto.plot(kind="bar", ax=ax1)

ax1.set_ylabel("Ganancia")
ax1.set_xlabel("Producto")

# Línea acumulada
ax2 = ax1.twinx()
pareto.plot(color="red", marker="o", ax=ax2)

ax2.set_ylabel("Porcentaje acumulado")
ax2.axhline(80, color="green", linestyle="--")

st.pyplot(fig)

# Ganancia por producto
st.subheader("Ganancia por producto")

ganancia_producto = df_filtrado.groupby("producto")["ganancia"].sum().sort_values()

fig, ax = plt.subplots()
ganancia_producto.plot(kind="barh", ax=ax)

st.pyplot(fig)

# Ingresos por región
st.subheader("Ingresos por región")

ingresos_region = df_filtrado.groupby("region")["ingresos"].sum()

fig2, ax2 = plt.subplots()
ingresos_region.plot(kind="bar", ax=ax2)

st.pyplot(fig2)

# Tendencia mensual
st.subheader("Tendencia de ingresos")

df_filtrado["mes"] = df_filtrado["fecha"].dt.to_period("M")

ventas_mes = df_filtrado.groupby("mes")["ingresos"].sum()

fig3, ax3 = plt.subplots()
ventas_mes.plot(marker="o", ax=ax3)

st.pyplot(fig3)

# Tabla de datos
st.subheader("Datos")

st.dataframe(df_filtrado)

# Mapa de calor
st.subheader("Mapa de calor: Ganancia por región y producto")

tabla_heatmap = pd.pivot_table(
    df_filtrado,
    values="ganancia",
    index="producto",
    columns="region",
    aggfunc="sum"
)

fig_heatmap = px.imshow(
    tabla_heatmap,
    text_auto=True,
    color_continuous_scale="Blues",
    aspect="auto",
    labels=dict(color="Ganancia")
)

st.plotly_chart(fig_heatmap, use_container_width=True)

# Insights del negocio
st.subheader("Insights del negocio")

producto_top = (
    df_filtrado.groupby("producto")["ganancia"]
    .sum()
    .idxmax()
)

region_top = (
    df_filtrado.groupby("region")["ganancia"]
    .sum()
    .idxmax()
)

margen_producto = (
    df_filtrado.groupby("producto")
    .apply(lambda x: x["ganancia"].sum() / x["ingresos"].sum() * 100)
)

producto_mejor_margen = margen_producto.idxmax()

st.write(f"📈 Producto más rentable: **{producto_top}**")
st.write(f"🌎 Región más rentable: **{region_top}**")
st.write(f"💰 Producto con mejor margen: **{producto_mejor_margen}**")

