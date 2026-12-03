"""Config flow for Sonic Integration."""
from __future__ import annotations

import asyncio
from collections.abc import Mapping
from typing import Any

from aiohttp import ClientError
from herolabsapi import HeroLabsError, InvalidCredentialsError
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_ACCESS_TOKEN, CONF_PASSWORD, CONF_USERNAME
from homeassistant.data_entry_flow import FlowResult

from .auth import async_create_client, uses_token
from .const import DOMAIN, LOGGER

PASSWORD_SCHEMA = vol.Schema(
    {vol.Required(CONF_USERNAME): str, vol.Required(CONF_PASSWORD): str}
)
TOKEN_SCHEMA = vol.Schema({vol.Required(CONF_ACCESS_TOKEN): str})


class ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Sonic."""

    VERSION = 1

    _reauth_entry: config_entries.ConfigEntry | None = None

    async def _async_validate(self, data: Mapping[str, Any]) -> dict[str, str]:
        """Try to authenticate with the given data; return form errors (empty if OK)."""
        try:
            await async_create_client(self.hass, data)
        except InvalidCredentialsError:
            return {"base": "invalid_auth"}
        except (HeroLabsError, ClientError, asyncio.TimeoutError) as err:
            LOGGER.error("Error connecting to the Sonic API: %s", err)
            return {"base": "cannot_connect"}
        except Exception:  # pylint: disable=broad-except
            LOGGER.exception("Unexpected exception")
            return {"base": "unknown"}
        return {}

    async def async_step_user(self, user_input=None) -> FlowResult:
        """Let the user choose how they sign in to Hero Labs / Watergate."""
        return self.async_show_menu(step_id="user", menu_options=["password", "token"])

    async def async_step_password(self, user_input=None) -> FlowResult:
        """Sign in with email & password."""
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = await self._async_validate(user_input)
            if not errors:
                return self.async_create_entry(title="Sonic", data=user_input)

        return self.async_show_form(
            step_id="password", data_schema=PASSWORD_SCHEMA, errors=errors
        )

    async def async_step_token(self, user_input=None) -> FlowResult:
        """Sign in with an access token (for Sign in with Apple / Google accounts)."""
        errors: dict[str, str] = {}
        if user_input is not None:
            user_input = {CONF_ACCESS_TOKEN: _clean_token(user_input[CONF_ACCESS_TOKEN])}
            errors = await self._async_validate(user_input)
            if not errors:
                return self.async_create_entry(title="Sonic", data=user_input)

        return self.async_show_form(
            step_id="token", data_schema=TOKEN_SCHEMA, errors=errors
        )

    async def async_step_reauth(self, entry_data: Mapping[str, Any]) -> FlowResult:
        """Start reauthentication when the stored credentials stop working."""
        self._reauth_entry = self.hass.config_entries.async_get_entry(
            self.context["entry_id"]
        )
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None) -> FlowResult:
        """Ask for a new token, or a new password, for the existing entry."""
        assert self._reauth_entry is not None
        token_entry = uses_token(self._reauth_entry.data)
        errors: dict[str, str] = {}

        if user_input is not None:
            if token_entry:
                new_data = {CONF_ACCESS_TOKEN: _clean_token(user_input[CONF_ACCESS_TOKEN])}
            else:
                new_data = {**self._reauth_entry.data, **user_input}
            errors = await self._async_validate(new_data)
            if not errors:
                return self.async_update_reload_and_abort(
                    self._reauth_entry, data=new_data
                )

        if token_entry:
            schema = TOKEN_SCHEMA
        else:
            schema = vol.Schema({vol.Required(CONF_PASSWORD): str})
        return self.async_show_form(
            step_id="reauth_confirm", data_schema=schema, errors=errors
        )


def _clean_token(token: str) -> str:
    """Accept a token pasted with or without the 'Bearer ' prefix."""
    token = token.strip()
    if token.lower().startswith("bearer "):
        token = token[len("bearer "):].strip()
    return token
