"""Config flow: nothing to choose, only check that the forecast can be read."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import OpenDpeConnectionError, OpenDpeDataError, fetch_forecast
from .const import DOMAIN


class OpenDpeConfigFlow(ConfigFlow, domain=DOMAIN):
    """Single entry, guaranteed by the manifest."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                await fetch_forecast(async_get_clientsession(self.hass))
            except OpenDpeConnectionError:
                errors["base"] = "cannot_connect"
            except OpenDpeDataError:
                errors["base"] = "invalid_response"
            else:
                return self.async_create_entry(title="Open DPE", data={})
        return self.async_show_form(step_id="user", errors=errors)
