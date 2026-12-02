import asyncio
from homeassistant.components.climate import ClimateEntity, ClimateEntityFeature, HVACMode, HVACAction
from homeassistant.const import UnitOfTemperature, ATTR_TEMPERATURE
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.exceptions import HomeAssistantError
from . import DOMAIN

async def async_setup_entry(hass, entry, async_add_entities):
    client, coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([Thermostat(client, coordinator, serial) for serial in coordinator.data])

class Thermostat(CoordinatorEntity, ClimateEntity):
    _attr_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_hvac_modes = [HVACMode.OFF, HVACMode.HEAT]
    _attr_supported_features = ClimateEntityFeature.TARGET_TEMPERATURE | ClimateEntityFeature.TURN_ON | ClimateEntityFeature.TURN_OFF
    _attr_min_temp = 5
    _attr_max_temp = 30
    _attr_target_temperature_step = 1
    _attr_has_entity_name = True
    _attr_name = None

    def __init__(self, client, coordinator, serial):
        super().__init__(coordinator)
        self.client = client
        self.serial = serial
        self.lock = asyncio.Lock()
        self._attr_unique_id = serial
        self._attr_device_info = {"identifiers":{(DOMAIN,serial)},"name":"Fantini Cosmi CH193", "manufacturer":"Fantini Cosmi","model":"CH193 Wi-Fi"}

    @property
    def data(self):
        return (self.coordinator.data or {}).get(self.serial,{})

    @property
    def available(self):
        return super().available and self.data.get("online") == "OK"

    @property
    def current_temperature(self):
        try: return round(float(self.data.get("t_amb")),1)
        except (ValueError,TypeError): return None

    @property
    def target_temperature(self):
        try: return float(self.data.get("tset"))
        except (ValueError,TypeError): return None

    @property
    def hvac_mode(self):
        return {"0":HVACMode.HEAT,"4":HVACMode.OFF}.get(str(self.data.get("c_mode")))

    @property
    def hvac_action(self):
        if self.data.get("relay") == "1": return HVACAction.HEATING
        if self.hvac_mode == HVACMode.OFF: return HVACAction.OFF
        if self.data.get("relay") == "0": return HVACAction.IDLE
        return None

    async def command(self, command):
        if not self.available: raise HomeAssistantError("Termostato non disponibile")
        async with self.lock:
            try:
                await self.client.send(self.serial, command)
                await asyncio.sleep(3)
                await self.coordinator.async_request_refresh()
            except Exception as err:
                raise HomeAssistantError("Comando Fantini non riuscito o esito non confermato") from None

    async def async_set_hvac_mode(self, hvac_mode):
        if hvac_mode not in self.hvac_modes: raise HomeAssistantError("Modalita non supportata")
        await self.command("1B00000000" if hvac_mode == HVACMode.HEAT else "1B04000000")

    async def async_turn_on(self):
        await self.async_set_hvac_mode(HVACMode.HEAT)

    async def async_turn_off(self):
        await self.async_set_hvac_mode(HVACMode.OFF)

    async def async_set_temperature(self, **kwargs):
        value = float(kwargs[ATTR_TEMPERATURE])
        if not 5 <= value <= 30 or not value.is_integer(): raise HomeAssistantError("Usare gradi interi da 5 a 30")
        if self.hvac_mode != HVACMode.HEAT: raise HomeAssistantError("Attivare prima la modalita manuale")
        await self.command(f"0C{int(value):02X}000000")
