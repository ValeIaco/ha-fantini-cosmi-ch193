import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from .api import Client
from . import DOMAIN

class ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1
    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            client = Client(async_get_clientsession(self.hass), user_input["username"], user_input["password"])
            try:
                await client.login()
                devices = await client.read()
                if not devices:
                    errors["base"] = "no_devices"
                else:
                    await self.async_set_unique_id(user_input["username"].lower())
                    self._abort_if_unique_id_configured()
                    return self.async_create_entry(title="Fantini Cosmi CH193", data=user_input)
            except Exception as err:
                if type(err).__name__ == "AbortFlow":
                    raise
                errors["base"] = "cannot_connect"
        return self.async_show_form(step_id="user", data_schema=vol.Schema({vol.Required("username"):str,vol.Required("password"):str}), errors=errors)
