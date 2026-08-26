"""
Virtual actuator logic. In the software-first phase these are just
booleans shown on the dashboard; later they can map to ESP32 GPIO pins
(see the pin map in the project guide) driving safe, low-voltage loads.
"""

TEMP_LOW = 36.0
TEMP_HIGH = 37.5
HUMIDITY_LOW = 45


def compute_actuator_state(reading: dict, risk_state: str):
    """Return a dict of actuator booleans for the current reading/risk state."""
    heater = False
    fan = False
    humidifier = False
    alarm = False

    it = reading.get("incubator_temperature")
    hum = reading.get("humidity")

    if it is not None:
        if it < TEMP_LOW:
            heater = True
        elif it > TEMP_HIGH:
            fan = True

    if hum is not None and hum < HUMIDITY_LOW:
        humidifier = True

    if risk_state == "CRITICAL":
        alarm = True

    return {
        "heater": heater,
        "fan": fan,
        "humidifier": humidifier,
        "alarm": alarm,
    }
