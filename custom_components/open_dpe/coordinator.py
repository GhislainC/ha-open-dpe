"""Poll the forecast and keep the last good one."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime, timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import OpenDpeError, TempoDay, fetch_forecast
from .const import (
    CONF_MIN_MARGIN,
    DAY_START_HOUR,
    DEFAULT_MIN_MARGIN,
    DOMAIN,
    MAX_AGE,
    UPDATE_INTERVAL,
)
from .history import ForecastHistory

_LOGGER = logging.getLogger(__name__)

type OpenDpeConfigEntry = ConfigEntry[OpenDpeCoordinator]


@dataclass(frozen=True)
class Forecast:
    days: tuple[TempoDay, ...]
    fetched_at: datetime
    published_at: datetime | None


def tempo_day(now: datetime) -> date:
    """The Tempo day running at local time ``now``."""
    return (now - timedelta(hours=DAY_START_HOUR)).date()


def _after(days: Iterable[TempoDay], today: date) -> list[TempoDay]:
    return [day for day in days if day.date > today]


class OpenDpeCoordinator(DataUpdateCoordinator[Forecast]):
    """The Tempo forecast."""

    config_entry: OpenDpeConfigEntry

    def __init__(self, hass: HomeAssistant, entry: OpenDpeConfigEntry) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=UPDATE_INTERVAL,
        )
        self.history = ForecastHistory(hass)

    async def _async_setup(self) -> None:
        await self.history.async_load()

    async def _async_update_data(self) -> Forecast:
        try:
            days, published_at = await fetch_forecast(
                async_get_clientsession(self.hass),
                self.config_entry.options.get(CONF_MIN_MARGIN, DEFAULT_MIN_MARGIN),
            )
        except OpenDpeError as err:
            raise UpdateFailed(str(err)) from err
        fetched_at = dt_util.utcnow()
        today = tempo_day(dt_util.now())
        await self.history.async_record(
            _after(days, today), published_at or fetched_at, today
        )
        return Forecast(days, fetched_at, published_at)

    @property
    def fresh(self) -> bool:
        return (
            self.data is not None and dt_util.utcnow() - self.data.fetched_at <= MAX_AGE
        )

    def upcoming(self) -> list[TempoDay]:
        """The days after today's, which the feed lists until its morning update."""
        return _after(self.data.days, tempo_day(dt_util.now()))

    def day(self, when: date) -> TempoDay | None:
        return next((day for day in self.upcoming() if day.date == when), None)

    def day_ahead(self, offset: int) -> TempoDay | None:
        return self.day(tempo_day(dt_util.now()) + timedelta(days=offset))

    def describe(self, day: TempoDay) -> dict[str, Any]:
        """A day as the entities show it: its forecast and its trend."""
        return {**day.as_dict(), **self.history.trend(day)}

    @callback
    def async_start_clock(self) -> CALLBACK_TYPE:
        """Rewrite the states every hour.

        Days shift at 6:00, and the forecast expires, without new data: the
        coordinator stays silent after the first of several failed updates.
        """

        @callback
        def _tick(_now: datetime) -> None:
            self.async_update_listeners()

        return async_track_time_change(self.hass, _tick, minute=0, second=0)
