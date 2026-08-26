# AI Neonatal Monitoring System — Software-First Prototype

Educational / research prototype only. **Not** a clinically validated
medical device and not for real neonatal care. Simulator values and
thresholds are for demonstration, not medical limits.

## What this is

A software-first implementation of the project guide:
virtual sensors → CSV logging → safety rules → AI anomaly detection →
Streamlit dashboard → virtual actuators. It's built to later swap the
virtual sensors for real ESP32 hardware without touching the safety
engine, AI model, or dashboard.

## Project structure

```
NeonatalMonitor/
├── app.py                  # Streamlit dashboard
├── simulator.py             # Generates + logs synthetic sensor data
├── train_model.py           # Trains the anomaly detection model
├── requirements.txt
├── simulator/sensors.py     # Virtual sensor value generation
├── safety/rules.py          # Rule-based safety engine
├── ai/anomaly.py            # Isolation Forest anomaly detector
├── ai/model.pkl             # Saved model (created after training)
├── control/actuators.py     # Virtual heater/fan/humidifier/alarm logic
├── data/sensor_data.csv     # Logged readings (created on first run)
└── tests/                   # pytest test suite
```

## Setup

```bash
python --version
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux

pip install -r requirements.txt
```

## Run it

**Terminal 1 — start the simulator** (generates and logs data on a
repeating NORMAL → WARNING → CRITICAL → RECOVERY cycle):

```bash
python simulator.py
```

**Terminal 2 — start the dashboard**, after the simulator has been
running for a few seconds:

```bash
python -m streamlit run app.py
```

Open the URL Streamlit prints (usually `http://localhost:8501`).

**Optional — train the AI anomaly model** once you have a couple
minutes of logged data (needs at least ~20 NORMAL rows):

```bash
python train_model.py
```

Then restart the dashboard — it will pick up `ai/model.pkl`
automatically and show an AI anomaly score alongside the rule-based
status.

## Run the tests

```bash
pip install pytest
pytest
```

## Roadmap (matches the project guide)

1. Virtual sensors ✅
2. CSV logging ✅
3. Scenario engine ✅
4. Streamlit dashboard ✅
5. Safety engine ✅
6. Virtual actuators ✅
7. AI anomaly model ✅ (train with `train_model.py`)
8. Sensor fusion (rules + AI) ✅ (`safety.rules.fuse_with_ai`)
9. ESP32 hardware migration — see the pin map in the project guide;
   swap `simulator/sensors.py` for real sensor reads over serial/Wi-Fi
   without changing `safety/`, `ai/`, or `app.py`.
10. Cloud / remote monitoring (Firebase / Blynk) — not yet implemented.

## Next steps to extend

- Add `notify/` module for emergency notifications (email/SMS/webhook)
  on CRITICAL state.
- Persist event history to a separate `events.csv` for audit/logging.
- Add rolling-average and rate-of-change features to `ai/anomaly.py`
  for richer anomaly detection.
- Add authentication before exposing the dashboard beyond localhost.
