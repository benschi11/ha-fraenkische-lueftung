"""Einrichtungsdialog für Fränkische Lüftung."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_HOST
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.device_registry import format_mac

from .api import LueftungApi, LueftungConnectionError, LueftungResponseError
from .const import DEFAULT_HOST, DOMAIN


class LueftungConfigFlow(ConfigFlow, domain=DOMAIN):
    """Einrichtung und spätere Änderung der IP-Adresse."""

    VERSION = 1

    async def _async_test(self, host: str) -> tuple[str | None, dict[str, str]]:
        """Liefert die MAC-Adresse oder die Fehler für das Formular."""
        api = LueftungApi(async_get_clientsession(self.hass), host)
        try:
            data = await api.async_get_data()
        except LueftungConnectionError:
            return None, {"base": "cannot_connect"}
        except LueftungResponseError:
            return None, {"base": "invalid_response"}
        return format_mac(data.mac), {}

    def _form(
        self, step_id: str, host: str, errors: dict[str, str]
    ) -> ConfigFlowResult:
        return self.async_show_form(
            step_id=step_id,
            data_schema=vol.Schema({vol.Required(CONF_HOST, default=host): str}),
            errors=errors,
        )

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ersteinrichtung."""
        errors: dict[str, str] = {}
        host = DEFAULT_HOST
        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            self._async_abort_entries_match({CONF_HOST: host})
            mac, errors = await self._async_test(host)
            if mac:
                await self.async_set_unique_id(mac)
                self._abort_if_unique_id_configured(updates={CONF_HOST: host})
                return self.async_create_entry(
                    title="Fränkische Lüftung", data={CONF_HOST: host}
                )
        return self._form("user", host, errors)

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Änderung der IP-Adresse."""
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        host = entry.data[CONF_HOST]
        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            mac, errors = await self._async_test(host)
            if mac:
                await self.async_set_unique_id(mac)
                if entry.unique_id is not None:
                    self._abort_if_unique_id_mismatch(reason="wrong_device")
                return self.async_update_reload_and_abort(
                    entry, unique_id=mac, data_updates={CONF_HOST: host}
                )
        return self._form("reconfigure", host, errors)
