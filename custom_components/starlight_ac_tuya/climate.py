from homeassistant.components.climate import (
    ClimateEntity,
    ClimateEntityFeature,
    HVACMode,
)
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature

from .const import (
    FAN_MAP,
    FAN_READ_EXTRA,
    HORIZONTAL_SWING_MAP,
    MODE_MAP,
    VERTICAL_SWING_MAP,
    reverse,
)
from .entity import TuyaACEntity

_MODE_REVERSE = {HVACMode(v): k for k, v in MODE_MAP.items()}
_FAN_REVERSE = reverse(FAN_MAP)
_VERTICAL_REVERSE = reverse(VERTICAL_SWING_MAP)
_HORIZONTAL_REVERSE = reverse(HORIZONTAL_SWING_MAP)


async def async_setup_entry(hass, entry, async_add_entities):
    data = entry.runtime_data
    async_add_entities(
        TuyaACClimate(data.coordinators[d["id"]], data.api, d["id"], d["name"])
        for d in data.devices
        if d["id"] in data.coordinators
    )


class TuyaACClimate(TuyaACEntity, ClimateEntity):
    _attr_native_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_target_temperature_step = 0.5
    _attr_hvac_modes = [HVACMode.OFF, *_MODE_REVERSE]
    _attr_fan_modes = list(FAN_MAP.values())
    _attr_swing_modes = list(VERTICAL_SWING_MAP.values())
    _attr_swing_horizontal_modes = list(HORIZONTAL_SWING_MAP.values())

    def __init__(self, coordinator, api, device_id, name):
        super().__init__(coordinator, api, device_id, name)
        self._attr_name = name
        self._attr_unique_id = f"{device_id}_climate"

    @property
    def supported_features(self):
        features = (
            ClimateEntityFeature.TARGET_TEMPERATURE
            | ClimateEntityFeature.TURN_ON
            | ClimateEntityFeature.TURN_OFF
        )
        if "fan_speed_enum" in self.dps:
            features |= ClimateEntityFeature.FAN_MODE
        if "gear_vertical" in self.dps:
            features |= ClimateEntityFeature.SWING_MODE
        if "gear_horizontal" in self.dps:
            features |= ClimateEntityFeature.SWING_HORIZONTAL_MODE
        return features

    @property
    def hvac_mode(self):
        if not self.dps.get("switch", True):
            return HVACMode.OFF
        return HVACMode(MODE_MAP.get(str(self.dps.get("mode")), HVACMode.AUTO))

    @property
    def native_current_temperature(self):
        value = self.dps.get("temp_current")
        return None if value is None else value / 100

    @property
    def native_target_temperature(self):
        value = self.dps.get("temp_set")
        return None if value is None else value / 100

    @property
    def min_temp(self):
        return self.dps.get("lower_tem_limit", 1600) / 100

    @property
    def max_temp(self):
        return self.dps.get("upper_tem_limit", 3100) / 100

    @property
    def fan_mode(self):
        value = str(self.dps.get("fan_speed_enum"))
        return FAN_MAP.get(value) or FAN_READ_EXTRA.get(value)

    @property
    def swing_mode(self):
        return VERTICAL_SWING_MAP.get(str(self.dps.get("gear_vertical")))

    @property
    def swing_horizontal_mode(self):
        return HORIZONTAL_SWING_MAP.get(str(self.dps.get("gear_horizontal")))

    async def async_turn_on(self):
        await self._async_send([{"code": "switch", "value": True}])

    async def async_turn_off(self):
        await self._async_send([{"code": "switch", "value": False}])

    async def async_set_hvac_mode(self, hvac_mode):
        if hvac_mode == HVACMode.OFF:
            await self.async_turn_off()
            return
        await self._async_send(
            [
                {"code": "switch", "value": True},
                {"code": "mode", "value": _MODE_REVERSE[hvac_mode]},
            ]
        )

    async def async_set_temperature(self, **kwargs):
        if (hvac_mode := kwargs.get("hvac_mode")) is not None:
            await self.async_set_hvac_mode(hvac_mode)
        if (temp := kwargs.get(ATTR_TEMPERATURE)) is not None:
            await self._async_send([{"code": "temp_set", "value": round(temp * 100)}])

    async def async_set_fan_mode(self, fan_mode):
        await self._async_send(
            [{"code": "fan_speed_enum", "value": _FAN_REVERSE[fan_mode]}]
        )

    async def async_set_swing_mode(self, swing_mode):
        await self._async_send(
            [{"code": "gear_vertical", "value": _VERTICAL_REVERSE[swing_mode]}]
        )

    async def async_set_swing_horizontal_mode(self, swing_horizontal_mode):
        await self._async_send(
            [
                {
                    "code": "gear_horizontal",
                    "value": _HORIZONTAL_REVERSE[swing_horizontal_mode],
                }
            ]
        )
