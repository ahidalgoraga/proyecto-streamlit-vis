import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.title("📈 Evolución temporal")

@st.cache_data
def load_data():
    y = pd.read_excel("datos/datosVIS.xlsx")
    y = y.dropna(subset=["Entity", "Year"])
    y["Year"] = y["Year"].astype(int)
    return y


y = load_data()

paises_validos = y["Entity"].unique()

paises = st.multiselect(
    "Selecciona países",
    sorted(paises_validos),
    default=['España', 'Francia']
)

metric = st.selectbox(
    "Variable",
    ["Life expectancy", "PIB", "PPC", "Poblacion"]
)

df = y[y["Entity"].isin(paises)]

fig, ax = plt.subplots()

for p in paises:
    d = df[df["Entity"] == p].sort_values("Year")
    ax.plot(d["Year"], d[metric], label=p)

ax.set_title(f"Evolución de {metric}")
ax.set_xlabel("Año")
ax.set_ylabel(metric)
ax.legend()

st.pyplot(fig)