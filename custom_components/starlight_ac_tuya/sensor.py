from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import UnitOfFrequency, UnitOfTemperature

from .entity import TuyaACEntity


@dataclass(frozen=True, kw_only=True)
class TuyaACSensorDescription(SensorEntityDescription):
    dp_code: str
    value_fn: Callable = lambda value: value


SENSORS = (
    TuyaACSensorDescription(
        key="compressor_frequency",
        dp_code="compressor_frequency",
        name="Compressor frequency",
        icon="mdi:sine-wave",
        native_unit_of_measurement=UnitOfFrequency.HERTZ,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    # DP "ure" = outdoor ambient temperature, int32 x100 (300 = 3.00 °C).
    TuyaACSensorDescription(
        key="outdoor_temperature",
        dp_code="ure",
        name="Outdoor temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=lambda value: value / 100,
    ),
)


async def async_setup_entry(hass, entry, async_add_entities):
    data = entry.runtime_data
    async_add_entities(
        TuyaACSensor(coord, data.api, d["id"], d["name"], description)
        for d in data.devices
        if (coord := data.coordinators.get(d["id"]))
        for description in SENSORS
        if description.dp_code in coord.data
    )


class TuyaACSensor(TuyaACEntity, SensorEntity):
    entity_description: TuyaACSensorDescription

    def __init__(self, coordinator, api, device_id, device_name, description):
        super().__init__(coordinator, api, device_id, device_name)
        self.entity_description = description
        # Unique IDs must stay stable: compressor kept "<id>_compressor_frequency".
        self._attr_unique_id = f"{device_id}_{description.key}"

    @property
    def native_value(self):
        value = self.dps.get(self.entity_description.dp_code)
        return None if value is None else self.entity_description.value_fn(value)
