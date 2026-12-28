"""Remember what each publication said about each day, to show its trend."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import date, datetime
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .api import TempoDay
from .const import COLOURS, STORAGE_KEY, STORAGE_VERSION

_PROBABILITIES = tuple(f"probability_{colour}" for colour in COLOURS)

# The records of each day, by ISO date, oldest first.
type _Records = dict[str, list[dict[str, Any]]]


def _changed(records: list[dict[str, Any]] | None, day: TempoDay) -> bool:
    return not records or any(
        records[-1][key] != getattr(day, key) for key in _PROBABILITIES
    )


class ForecastHistory:
    """The successive forecasts of the days to come, kept across restarts."""

    def __init__(self, hass: HomeAssistant) -> None:
        self._store: Store[_Records] = Store(hass, STORAGE_VERSION, STORAGE_KEY)
        self._records: _Records = {}

    async def async_load(self) -> None:
        self._records = await self._store.async_load() or {}

    async def async_record(
        self, days: Iterable[TempoDay], at: datetime, today: date
    ) -> None:
        """Add the forecast of ``days``, if it says something new."""
        days = tuple(days)
        if not any(
            _changed(self._records.get(day.date.isoformat()), day) for day in days
        ):
            return
        # Every day gets a record, so that one which did not move shows it.
        records = {
            when: past
            for when, past in self._records.items()
            if date.fromisoformat(when) > today
        }
        for day in days:
            when = day.date.isoformat()
            record = {
                "published_at": at.isoformat(),
                **{key: getattr(day, key) for key in _PROBABILITIES},
            }
            records[when] = [*records.get(when, []), record]
        # Only now: the entities may be rewritten while the file is, with the old
        # forecast.
        await self._store.async_save(records)
        self._records = records

    def trend(self, day: TempoDay) -> dict[str, Any]:
        """The change since the previous publication, and every record of ``day``."""
        records = self._records.get(day.date.isoformat(), [])
        previous = records[-2] if len(records) > 1 else None
        return {
            **{
                f"change_{colour}": round(records[-1][key] - previous[key], 2)
                if previous
                else None
                for colour, key in zip(COLOURS, _PROBABILITIES, strict=True)
            },
            "history": [
                {
                    **record,
                    "published_at": dt_util.as_local(
                        datetime.fromisoformat(record["published_at"])
                    ).isoformat(),
                }
                for record in records
            ],
        }

    async def async_remove(self) -> None:
        await self._store.async_remove()
