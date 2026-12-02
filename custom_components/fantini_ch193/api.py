import asyncio
import json
import logging
import aiohttp
from pyintelliclima import IntelliClimaAPI

_LOGGER = logging.getLogger(__name__)

class CloudError(RuntimeError):
    pass

class Client:
    def __init__(self, session, username, password):
        self.session = session
        self.username = username
        self.password = password
        self.api = IntelliClimaAPI(session, username, password)
        self.post = IntelliClimaAPI.set_house_and_device_ids.__globals__["post_to_session"]
        self.ids = ""
        self.lock = asyncio.Lock()

    async def _login(self):
        self.ids = ""
        api = IntelliClimaAPI(self.session, self.username, self.password)
        async with asyncio.timeout(30):
            await api.authenticate()
            data = await self.post(self.session, f"casa/elenco3/{api.user_id}", headers=api._token_headers)
        if not isinstance(data, dict) or not isinstance(data.get("cronoIDs"), list):
            raise CloudError("Risposta discovery non valida")
        self.api = api
        self.ids = ",".join(str(i) for i in data["cronoIDs"] if str(i) != "-1")

    async def login(self):
        async with self.lock:
            await self._login()

    async def _read(self):
        if not self.ids:
            await self._login()
        if not self.ids:
            return {}
        async with asyncio.timeout(20):
            data = await self.post(self.session, "sync/cronos400", headers=self.api._token_headers, json_payload={"IDs":self.ids,"ECOs":"","ECO3s":"","includi_eco":False,"includi_ledot":True,"includi_eco3":False})
        if not isinstance(data, dict) or data.get("status") != "OK" or not isinstance(data.get("data"), list):
            raise CloudError("Risposta sincronizzazione non valida")
        devices = {}
        for item in data["data"]:
            if not isinstance(item, dict):
                continue
            try:
                model = item.get("model") or {}
                if isinstance(model, str):
                    model = json.loads(model)
                if isinstance(model, dict) and model.get("modello") == "CH193WiFi" and item.get("crono_sn"):
                    devices[item["crono_sn"]] = item
            except (ValueError, TypeError):
                continue
        return devices

    async def read(self):
        async with self.lock:
            try:
                return await self._read()
            except (aiohttp.ClientConnectionError, TimeoutError):
                raise
            except Exception:
                _LOGGER.debug("Sincronizzazione fallita; rinnovo sessione una volta")
                await self._login()
                return await self._read()

    async def _send(self, serial, command):
        url = f"https://intelliclima.fantinicosmi.it/server_v1_mono/api/crono/send/{serial}/{command}"
        headers = dict(self.api._token_headers)
        headers["Content-Type"] = "application/json;charset=utf-8"
        async with asyncio.timeout(20):
            async with self.session.post(url, headers=headers, data=b"") as response:
                if response.status in (401, 403):
                    return False
                response.raise_for_status()
                result = await response.json(content_type=None)
        if not isinstance(result, dict) or result.get("status") != "OK":
            raise CloudError("Comando non accettato")
        return True

    async def send(self, serial, command):
        async with self.lock:
            if not self.ids:
                await self._login()
            if not await self._send(serial, command):
                await self._login()
                if not await self._send(serial, command):
                    raise CloudError("Autenticazione comando rifiutata")
