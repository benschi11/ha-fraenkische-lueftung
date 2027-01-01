"""Integration für Lüftungsanlagen von Fränkische."""

from __future__ import annotations

import voluptuous as vol

from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_HOST, Platform
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.device_registry import format_mac
from homeassistant.helpers.typing import ConfigType

from .api import LueftungApi
from .const import ATTR_STUFE, DOMAIN, SERVICE_SET_STUFE
from .coordinator import LueftungConfigEntry, LueftungCoordinator

PLATFORMS = [Platform.SELECT, Platform.SENSOR]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

SET_STUFE_SCHEMA = vol.Schema(
    {vol.Required(ATTR_STUFE): vol.All(vol.Coerce(int), vol.Range(min=1, max=4))}
)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Registriert den Service."""

    async def handle_set_stufe(call: ServiceCall) -> None:
        entries: list[LueftungConfigEntry] = [
            entry
            for entry in hass.config_entries.async_entries(DOMAIN)
            if entry.state is ConfigEntryState.LOADED
        ]
        if not entries:
            raise ServiceValidationError("Keine Fränkische Lüftung verbunden")
        for entry in entries:
            await entry.runtime_data.async_set_stufe(call.data[ATTR_STUFE])

    hass.services.async_register(
        DOMAIN, SERVICE_SET_STUFE, handle_set_stufe, schema=SET_STUFE_SCHEMA
    )
    return True


async def async_setup_entry(hass: HomeAssistant, entry: LueftungConfigEntry) -> bool:
    """Richtet die Lüftung aus einem Config Entry ein."""
    api = LueftungApi(async_get_clientsession(hass), entry.data[CONF_HOST])
    coordinator = LueftungCoordinator(hass, entry, api)
    await coordinator.async_config_entry_first_refresh()

    # Einträge aus Version 1.0.0 haben noch keine eindeutige ID
    if entry.unique_id is None:
        hass.config_entries.async_update_entry(
            entry, unique_id=format_mac(coordinator.data.mac)
        )

    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: LueftungConfigEntry) -> bool:
    """Entlädt den Config Entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
