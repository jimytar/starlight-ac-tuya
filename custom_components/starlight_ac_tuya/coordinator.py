import logging
from datetime import timedelta
from typing import TYPE_CHECKING

from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

if TYPE_CHECKING:
    # Import for type checking only to satisfy linters without adding runtime dependency
    from .tuya_api import TuyaAPI

_LOGGER = logging.getLogger(__name__)


class TuyaACCoordinator(DataUpdateCoordinator):
    def __init__(
        self,
        hass,
        entry,
        api: "TuyaAPI",
        device_id: str,
        update_interval_seconds: int = 120,
    ):
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"Tuya AC {device_id}",
            update_interval=timedelta(seconds=update_interval_seconds),
        )
        self.api = api
        self.device_id = device_id
        self.data = {}

    async def _async_update_data(self):
        try:
            status = await self.api.async_get_status(self.device_id)
            data = {dp["code"]: dp["value"] for dp in status}
            _LOGGER.debug("Fetched status for %s: %s", self.device_id, data)
            return data
        except Exception as e:
            raise UpdateFailed(e) from e
