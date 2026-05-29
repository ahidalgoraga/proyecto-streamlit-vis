import streamlit as st
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px

st.title("📊 Comparaciones")

@st.cache_data
def load_data():
    x = gpd.read_file("datos/naturalearth_lowres.shp", engine="pyogrio")
    y = pd.read_excel("datos/datosVIS.xlsx")

    y = y.dropna(subset=["Entity", "Year"])
    y["Year"] = y["Year"].astype(int)

    y = y[y["Year"] <= 2024]

    return x, y


x, y = load_data()

iso_common = set(x["iso_a3"]).intersection(set(y["Code"]))

x = x[x["iso_a3"].isin(iso_common)].copy()
y = y[y["Code"].isin(iso_common)].copy()

years = sorted(y["Year"].unique())

year = st.selectbox(
    "Selecciona año",
    years,
    index=len(years) - 1
)

df = y[y["Year"] == year]

merged = x.merge(df, left_on="iso_a3", right_on="Code", how="inner")

merged = merged.dropna(subset=[
    "PIB",
    "PPC",
    "Life expectancy",
    "continent"
])

merged["continent"] = merged["continent"].astype(str)

st.subheader("🏆 Top 10 países")

metric = st.selectbox("Indicador", ["PIB", "PPC"])

top10 = merged.sort_values(metric, ascending=False).head(10)

fig, ax = plt.subplots(figsize=(8, 5))

sns.barplot(
    data=top10,
    y="name",
    x=metric,
    ax=ax
)

ax.set_title(f"Top 10 países por {metric} ({year})")
ax.set_xlabel(metric)
ax.set_ylabel("País")

ax.set_xscale("log")  

st.pyplot(fig)

st.subheader("🌍 Esperanza de vida vs PPC")

continents = sorted(merged["continent"].unique())

selected_continents = st.multiselect(
    "Filtrar continentes",
    continents,
    default=continents
)

scatter_df = merged[merged["continent"].isin(selected_continents)]
scatter_df = scatter_df.dropna(subset=["Life expectancy", "PPC"])

fig2 = px.scatter(
    scatter_df,
    x="Life expectancy",
    y="PPC",
    hover_name="Entity",
    color="continent",
    title="Esperanza de vida vs PPC"
)

fig2.add_hline(y=20000, line_dash="dash", line_color="red")

st.plotly_chart(fig2, use_container_width=True)