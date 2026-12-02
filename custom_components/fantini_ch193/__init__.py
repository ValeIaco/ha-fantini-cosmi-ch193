import logging
from datetime import timedelta
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from .api import Client

DOMAIN = "fantini_ch193"

async def async_setup_entry(hass, entry):
    client = Client(async_get_clientsession(hass), entry.data["username"], entry.data["password"])
    async def update():
        try:
            return await client.read()
        except Exception as err:
            raise UpdateFailed(f"Cloud Fantini non disponibile ({type(err).__name__})") from None
    coordinator = DataUpdateCoordinator(hass, logging.getLogger(__name__), name=DOMAIN, update_method=update, update_interval=timedelta(seconds=60))
    await coordinator.async_config_entry_first_refresh()
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = (client, coordinator)
    await hass.config_entries.async_forward_entry_setups(entry, ["climate"])
    return True

async def async_unload_entry(hass, entry):
    if await hass.config_entries.async_unload_platforms(entry, ["climate"]):
        hass.data[DOMAIN].pop(entry.entry_id)
        return True
    return False
