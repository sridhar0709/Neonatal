"""
Rule-based safety engine.
Combines simple threshold checks into a risk state.
Thresholds here are illustrative/educational only - not clinical limits.
"""

THRESHOLDS = {
    "heart_rate": {"low": 100, "high": 180, "crit_low": 80, "crit_high": 200},
    "spo2": {"low": 92, "crit_low": 85},
    "body_temperature": {"low": 36.0, "high": 38.0, "crit_low": 35.0, "crit_high": 38.5},
    "incubator_temperature": {"low": 35.0, "high": 37.5},
    "humidity": {"low": 40, "high": 70},
}


def check_validity(reading: dict):
    """Return True if all required fields are present and numeric."""
    required = ["heart_rate", "spo2", "body_temperature",
                "incubator_temperature", "humidity"]
    for field in required:
        if reading.get(field) is None:
            return False
    return True


def evaluate(reading: dict):
    """
    Evaluate a single reading against safety thresholds.
    Returns (state, list_of_flags) where state in
    {"SENSOR ERROR", "NORMAL", "WARNING", "CRITICAL"}.
    """
    if not check_validity(reading):
        return "SENSOR ERROR", ["Missing or invalid sensor data"]

    flags = []
    critical = False

    hr = reading["heart_rate"]
    if hr <= THRESHOLDS["heart_rate"]["crit_low"] or hr >= THRESHOLDS["heart_rate"]["crit_high"]:
        flags.append(f"Heart rate critical: {hr} bpm")
        critical = True
    elif hr <= THRESHOLDS["heart_rate"]["low"] or hr >= THRESHOLDS["heart_rate"]["high"]:
        flags.append(f"Heart rate abnormal: {hr} bpm")

    spo2 = reading["spo2"]
    if spo2 <= THRESHOLDS["spo2"]["crit_low"]:
        flags.append(f"SpO2 critical: {spo2}%")
        critical = True
    elif spo2 <= THRESHOLDS["spo2"]["low"]:
        flags.append(f"SpO2 low: {spo2}%")

    bt = reading["body_temperature"]
    if bt <= THRESHOLDS["body_temperature"]["crit_low"] or bt >= THRESHOLDS["body_temperature"]["crit_high"]:
        flags.append(f"Body temperature critical: {bt} C")
        critical = True
    elif bt <= THRESHOLDS["body_temperature"]["low"] or bt >= THRESHOLDS["body_temperature"]["high"]:
        flags.append(f"Body temperature abnormal: {bt} C")

    it = reading["incubator_temperature"]
    if it <= THRESHOLDS["incubator_temperature"]["low"] or it >= THRESHOLDS["incubator_temperature"]["high"]:
        flags.append(f"Incubator temperature out of range: {it} C")

    hum = reading["humidity"]
    if hum <= THRESHOLDS["humidity"]["low"] or hum >= THRESHOLDS["humidity"]["high"]:
        flags.append(f"Humidity out of range: {hum}%")

    if critical:
        return "CRITICAL", flags
    if flags:
        return "WARNING", flags
    return "NORMAL", flags


def fuse_with_ai(rule_state: str, ai_is_anomaly: bool):
    """
    Simple decision fusion: an AI-flagged anomaly can escalate NORMAL -> WARNING,
    but never overrides an already-CRITICAL rule state, and never overrides
    SENSOR ERROR.
    """
    if rule_state in ("SENSOR ERROR", "CRITICAL"):
        return rule_state
    if rule_state == "NORMAL" and ai_is_anomaly:
        return "WARNING"
    return rule_state
