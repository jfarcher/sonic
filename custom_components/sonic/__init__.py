"""The Sonic Water Shut-off Valve integration."""
import logging
import asyncio
from datetime import datetime

from aiohttp import ClientError
from herolabsapi import HeroLabsError, InvalidCredentialsError

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_ACCESS_TOKEN
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
from homeassistant.helpers.event import async_track_time_interval

from .auth import async_create_client, uses_token
from .const import CLIENT, DOMAIN, TOKEN_REFRESH_INTERVAL
from .device import SonicDeviceDataUpdateCoordinator
from .property import PropertyDataUpdateCoordinator

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[str] = ["switch", "sensor", "binary_sensor"]

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Sonic Water Shut-off Valve from a config entry."""
    try:
        client = await async_create_client(hass, entry.data)
    except InvalidCredentialsError as err:
        raise ConfigEntryAuthFailed(err) from err
    except (HeroLabsError, ClientError, asyncio.TimeoutError) as err:
        raise ConfigEntryNotReady(err) from err

    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = {CLIENT: client}

    sonic_data = await client.sonic.async_get_all_sonic_details()

    _LOGGER.debug("Sonic device data information: %s", sonic_data)

    hass.data[DOMAIN][entry.entry_id]["devices"] = devices = [
        SonicDeviceDataUpdateCoordinator(hass, client, device["id"])
        for device in sonic_data["data"]
    ]

    sonic_task = [device.async_refresh() for device in devices]

    property_data = await client.property.async_get_all_property_details()

    _LOGGER.debug("Sonic property data information: %s", property_data)

    hass.data[DOMAIN][entry.entry_id]["properties"] = properties = [
        PropertyDataUpdateCoordinator(hass, client, property["id"])
        for property in property_data["data"]
    ]

    property_task = [property.async_refresh() for property in properties]

    await asyncio.gather(*sonic_task, *property_task)

    if uses_token(entry.data):
        await _async_setup_token_refresh(hass, entry, client)

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    return True


async def _async_setup_token_refresh(hass: HomeAssistant, entry: ConfigEntry, client) -> None:
    """Keep a user-supplied access token alive, and save it if the API issues a new one.

    A token-only entry cannot log in again by itself, so if the token is ever
    rejected we start a reauth flow asking the user for a fresh token.
    """

    async def _async_refresh(_now: datetime | None = None) -> None:
        try:
            new_token = await client.async_refresh_token()
        except InvalidCredentialsError:
            _LOGGER.warning("Sonic access token has expired; a new token is required")
            entry.async_start_reauth(hass)
            return
        except Exception as err:  # pylint: disable=broad-except
            # Best effort: the token may still be valid, so never fail setup over this.
            _LOGGER.warning("Could not refresh Sonic access token: %s", err)
            return

        if new_token and new_token != entry.data[CONF_ACCESS_TOKEN]:
            _LOGGER.debug("Sonic access token was renewed; saving the new token")
            hass.config_entries.async_update_entry(
                entry, data={**entry.data, CONF_ACCESS_TOKEN: new_token}
            )

    await _async_refresh()
    entry.async_on_unload(
        async_track_time_interval(hass, _async_refresh, TOKEN_REFRESH_INTERVAL)
    )


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok
