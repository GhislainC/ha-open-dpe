"""Read the Open DPE Tempo forecast."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from email.utils import parsedate_to_datetime
from typing import Any

import aiohttp

from .const import COLOURS, DEFAULT_MIN_MARGIN, TEMPO_URL, USER_AGENT

_TIMEOUT = aiohttp.ClientTimeout(total=20)


class OpenDpeError(Exception):
    """The forecast could not be read."""


class OpenDpeConnectionError(OpenDpeError):
    """The site did not answer."""


class OpenDpeDataError(OpenDpeError):
    """The site answered something that is not a forecast."""


@dataclass(frozen=True)
class TempoDay:
    """The forecast for one day."""

    date: date
    color: str
    probability: float
    probability_bleu: float
    probability_blanc: float
    probability_rouge: float
    # In percent, as the user sets it.
    min_margin: int = DEFAULT_MIN_MARGIN

    @property
    def margin(self) -> float:
        """Lead of the most probable colour over the next one."""
        first, second, _ = sorted(
            (self.probability_bleu, self.probability_blanc, self.probability_rouge),
            reverse=True,
        )
        return round(first - second, 2)

    @property
    def reliable(self) -> bool:
        return self.margin >= self.min_margin / 100

    def as_dict(self) -> dict[str, Any]:
        return {
            "date": self.date.isoformat(),
            "color": self.color,
            "probability": self.probability,
            "probability_bleu": self.probability_bleu,
            "probability_blanc": self.probability_blanc,
            "probability_rouge": self.probability_rouge,
            "margin": self.margin,
            "reliable": self.reliable,
        }


def _probability(row: dict, key: str) -> float:
    value = row[key]
    if (
        isinstance(value, bool)
        or not isinstance(value, int | float)
        or not 0 <= value <= 1
    ):
        raise ValueError(f"{key} is not a probability: {value!r}")
    return float(value)


def _parse_day(row: dict, min_margin: int) -> TempoDay:
    color = row["tempo_color"]
    if color not in COLOURS:
        raise ValueError(f"unknown colour: {color!r}")
    return TempoDay(
        date=date.fromisoformat(row["date"]),
        color=color,
        probability=_probability(row, "probability"),
        probability_bleu=_probability(row, "probability_bleu"),
        probability_blanc=_probability(row, "probability_blanc"),
        probability_rouge=_probability(row, "probability_rouge"),
        min_margin=min_margin,
    )


def parse_forecast(
    payload: Any, min_margin: int = DEFAULT_MIN_MARGIN
) -> tuple[TempoDay, ...]:
    """Every day of the feed, oldest first. Anything unexpected is an error."""
    if not isinstance(payload, list) or not payload:
        raise OpenDpeDataError("the forecast is not a list of days")
    try:
        days = sorted(
            (_parse_day(row, min_margin) for row in payload), key=lambda day: day.date
        )
    except (KeyError, TypeError, ValueError) as err:
        raise OpenDpeDataError(f"invalid forecast: {err!r}") from err
    if len({day.date for day in days}) != len(days):
        raise OpenDpeDataError("the forecast lists the same day twice")
    return tuple(days)


def _published_at(header: str | None) -> datetime | None:
    if not header:
        return None
    try:
        return parsedate_to_datetime(header)
    except ValueError:
        return None


async def fetch_forecast(
    session: aiohttp.ClientSession, min_margin: int = DEFAULT_MIN_MARGIN
) -> tuple[tuple[TempoDay, ...], datetime | None]:
    """The forecast and when the site published it."""
    try:
        async with session.get(
            TEMPO_URL, headers={"User-Agent": USER_AGENT}, timeout=_TIMEOUT
        ) as response:
            response.raise_for_status()
            payload = await response.json(content_type=None)
            published_at = _published_at(response.headers.get("Last-Modified"))
    except (aiohttp.ClientError, TimeoutError) as err:
        raise OpenDpeConnectionError(f"cannot reach open-dpe.fr: {err!r}") from err
    except ValueError as err:
        raise OpenDpeDataError(f"the answer is not JSON: {err}") from err
    return parse_forecast(payload, min_margin), published_at
