import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime, timedelta

# CONFIGURAZIONE BASE DELLA PAGINA
st.set_page_config(page_title="RAEE-Volution Dashboard", layout="wide")

# =====================================================
# FUNZIONE: GENERA DATI SIMULATI (10 nodi multisensore)
# =====================================================
def genera_dati_simulati(n_nodi=10, ore=72, freq_min=15, seed=42):
    np.random.seed(seed)
    end_time = datetime.now()
    start_time = end_time - timedelta(hours=ore)
    date_range = pd.date_range(start=start_time, end=end_time, freq=f"{freq_min}min")

    records = []

    for i in range(1, n_nodi + 1):
        nodo = f"Nodo_{i}"

        base_noise = np.random.uniform(50, 70)
        base_lux = np.random.uniform(300, 800)
        base_temp = np.random.uniform(18, 28)
        base_traffic = np.random.uniform(20, 80)

        for ts in date_range:
            hour = ts.hour

            noise = base_noise + np.random.normal(0, 3) + (5 if hour in [8, 9, 18, 19] else 0)
            lux = base_lux + np.random.normal(0, 100) if 7 <= hour <= 18 else np.random.uniform(0, 50)
            temp = base_temp + 4 * np.sin((hour / 24) * 2 * np.pi) + np.random.normal(0, 0.5)

            traffic = base_traffic * (
                1.3 if (7 <= hour <= 9 or 17 <= hour <= 20)
                else 0.3 if hour <= 5
                else 0.6
            )

            records.append({
                "timestamp": ts,
                "node_id": nodo,
                "Leq_dB": max(30, noise),
                "Lux": max(0, lux),
                "Temp_C": temp,
                "Traffic_veh_h": max(0, traffic),
            })

    return pd.DataFrame.from_records(records)


# 🔄 GENERA I DATI
df = genera_dati_simulati()

# ======================
# 🎛️ SIDEBAR FILTRI
# ======================
st.sidebar.title("⚙️ Filtri Dashboard")

min_date = df["timestamp"].min().date()
max_date = df["timestamp"].max().date()

date_range = st.sidebar.date_input("Intervallo date", (min_date, max_date))

if isinstance(date_range, tuple):
    start_date, end_date = date_range
else:
    start_date = end_date = date_range

nodes = ["Tutti"] + sorted(df["node_id"].unique())
selected_node = st.sidebar.selectbox("Nodo multisensore", nodes)

noise_threshold = st.sidebar.slider("Soglia rumore (dB)", 40, 90, 65)

mask = (df["timestamp"].dt.date >= start_date) & (df["timestamp"].dt.date <= end_date)
df_filtered = df.loc[mask]

if selected_node != "Tutti":
    df_filtered = df_filtered[df_filtered["node_id"] == selected_node]


# ============================
# 🧭 TITOLO E KPI
# ============================
st.title("🌍 RAEE-Volution | Urban ReLife Dashboard")

if not df_filtered.empty:
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Rumore medio", f"{df_filtered['Leq_dB'].mean():.1f} dB")
    col2.metric("Temperatura media", f"{df_filtered['Temp_C'].mean():.1f} °C")
    col3.metric("Luminosità media", f"{df_filtered['Lux'].mean():.0f} lux")
    col4.metric("Traffico medio", f"{df_filtered['Traffic_veh_h'].mean():.0f} veic/h")
else:
    st.warning("Nessun dato disponibile per i filtri selezionati.")


# ============================
# 📈 GRAFICI PRINCIPALI
# ============================

st.subheader("📊 Andamento Rumore (Leq dB)")
fig = px.line(df_filtered, x="timestamp", y="Leq_dB", color="node_id")
st.plotly_chart(fig, use_container_width=True)

st.subheader("💡 Andamento Luminosità")
fig = px.line(df_filtered, x="timestamp", y="Lux", color="node_id")
st.plotly_chart(fig, use_container_width=True)

st.subheader("🌡️ Andamento Temperatura")
fig = px.line(df_filtered, x="timestamp", y="Temp_C", color="node_id")
st.plotly_chart(fig, use_container_width=True)

st.subheader("🚗 Andamento Traffico")
fig = px.line(df_filtered, x="timestamp", y="Traffic_veh_h", color="node_id")
st.plotly_chart(fig, use_container_width=True)


# ============================
# 📄 TABELLA DATI
# ============================
st.subheader("📄 Dati Grezzi")
st.dataframe(df_filtered)