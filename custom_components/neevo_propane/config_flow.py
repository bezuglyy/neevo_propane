from __future__ import annotations
from typing import Any
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from .const import (
    DOMAIN,
    CONF_TOKEN,
    CONF_DEVICE_ID,
    CONF_SCAN_INTERVAL,
    CONF_SCAN_INTERVAL_HOURS,
    DEFAULT_SCAN_INTERVAL,
    CONF_USERNAME,
    CONF_PASSWORD,
)
from .api import NeevoClient, NeevoApiError

AUTH_MODES = {
    "login_password": "Логин и пароль",
    "token": "Base64 токен",
}

MIN_SCAN_HOURS = 1
MAX_SCAN_HOURS = 48
HOUR_CHOICES = {str(i): f"{i} ч" for i in range(MIN_SCAN_HOURS, MAX_SCAN_HOURS + 1)}

class NeevoConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 4

    def __init__(self) -> None:
        self._devices: list[dict[str, Any]] = []
        self._token: str | None = None
        self._username: str | None = None
        self._password: str | None = None

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        if user_input is None:
            return self.async_show_form(
                step_id="user",
                data_schema=vol.Schema({
                    vol.Required("auth_mode", default="login_password"): vol.In(AUTH_MODES),
                }),
            )

        if user_input["auth_mode"] == "token":
            return await self.async_step_token()
        return await self.async_step_login()

    async def async_step_login(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        errors: dict[str, str] = {}
        if user_input is None:
            return self.async_show_form(
                step_id="login",
                data_schema=vol.Schema({
                    vol.Required(CONF_USERNAME): str,
                    vol.Required(CONF_PASSWORD): str,
                }),
            )

        self._username = user_input[CONF_USERNAME].strip()
        self._password = user_input[CONF_PASSWORD]

        session = async_get_clientsession(self.hass)
        client = NeevoClient(session, username=self._username, password=self._password)
        try:
            devices = await client.fetch_devices()
        except NeevoApiError as err:
            errors["base"] = "invalid_auth" if "invalid_auth" in str(err) else "cannot_connect"
            return self.async_show_form(
                step_id="login",
                data_schema=vol.Schema({
                    vol.Required(CONF_USERNAME, default=self._username): str,
                    vol.Required(CONF_PASSWORD, default=self._password): str,
                }),
                errors=errors,
            )

        if not devices:
            errors["base"] = "cannot_connect"
            return self.async_show_form(
                step_id="login",
                data_schema=vol.Schema({
                    vol.Required(CONF_USERNAME, default=self._username): str,
                    vol.Required(CONF_PASSWORD, default=self._password): str,
                }),
                errors=errors,
            )

        self._devices = devices
        return await self.async_step_pick_device()

    async def async_step_token(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        errors: dict[str, str] = {}
        if user_input is None:
            return self.async_show_form(
                step_id="token",
                data_schema=vol.Schema({
                    vol.Required(CONF_TOKEN): str,
                }),
            )

        self._token = user_input[CONF_TOKEN].strip()

        session = async_get_clientsession(self.hass)
        client = NeevoClient(session, token=self._token)
        try:
            devices = await client.fetch_devices()
        except NeevoApiError as err:
            errors["base"] = "invalid_auth" if "invalid_auth" in str(err) else "cannot_connect"
            return self.async_show_form(
                step_id="token",
                data_schema=vol.Schema({
                    vol.Required(CONF_TOKEN, default=self._token): str,
                }),
                errors=errors,
            )

        if not devices:
            errors["base"] = "cannot_connect"
            return self.async_show_form(
                step_id="token",
                data_schema=vol.Schema({
                    vol.Required(CONF_TOKEN, default=self._token): str,
                }),
                errors=errors,
            )

        self._devices = devices
        return await self.async_step_pick_device()

    async def async_step_pick_device(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        choices = {}
        for dev in self._devices:
            dev_id = str(dev.get("DeviceId") or dev.get("Name"))
            label = f"{dev.get('Name', 'Device')} ({dev.get('DeviceId')})"
            choices[dev_id] = label

        if user_input is None:
            return self.async_show_form(
                step_id="pick_device",
                data_schema=vol.Schema({
                    vol.Required(CONF_DEVICE_ID): vol.In(choices),
                }),
            )

        device_id = user_input[CONF_DEVICE_ID]
        await self.async_set_unique_id(device_id)
        self._abort_if_unique_id_configured()

        data = {CONF_DEVICE_ID: device_id}
        if self._token:
            data[CONF_TOKEN] = self._token
        else:
            data[CONF_USERNAME] = self._username
            data[CONF_PASSWORD] = self._password

        return self.async_create_entry(title=f"Neevo {device_id}", data=data)

    @staticmethod
    def async_get_options_flow(entry: config_entries.ConfigEntry):
        return NeevoOptionsFlow(entry)

class NeevoOptionsFlow(config_entries.OptionsFlow):
    def __init__(self, entry: config_entries.ConfigEntry) -> None:
        self.entry = entry

    async def async_step_init(self, user_input=None):
        if user_input is not None:
            hours = int(user_input[CONF_SCAN_INTERVAL_HOURS])
            return self.async_create_entry(
                title="",
                data={
                    CONF_SCAN_INTERVAL_HOURS: hours,
                    CONF_SCAN_INTERVAL: hours * 3600,
                },
            )

        default_hours = 1
        if CONF_SCAN_INTERVAL_HOURS in self.entry.options:
            default_hours = int(self.entry.options[CONF_SCAN_INTERVAL_HOURS])
        elif CONF_SCAN_INTERVAL in self.entry.options:
            default_hours = max(1, min(48, int(self.entry.options[CONF_SCAN_INTERVAL]) // 3600))
        else:
            default_hours = max(1, min(48, int(DEFAULT_SCAN_INTERVAL) // 3600))

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema({
                vol.Required(
                    CONF_SCAN_INTERVAL_HOURS,
                    default=str(default_hours),
                ): vol.In(HOUR_CHOICES)
            }),
            description_placeholders={
                "min_hours": "1",
                "max_hours": "48",
            },
        )
