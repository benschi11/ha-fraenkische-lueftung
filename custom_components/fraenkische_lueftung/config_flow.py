# custom_components/fraenkische_lueftung/config_flow.py
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from .const import DOMAIN

class FrankeLueftungConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Fränkische Lüftung."""

    async def async_step_user(self, user_input=None):
        """Handle the initial step."""
        errors = {}

        if user_input is not None:
            # Überprüfen der Eingaben (z. B. ob die IP-Adresse erreichbar ist)
            return self.async_create_entry(title="Fränkische Lüftung", data=user_input)

        # Eingabefelder für das UI
        data_schema = vol.Schema({
            vol.Required("host"): str,
        })

        return self.async_show_form(
            step_id="user",
            data_schema=data_schema,
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        """Handle options flow."""
        return FrankeLueftungOptionsFlow(config_entry)

class FrankeLueftungOptionsFlow(config_entries.OptionsFlow):
    """Handle options flow for Fränkische Lüftung."""

    def __init__(self, config_entry):
        """Initialize options flow."""
        self.config_entry = config_entry

    async def async_step_init(self, user_input=None):
        """Manage the options."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema({
                vol.Required("host", default=self.config_entry.data.get("host")): str,
            }),
        )
