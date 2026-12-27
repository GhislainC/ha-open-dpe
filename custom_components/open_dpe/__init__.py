"""Open DPE: the Tempo day colour forecast of open-dpe.fr."""

from __future__ import annotations

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .coordinator import OpenDpeConfigEntry, OpenDpeCoordinator
from .history import ForecastHistory

PLATFORMS = [Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: OpenDpeConfigEntry) -> bool:
    coordinator = OpenDpeCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(coordinator.async_start_clock())
    return True


async def async_unload_entry(hass: HomeAssistant, entry: OpenDpeConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: OpenDpeConfigEntry) -> None:
    await ForecastHistory(hass).async_remove()
