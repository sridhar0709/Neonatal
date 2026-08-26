from safety import rules


def test_normal_reading_is_normal():
    reading = {
        "heart_rate": 140, "spo2": 98, "body_temperature": 37.0,
        "incubator_temperature": 36.5, "humidity": 55,
    }
    state, flags = rules.evaluate(reading)
    assert state == "NORMAL"
    assert flags == []


def test_critical_spo2_flags_critical():
    reading = {
        "heart_rate": 140, "spo2": 80, "body_temperature": 37.0,
        "incubator_temperature": 36.5, "humidity": 55,
    }
    state, flags = rules.evaluate(reading)
    assert state == "CRITICAL"
    assert flags


def test_missing_field_is_sensor_error():
    reading = {
        "heart_rate": 140, "spo2": None, "body_temperature": 37.0,
        "incubator_temperature": 36.5, "humidity": 55,
    }
    state, flags = rules.evaluate(reading)
    assert state == "SENSOR ERROR"


def test_fusion_ai_escalates_normal_to_warning():
    assert rules.fuse_with_ai("NORMAL", True) == "WARNING"
    assert rules.fuse_with_ai("NORMAL", False) == "NORMAL"
    assert rules.fuse_with_ai("CRITICAL", False) == "CRITICAL"
