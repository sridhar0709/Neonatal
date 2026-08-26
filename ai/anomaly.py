"""
Isolation Forest based anomaly detector.
Trains on NORMAL-scenario rows from the logged CSV and scores new readings.
"""

import os
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

FEATURES = [
    "heart_rate", "spo2", "body_temperature",
    "incubator_temperature", "humidity",
]

MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.pkl")


def train_from_csv(csv_path: str, contamination: float = 0.05):
    """Train an Isolation Forest on NORMAL rows in the given CSV and save it."""
    df = pd.read_csv(csv_path)
    df = df.dropna(subset=FEATURES)
    normal_df = df[df["scenario"] == "NORMAL"]
    if len(normal_df) < 20:
        raise ValueError(
            f"Not enough NORMAL rows to train (found {len(normal_df)}, need >= 20). "
            "Run the simulator longer first."
        )
    model = IsolationForest(
        n_estimators=200,
        contamination=contamination,
        random_state=42,
    )
    model.fit(normal_df[FEATURES])
    joblib.dump(model, MODEL_PATH)
    return model


def load_model():
    if not os.path.exists(MODEL_PATH):
        return None
    return joblib.load(MODEL_PATH)


def score_reading(reading: dict, model=None):
    """
    Return (is_anomaly: bool, score: float) for a single reading dict.
    Lower score = more anomalous (raw Isolation Forest convention).
    Returns (False, None) if no model is available or fields are missing.
    """
    if model is None:
        model = load_model()
    if model is None:
        return False, None
    if any(reading.get(f) is None for f in FEATURES):
        return False, None

    x = np.array([[reading[f] for f in FEATURES]])
    pred = model.predict(x)[0]        # 1 = normal, -1 = anomaly
    score = model.decision_function(x)[0]
    return (pred == -1), round(float(score), 4)
