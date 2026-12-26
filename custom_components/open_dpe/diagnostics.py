"""Diagnostics: the forecast as parsed. It holds nothing personal."""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant

from .coordinator import OpenDpeConfigEntry


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: OpenDpeConfigEntry
) -> dict[str, Any]:
    coordinator = entry.runtime_data
    forecast = coordinator.data
    return {
        "last_update_success": coordinator.last_update_success,
        "fetched_at": forecast.fetched_at.isoformat(),
        "published_at": forecast.published_at.isoformat()
        if forecast.published_at
        else None,
        "days": [day.as_dict() for day in forecast.days],
    }
