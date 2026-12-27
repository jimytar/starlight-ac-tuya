DOMAIN = "starlight_ac_tuya"

CONF_SCAN_INTERVAL = "scan_interval"
DEFAULT_SCAN_INTERVAL = 120

# Options: {device_id: entity_id of a power sensor measuring that AC}
CONF_POWER_SENSORS = "power_sensors"
# Above this many watts the compressor is running; a fan alone uses less.
RUNNING_WATTS = 100

# Tuya "mode" enum -> HA HVAC mode name
MODE_MAP = {
    "0": "auto",
    "1": "cool",
    "2": "dry",
    "3": "fan_only",
    "4": "heat",
}

# Tuya "fan_speed_enum": odd steps are the ones the app exposes; the even
# intermediate steps (set from the IR remote) are shown as the next lower one.
FAN_MAP = {
    "0": "auto",
    "1": "quiet",
    "3": "low",
    "5": "medium",
    "7": "high",
}
FAN_READ_EXTRA = {"2": "low", "4": "medium", "6": "high"}

VERTICAL_SWING_MAP = {
    "1": "Swing",
    "9": "Up",
    "11": "Middle",
    "13": "Down",
}

HORIZONTAL_SWING_MAP = {
    "1": "Swing",
    "9": "Left",
    "11": "Middle",
    "13": "Right",
}


def reverse(mapping: dict) -> dict:
    return {v: k for k, v in mapping.items()}
