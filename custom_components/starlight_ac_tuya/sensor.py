from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.const import UnitOfFrequency

from .entity import TuyaACEntity


async def async_setup_entry(hass, entry, async_add_entities):
    data = entry.runtime_data
    async_add_entities(
        TuyaACCompressorSensor(coord, data.api, d["id"], d["name"])
        for d in data.devices
        if (coord := data.coordinators.get(d["id"]))
        and "compressor_frequency" in coord.data
    )


class TuyaACCompressorSensor(TuyaACEntity, SensorEntity):
    _attr_name = "Compressor frequency"
    _attr_icon = "mdi:sine-wave"
    _attr_native_unit_of_measurement = UnitOfFrequency.HERTZ
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator, api, device_id, device_name):
        super().__init__(coordinator, api, device_id, device_name)
        self._attr_unique_id = f"{device_id}_compressor_frequency"

    @property
    def native_value(self):
        return self.dps.get("compressor_frequency")
