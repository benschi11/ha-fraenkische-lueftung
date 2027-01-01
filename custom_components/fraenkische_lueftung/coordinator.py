"""Regelmäßige Abfrage der Lüftungssteuerung."""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import LueftungApi, LueftungData, LueftungError
from .const import DOMAIN, SCAN_INTERVAL

_LOGGER = logging.getLogger(__name__)

type LueftungConfigEntry = ConfigEntry[LueftungCoordinator]


class LueftungCoordinator(DataUpdateCoordinator[LueftungData]):
    """Hält die Daten für alle Entitäten aktuell."""

    config_entry: LueftungConfigEntry

    def __init__(
        self, hass: HomeAssistant, entry: LueftungConfigEntry, api: LueftungApi
    ) -> None:
        """Initialisiert den Coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=SCAN_INTERVAL,
        )
        self.api = api

    async def _async_update_data(self) -> LueftungData:
        try:
            return await self.api.async_get_data()
        except LueftungError as err:
            raise UpdateFailed(str(err)) from err

    async def async_set_stufe(self, stufe: int) -> None:
        """Schaltet die Stufe und liest danach den Status neu ein."""
        try:
            await self.api.async_set_stufe(stufe)
        except LueftungError as err:
            raise HomeAssistantError(
                f"Stufe konnte nicht geschaltet werden: {err}"
            ) from err
        await self.async_request_refresh()
