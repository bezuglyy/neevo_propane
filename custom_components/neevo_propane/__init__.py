from __future__ import annotations
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from .const import (
    DOMAIN,
    CONF_TOKEN,
    CONF_DEVICE_ID,
    CONF_SCAN_INTERVAL,
    CONF_SCAN_INTERVAL_HOURS,
    CONF_USERNAME,
    CONF_PASSWORD,
)
from .api import NeevoClient
from .coordinator import NeevoCoordinator

PLATFORMS: list[str] = ["sensor"]

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    session = async_get_clientsession(hass)
    client = NeevoClient(
        session,
        token=entry.data.get(CONF_TOKEN),
        username=entry.data.get(CONF_USERNAME),
        password=entry.data.get(CONF_PASSWORD),
    )

    scan_interval = None
    if CONF_SCAN_INTERVAL_HOURS in entry.options:
        scan_interval = int(entry.options[CONF_SCAN_INTERVAL_HOURS]) * 3600
    elif CONF_SCAN_INTERVAL in entry.options:
        scan_interval = int(entry.options[CONF_SCAN_INTERVAL])

    coordinator = NeevoCoordinator(
        hass,
        client,
        entry.data[CONF_DEVICE_ID],
        scan_interval,
    )
    await coordinator.async_config_entry_first_refresh()
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True

async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return unload_ok
