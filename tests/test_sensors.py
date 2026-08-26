from simulator.sensors import generate_reading, NORMAL_RANGES


def test_normal_reading_in_range():
    reading = generate_reading("NORMAL")
    lo, hi = NORMAL_RANGES["heart_rate"]
    assert lo - 1 <= reading["heart_rate"] <= hi + 1
    assert reading["spo2"] is not None


def test_sensor_error_has_missing_field():
    reading = generate_reading("SENSOR_ERROR")
    assert any(v is None for v in reading.values())


def test_critical_reading_has_low_spo2_range():
    reading = generate_reading("CRITICAL")
    assert reading["spo2"] < 90
