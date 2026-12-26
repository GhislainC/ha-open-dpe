"""Sensors: colour of each day ahead, whole forecast, next red and white days."""

from __future__ import annotations

from datetime import date
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .api import TempoDay
from .const import COLOURS, FORECAST_DAYS
from .coordinator import OpenDpeConfigEntry, OpenDpeCoordinator, tempo_day
from .entity import OpenDpeEntity

_NEXT = {"rouge": "tempo_next_red", "blanc": "tempo_next_white"}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: OpenDpeConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(
        [
            *(TempoDaySensor(coordinator, n) for n in range(1, FORECAST_DAYS + 1)),
            TempoForecastSensor(coordinator),
            *(TempoNextSensor(coordinator, colour) for colour in _NEXT),
        ]
    )


class OpenDpeSensor(OpenDpeEntity, SensorEntity):
    def __init__(self, coordinator: OpenDpeCoordinator, key: str) -> None:
        super().__init__(coordinator, key)
        # The same ids whatever the language of Home Assistant.
        self.entity_id = f"sensor.open_dpe_{key}"


class TempoDaySensor(OpenDpeSensor):
    """Forecast colour of the Tempo day ``offset`` days after the running one."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = list(COLOURS)
    _attr_translation_key = "tempo_day"

    def __init__(self, coordinator: OpenDpeCoordinator, offset: int) -> None:
        super().__init__(coordinator, f"tempo_j{offset}")
        self._offset = offset
        self._attr_translation_placeholders = {"day": str(offset)}

    @property
    def _day(self) -> TempoDay | None:
        return self.coordinator.day_ahead(self._offset)

    @property
    def native_value(self) -> str | None:
        return day.color if (day := self._day) else None

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        if not (day := self._day):
            return None
        attributes = day.as_dict()
        del attributes["color"]
        return attributes


class TempoForecastSensor(OpenDpeSensor):
    """The whole forecast, for dashboard cards."""

    _attr_native_unit_of_measurement = "d"
    _attr_translation_key = "tempo_forecast"
    _unrecorded_attributes = frozenset({"days", "fetched_at", "published_at"})

    def __init__(self, coordinator: OpenDpeCoordinator) -> None:
        super().__init__(coordinator, "tempo_forecast")

    @property
    def native_value(self) -> int:
        return len(self.coordinator.upcoming())

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        forecast = self.coordinator.data
        published = forecast.published_at
        return {
            "days": [day.as_dict() for day in self.coordinator.upcoming()],
            "fetched_at": dt_util.as_local(forecast.fetched_at).isoformat(),
            "published_at": dt_util.as_local(published).isoformat() if published else None,
        }


class TempoNextSensor(OpenDpeSensor):
    """Date of the next day forecast with a given colour."""

    _attr_device_class = SensorDeviceClass.DATE

    def __init__(self, coordinator: OpenDpeCoordinator, colour: str) -> None:
        super().__init__(coordinator, _NEXT[colour])
        self._attr_translation_key = _NEXT[colour]
        self._colour = colour

    @property
    def _day(self) -> TempoDay | None:
        return next((d for d in self.coordinator.upcoming() if d.color == self._colour), None)

    @property
    def native_value(self) -> date | None:
        return day.date if (day := self._day) else None

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        if not (day := self._day):
            return None
        return {
            "probability": day.probability,
            "reliable": day.reliable,
            "days_until": (day.date - tempo_day(dt_util.now())).days,
        }
