import logging

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


class TuyaACEntity(CoordinatorEntity):
    """Common device info and command sending for all AC entities."""

    def __init__(self, coordinator, api, device_id, device_name):
        super().__init__(coordinator)
        self.api = api
        self.device_id = device_id
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, device_id)},
            name=device_name,
            manufacturer="Star-Light",
        )

    @property
    def dps(self) -> dict:
        return self.coordinator.data or {}

    async def _async_send(self, commands: list, updates: dict | None = None):
        """Send Tuya commands, then optimistically apply `updates` to state.

        Raises HomeAssistantError so callers (UI, voice assistants) see failures.
        """
        if not commands:
            return
        try:
            resp = await self.api.async_send_command(self.device_id, commands)
        except Exception as err:
            raise HomeAssistantError(f"Tuya command failed: {err}") from err
        if isinstance(resp, dict) and resp.get("success") is False:
            raise HomeAssistantError(
                f"Tuya rejected {commands}: {resp.get('msg')} ({resp.get('code')})"
            )
        if updates is None:
            updates = {c["code"]: c["value"] for c in commands}
        self.coordinator.async_set_updated_data({**self.dps, **updates})
