from homeassistant.components.switch import SwitchEntity

from .entity import TuyaACEntity

# dp_code -> (name, icon). Plain boolean DPs.
_BOOL_SWITCHES = {
    "ai_eco_switch": ("Eco", "mdi:leaf"),
    "health": ("Health", "mdi:pine-tree"),
    "beep": ("Beep", "mdi:volume-source"),
    "light": ("Light", "mdi:lightbulb"),
}

# key -> (name, icon, dp_code, on value, off value). Enum DPs shown as switches.
_ENUM_SWITCHES = {
    "fan_turbo": ("Turbo", "mdi:fan", "fan_speed_enum", "7", "0"),
    "fan_mute": ("Mute", "mdi:volume-off", "fan_speed_enum", "1", "0"),
    "sleep_enum": ("Sleep", "mdi:power-sleep", "sleep_enum", "1", "0"),
}


async def async_setup_entry(hass, entry, async_add_entities):
    data = entry.runtime_data
    entities = []
    for device in data.devices:
        coord = data.coordinators.get(device["id"])
        if not coord:
            continue
        args = (coord, data.api, device["id"], device["name"])
        entities.extend(TuyaACSwitch(*args, key) for key in _BOOL_SWITCHES)
        entities.extend(
            TuyaACEnumSwitch(*args, key)
            for key, spec in _ENUM_SWITCHES.items()
            if spec[2] in coord.data
        )
    async_add_entities(entities)


class TuyaACSwitch(TuyaACEntity, SwitchEntity):
    def __init__(self, coordinator, api, device_id, device_name, dp_code):
        super().__init__(coordinator, api, device_id, device_name)
        self.dp_code = dp_code
        self._attr_name, self._attr_icon = _BOOL_SWITCHES[dp_code]
        self._attr_unique_id = f"{device_id}_{dp_code}_switch"

    @property
    def is_on(self):
        return bool(self.dps.get(self.dp_code, False))

    async def async_turn_on(self, **kwargs):
        await self._async_send([{"code": self.dp_code, "value": True}])

    async def async_turn_off(self, **kwargs):
        await self._async_send([{"code": self.dp_code, "value": False}])


class TuyaACEnumSwitch(TuyaACEntity, SwitchEntity):
    def __init__(self, coordinator, api, device_id, device_name, key):
        super().__init__(coordinator, api, device_id, device_name)
        (
            self._attr_name,
            self._attr_icon,
            self.dp_code,
            self.on_value,
            self.off_value,
        ) = _ENUM_SWITCHES[key]
        self._attr_unique_id = f"{device_id}_{key}_switch"

    @property
    def is_on(self):
        return str(self.dps.get(self.dp_code)) == self.on_value

    async def async_turn_on(self, **kwargs):
        await self._async_send([{"code": self.dp_code, "value": self.on_value}])

    async def async_turn_off(self, **kwargs):
        # Only reset when this switch owns the current value (Turbo/Mute share a DP)
        if self.is_on:
            await self._async_send([{"code": self.dp_code, "value": self.off_value}])
