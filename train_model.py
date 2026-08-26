"""
Trains the Isolation Forest anomaly model from data/sensor_data.csv
and saves it to ai/model.pkl.

Run this after the simulator has produced at least a couple minutes
of data (so there are enough NORMAL rows to learn from):

    python train_model.py
"""

import os

from ai.anomaly import train_from_csv

CSV_PATH = os.path.join(os.path.dirname(__file__), "data", "sensor_data.csv")

if __name__ == "__main__":
    if not os.path.exists(CSV_PATH):
        raise SystemExit(
            "No data/sensor_data.csv found yet. Run simulator.py first."
        )
    model = train_from_csv(CSV_PATH)
    print("Model trained and saved to ai/model.pkl")
