from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.const import EntityCategory

from .entity import TuyaACEntity


async def async_setup_entry(hass, entry, async_add_entities):
    data = entry.runtime_data
    async_add_entities(
        TuyaACFilterSensor(coord, data.api, d["id"], d["name"])
        for d in data.devices
        if (coord := data.coordinators.get(d["id"]))
        and "filter_block_status" in coord.data
    )


class TuyaACFilterSensor(TuyaACEntity, BinarySensorEntity):
    _attr_name = "Filter needs cleaning"
    _attr_icon = "mdi:air-filter"
    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator, api, device_id, device_name):
        super().__init__(coordinator, api, device_id, device_name)
        self._attr_unique_id = f"{device_id}_filter_block_status"

    @property
    def is_on(self):
        return bool(self.dps.get("filter_block_status"))
