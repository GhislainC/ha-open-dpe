"""Sensors: colour of each day ahead, whole forecast, next red and white days."""

from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.const import MATCH_ALL
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import COLOURS, CONF_DAYS, DEFAULT_DAYS, DOMAIN, MAX_DAYS
from .coordinator import OpenDpeConfigEntry, OpenDpeCoordinator, tempo_day
from .entity import OpenDpeEntity

_NEXT = {"rouge": "tempo_next_red", "blanc": "tempo_next_white"}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: OpenDpeConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    days = entry.options.get(CONF_DAYS, DEFAULT_DAYS)
    _remove_days_beyond(hass, entry, days)
    async_add_entities(
        [
            *(TempoDaySensor(coordinator, n) for n in range(1, days + 1)),
            TempoForecastSensor(coordinator),
            *(TempoNextSensor(coordinator, colour) for colour in _NEXT),
        ]
    )


@callback
def _remove_days_beyond(
    hass: HomeAssistant, entry: OpenDpeConfigEntry, days: int
) -> None:
    """Forget the sensors of the days no longer wanted.

    Left in the registry, they would stay as entities no longer provided.
    """
    registry = er.async_get(hass)
    for offset in range(days + 1, MAX_DAYS + 1):
        if entity_id := registry.async_get_entity_id(
            "sensor", DOMAIN, f"{entry.entry_id}_tempo_j{offset}"
        ):
            registry.async_remove(entity_id)


class OpenDpeSensor(OpenDpeEntity, SensorEntity):
    def __init__(self, coordinator: OpenDpeCoordinator, key: str) -> None:
        super().__init__(coordinator, key)
        # The same ids whatever the language of Home Assistant.
        self.entity_id = f"sensor.open_dpe_{key}"

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self._update_attrs()

    @callback
    def _handle_coordinator_update(self) -> None:
        self._update_attrs()
        super()._handle_coordinator_update()

    def _update_attrs(self) -> None:
        """Recompute the state from the forecast and the time."""
        raise NotImplementedError


class TempoDaySensor(OpenDpeSensor):
    """Forecast colour of the Tempo day ``offset`` days after the running one."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_translation_key = "tempo_day"
    # The day described changes every morning: a history of its details misleads.
    _unrecorded_attributes = frozenset({MATCH_ALL})

    def __init__(self, coordinator: OpenDpeCoordinator, offset: int) -> None:
        super().__init__(coordinator, f"tempo_j{offset}")
        self._offset = offset
        self._attr_options = list(COLOURS)
        self._attr_translation_placeholders = {"day": str(offset)}

    def _update_attrs(self) -> None:
        day = self.coordinator.day_ahead(self._offset)
        attributes = self.coordinator.describe(day) if day else {}
        self._attr_native_value = attributes.pop("color", None)
        self._attr_extra_state_attributes = attributes


class TempoForecastSensor(OpenDpeSensor):
    """The whole forecast, for dashboard cards."""

    _attr_native_unit_of_measurement = "d"
    _attr_translation_key = "tempo_forecast"
    _unrecorded_attributes = frozenset({"days", "fetched_at", "published_at"})

    def __init__(self, coordinator: OpenDpeCoordinator) -> None:
        super().__init__(coordinator, "tempo_forecast")

    def _update_attrs(self) -> None:
        forecast = self.coordinator.data
        published = forecast.published_at
        days = self.coordinator.upcoming()
        self._attr_native_value = len(days)
        self._attr_extra_state_attributes = {
            "days": [self.coordinator.describe(day) for day in days],
            "fetched_at": dt_util.as_local(forecast.fetched_at).isoformat(),
            "published_at": dt_util.as_local(published).isoformat()
            if published
            else None,
        }


class TempoNextSensor(OpenDpeSensor):
    """Date of the next day forecast with a given colour."""

    _attr_device_class = SensorDeviceClass.DATE

    def __init__(self, coordinator: OpenDpeCoordinator, colour: str) -> None:
        super().__init__(coordinator, _NEXT[colour])
        self._attr_translation_key = _NEXT[colour]
        self._colour = colour

    def _update_attrs(self) -> None:
        day = next(
            (d for d in self.coordinator.upcoming() if d.color == self._colour), None
        )
        self._attr_native_value = day.date if day else None
        self._attr_extra_state_attributes = (
            {
                "probability": day.probability,
                "reliable": day.reliable,
                "days_until": (day.date - tempo_day(dt_util.now())).days,
            }
            if day
            else {}
        )
