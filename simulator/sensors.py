"""
Virtual sensor generator for the AI Neonatal Monitoring prototype.
Produces synthetic vitals for a given scenario state.

Scenarios: NORMAL, WARNING, CRITICAL, RECOVERY, SENSOR_ERROR
"""

import random

# Reference "normal" ranges for demonstration only.
# These are NOT validated clinical thresholds.
NORMAL_RANGES = {
    "heart_rate": (120, 160),          # bpm
    "spo2": (95, 100),                 # %
    "body_temperature": (36.5, 37.5),  # C
    "incubator_temperature": (36.0, 37.0),  # C
    "humidity": (50, 60),              # %
}


def _jitter(value, spread):
    return round(value + random.uniform(-spread, spread), 2)


def generate_normal():
    return {
        "heart_rate": round(random.uniform(*NORMAL_RANGES["heart_rate"]), 1),
        "spo2": round(random.uniform(*NORMAL_RANGES["spo2"]), 1),
        "body_temperature": round(random.uniform(*NORMAL_RANGES["body_temperature"]), 2),
        "incubator_temperature": round(random.uniform(*NORMAL_RANGES["incubator_temperature"]), 2),
        "humidity": round(random.uniform(*NORMAL_RANGES["humidity"]), 1),
    }


def generate_warning():
    """Single mild deviation - simulates an early / borderline anomaly."""
    reading = generate_normal()
    field = random.choice(list(reading.keys()))
    if field == "spo2":
        reading[field] = round(random.uniform(90, 94), 1)
    elif field == "heart_rate":
        reading[field] = round(random.choice([
            random.uniform(160, 180), random.uniform(95, 119)
        ]), 1)
    elif field == "body_temperature":
        reading[field] = round(random.choice([
            random.uniform(37.6, 38.2), random.uniform(35.5, 36.4)
        ]), 2)
    else:
        reading[field] = _jitter(reading[field], 3)
    return reading


def generate_critical():
    """Multiple severe deviations - simulates a critical event."""
    reading = generate_normal()
    reading["spo2"] = round(random.uniform(70, 88), 1)
    reading["heart_rate"] = round(random.choice([
        random.uniform(180, 220), random.uniform(60, 94)
    ]), 1)
    reading["body_temperature"] = round(random.choice([
        random.uniform(38.3, 39.5), random.uniform(34.5, 35.4)
    ]), 2)
    return reading


def generate_recovery(step_fraction):
    """
    Blend a critical-ish reading toward normal as step_fraction goes 0 -> 1.
    Used to simulate the RECOVERY scenario trending back to NORMAL.
    """
    crit = generate_critical()
    norm = generate_normal()
    blended = {}
    for key in crit:
        blended[key] = round(
            crit[key] + (norm[key] - crit[key]) * step_fraction, 2
        )
    return blended


def generate_sensor_error():
    """Randomly null out one or more fields to simulate a faulty sensor."""
    reading = generate_normal()
    n_missing = random.choice([1, 1, 2])
    fields = random.sample(list(reading.keys()), n_missing)
    for f in fields:
        reading[f] = None
    return reading


def generate_reading(scenario, recovery_fraction=0.5):
    if scenario == "NORMAL":
        return generate_normal()
    if scenario == "WARNING":
        return generate_warning()
    if scenario == "CRITICAL":
        return generate_critical()
    if scenario == "RECOVERY":
        return generate_recovery(recovery_fraction)
    if scenario == "SENSOR_ERROR":
        return generate_sensor_error()
    raise ValueError(f"Unknown scenario: {scenario}")
