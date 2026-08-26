"""
Runs the scenario engine and continuously appends synthetic sensor
readings to data/sensor_data.csv.

Usage:
    python simulator.py                 # run forever, 1 reading/second
    python simulator.py --interval 0.5  # faster
    python simulator.py --limit 200     # stop after 200 rows (good for demos/tests)
"""

import argparse
import csv
import os
import time
from datetime import datetime

from simulator.sensors import generate_reading

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
CSV_PATH = os.path.join(DATA_DIR, "sensor_data.csv")

FIELDNAMES = [
    "timestamp", "scenario", "heart_rate", "spo2",
    "body_temperature", "incubator_temperature", "humidity",
]

# Scenario cycle: NORMAL -> WARNING -> CRITICAL -> RECOVERY -> NORMAL -> ...
CYCLE = [
    ("NORMAL", 10),
    ("WARNING", 5),
    ("CRITICAL", 5),
    ("RECOVERY", 8),
]


def ensure_csv():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(CSV_PATH):
        with open(CSV_PATH, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            writer.writeheader()


def append_row(row: dict):
    with open(CSV_PATH, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writerow(row)


def run(interval: float, limit: int | None):
    ensure_csv()
    count = 0
    print(f"Logging to {CSV_PATH} every {interval}s. Ctrl+C to stop.")
    try:
        while True:
            for scenario, n_steps in CYCLE:
                for step in range(n_steps):
                    if scenario == "RECOVERY":
                        fraction = (step + 1) / n_steps
                        reading = generate_reading(scenario, recovery_fraction=fraction)
                    else:
                        reading = generate_reading(scenario)

                    row = {
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "scenario": scenario,
                        **reading,
                    }
                    append_row(row)
                    print(row)

                    count += 1
                    if limit and count >= limit:
                        print(f"Reached limit of {limit} rows. Stopping.")
                        return

                    time.sleep(interval)
    except KeyboardInterrupt:
        print("\nSimulator stopped.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Neonatal monitor virtual sensor simulator")
    parser.add_argument("--interval", type=float, default=1.0, help="Seconds between readings")
    parser.add_argument("--limit", type=int, default=None, help="Stop after N rows (optional)")
    args = parser.parse_args()
    run(args.interval, args.limit)
