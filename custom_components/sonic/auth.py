"""Build an authenticated Hero Labs API client from config entry data."""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from herolabsapi import Client

from homeassistant.const import CONF_ACCESS_TOKEN, CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession


def uses_token(data: Mapping[str, Any]) -> bool:
    """Return True if the entry authenticates with an access token instead of a password."""
    return CONF_ACCESS_TOKEN in data


async def async_create_client(hass: HomeAssistant, data: Mapping[str, Any]) -> Client:
    """Return an authenticated client.

    Raises herolabsapi.InvalidCredentialsError if the credentials are rejected.
    For token entries this makes a request so a bad token is detected up front.
    """
    session = async_get_clientsession(hass)
    if uses_token(data):
        client = Client.from_token(data[CONF_ACCESS_TOKEN], session=session)
        await client.sonic.async_get_all_sonic_details()
        return client
    return await Client.async_login(
        data[CONF_USERNAME], data[CONF_PASSWORD], session=session
    )
