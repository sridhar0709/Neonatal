"""
Streamlit dashboard for the AI Neonatal Monitoring prototype.

Run the simulator in one terminal:
    python simulator.py

Then run this dashboard in another terminal:
    python -m streamlit run app.py
"""

import os
import time

import pandas as pd
import streamlit as st

from safety import rules
from ai import anomaly
from control import actuators

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
CSV_PATH = os.path.join(DATA_DIR, "sensor_data.csv")

st.set_page_config(page_title="AI Neonatal Monitoring System", layout="wide")

st.title("🍼 AI Neonatal Monitoring System")
st.caption("Educational / research prototype — NOT a clinically validated medical device.")

REFRESH_SECONDS = 2


def load_data():
    if not os.path.exists(CSV_PATH):
        return None
    df = pd.read_csv(CSV_PATH)
    if df.empty:
        return None
    return df


df = load_data()

if df is None:
    st.warning(
        "No sensor data yet. Run `python simulator.py` in a separate terminal "
        "to start generating readings."
    )
    st.stop()

latest = df.iloc[-1].to_dict()
# Convert NaN -> None so downstream logic treats missing values consistently
for k, v in latest.items():
    if isinstance(v, float) and pd.isna(v):
        latest[k] = None

# --- Safety evaluation ---
rule_state, flags = rules.evaluate(latest)

model = anomaly.load_model()
is_anomaly, ai_score = anomaly.score_reading(latest, model=model)
final_state = rules.fuse_with_ai(rule_state, is_anomaly)

# --- Actuators ---
actuator_state = actuators.compute_actuator_state(latest, final_state)

# --- Top metric cards ---
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Heart Rate", f"{latest['heart_rate']} bpm" if latest["heart_rate"] is not None else "—")
c2.metric("SpO2", f"{latest['spo2']} %" if latest["spo2"] is not None else "—")
c3.metric("Body Temp", f"{latest['body_temperature']} °C" if latest["body_temperature"] is not None else "—")
c4.metric("Incubator Temp", f"{latest['incubator_temperature']} °C" if latest["incubator_temperature"] is not None else "—")
c5.metric("Humidity", f"{latest['humidity']} %" if latest["humidity"] is not None else "—")

st.divider()

status_col, ai_col = st.columns(2)
with status_col:
    color = {"NORMAL": "green", "WARNING": "orange", "CRITICAL": "red", "SENSOR ERROR": "gray"}
    st.markdown(f"### Status: :{color.get(final_state, 'gray')}[{final_state}]")
    st.markdown(f"**Scenario (simulated):** {latest.get('scenario', '—')}")
    if flags:
        st.markdown("**Flags:**")
        for f in flags:
            st.markdown(f"- {f}")

with ai_col:
    if model is None:
        st.info("AI model not trained yet. Run `python train_model.py` after collecting some NORMAL data.")
    else:
        st.markdown(f"**AI anomaly score:** {ai_score}")
        st.markdown(f"**AI flags anomaly:** {'Yes' if is_anomaly else 'No'}")

st.divider()

st.subheader("Live Graphs")
graph_df = df.tail(200).copy()
graph_df["timestamp"] = pd.to_datetime(graph_df["timestamp"])
graph_df = graph_df.set_index("timestamp")
st.line_chart(graph_df[["heart_rate", "spo2"]])
st.line_chart(graph_df[["body_temperature", "incubator_temperature", "humidity"]])

st.divider()

st.subheader("Actuators")
a1, a2, a3, a4 = st.columns(4)
a1.metric("Heater", "ON" if actuator_state["heater"] else "OFF")
a2.metric("Fan", "ON" if actuator_state["fan"] else "OFF")
a3.metric("Humidifier", "ON" if actuator_state["humidifier"] else "OFF")
a4.metric("Alarm", "ON 🚨" if actuator_state["alarm"] else "OFF")

st.divider()

st.subheader("Recent Events")
st.dataframe(df.tail(15).iloc[::-1], use_container_width=True)

time.sleep(REFRESH_SECONDS)
st.rerun()
