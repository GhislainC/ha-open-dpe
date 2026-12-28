"""Config flow: the settings, and check the forecast can be read."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
    OptionsFlowWithReload,
)
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
)
import probatio

from .api import OpenDpeConnectionError, OpenDpeDataError, fetch_forecast
from .const import (
    CONF_DAYS,
    CONF_MIN_MARGIN,
    DEFAULT_DAYS,
    DEFAULT_MIN_MARGIN,
    DOMAIN,
    MAX_DAYS,
)

_SCHEMA = probatio.Schema(
    {
        probatio.Required(CONF_DAYS, default=DEFAULT_DAYS): probatio.All(
            NumberSelector(
                NumberSelectorConfig(
                    min=1, max=MAX_DAYS, step=1, mode=NumberSelectorMode.BOX
                )
            ),
            # The selector returns a float.
            probatio.Coerce(int),
        ),
        probatio.Required(CONF_MIN_MARGIN, default=DEFAULT_MIN_MARGIN): probatio.All(
            NumberSelector(
                NumberSelectorConfig(
                    min=0,
                    max=100,
                    step=1,
                    unit_of_measurement="%",
                    mode=NumberSelectorMode.BOX,
                )
            ),
            probatio.Coerce(int),
        ),
    }
)


class OpenDpeConfigFlow(ConfigFlow, domain=DOMAIN):
    """Single entry, guaranteed by the manifest."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return OpenDpeOptionsFlow()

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
                return self.async_create_entry(
                    title="Open DPE", data={}, options=user_input
                )
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(_SCHEMA, user_input),
            errors=errors,
        )


class OpenDpeOptionsFlow(OptionsFlowWithReload):
    """Change the settings."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(
                _SCHEMA,
                {CONF_MIN_MARGIN: DEFAULT_MIN_MARGIN} | self.config_entry.options,
            ),
        )
