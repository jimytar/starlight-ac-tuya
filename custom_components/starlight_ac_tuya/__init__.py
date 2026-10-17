from dataclasses import dataclass, field

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .const import CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL
from .coordinator import TuyaACCoordinator
from .tuya_api import TuyaAPI

PLATFORMS = [
    Platform.BINARY_SENSOR,
    Platform.CLIMATE,
    Platform.SENSOR,
    Platform.SWITCH,
]


@dataclass
class StarlightData:
    api: TuyaAPI
    devices: list
    coordinators: dict[str, TuyaACCoordinator] = field(default_factory=dict)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    api = TuyaAPI(
        entry.data["client_id"],
        entry.data["client_secret"],
        region=entry.data.get("region"),
        base_url=entry.data.get("base_url"),
    )
    devices = [
        {"id": d["id"], "name": d.get("name") or d["id"]}
        for d in entry.data.get("devices", [])
        if d.get("id")
    ]
    data = StarlightData(api=api, devices=devices)

    scan_interval = entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
    try:
        for device in devices:
            coordinator = TuyaACCoordinator(
                hass, entry, api, device["id"], update_interval_seconds=scan_interval
            )
            await coordinator.async_config_entry_first_refresh()
            data.coordinators[device["id"]] = coordinator
    except Exception:
        await api.async_close()
        raise

    entry.runtime_data = data
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_reload_entry))
    return True


async def _async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        await entry.runtime_data.api.async_close()
    return unload_ok
