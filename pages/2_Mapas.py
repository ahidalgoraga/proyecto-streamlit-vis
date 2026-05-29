import streamlit as st
import geopandas as gpd
import pandas as pd
import folium
from streamlit_folium import st_folium
import numpy as np

st.title("🗺️ Mapas interactivos")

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

year = st.slider(
    "Selecciona año",
    int(y["Year"].min()),
    int(y["Year"].max()),
    2024
)

metric = st.selectbox(
    "Variable",
    ["Life expectancy", "PPC"]
)


df = y[y["Year"] == year]

merged = x.merge(df, left_on="iso_a3", right_on="Code", how="left")
merged["Life_fmt"] = merged["Life expectancy"].map(lambda x: f"{x:.2f}" if pd.notna(x) else "N/A")
merged["PPC_fmt"] = merged["PPC"].map(lambda x: f"${x:,.0f}" if pd.notna(x) else "N/A")

if metric not in merged.columns:
    st.error("La métrica no existe en el dataset")
    st.stop()

merged[metric] = pd.to_numeric(merged[metric], errors="coerce")

valid_data = merged.dropna(subset=[metric])

if valid_data.empty:
    st.warning("No hay datos para este año y variable")
    st.stop()


vals = valid_data[metric]

bins = list(np.linspace(vals.min(), vals.max(), 6))

m = folium.Map(location=[20, 0], zoom_start=2)

folium.Choropleth(
    geo_data=merged,
    data=valid_data,
    columns=["iso_a3", metric],
    key_on="feature.properties.iso_a3",
    fill_color="YlGnBu",
    fill_opacity=0.7,
    line_opacity=0.2,
    nan_fill_color="white",
    bins=bins,
    legend_name=f"{metric} ({year})"
).add_to(m)

no_data = merged[merged[metric].isna()]

if not no_data.empty:
    folium.GeoJson(
        no_data,
        style_function=lambda x: {
            "fillColor": "white",
            "color": "black",
            "weight": 0.5,
            "fillOpacity": 0,
            "dashArray": "5, 5"
        },
        tooltip=folium.GeoJsonTooltip(fields=["name"])
    ).add_to(m)

folium.GeoJson(
    valid_data,
    tooltip=folium.GeoJsonTooltip(
        fields=["name", "Life_fmt", "PPC_fmt"],
        aliases=[
            "País:",
            "Esperanza de vida:",
            "PPC:"
        ],
        localize=True
    )
).add_to(m)

st_folium(m, width=1000, height=600)