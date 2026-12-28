"""The entities, from setup to outage."""

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import aiohttp
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import MATCH_ALL
from homeassistant.helpers import entity_registry as er
import pytest
from pytest_homeassistant.common import async_fire_time_changed

from custom_components.open_dpe.coordinator import tempo_day
from custom_components.open_dpe.diagnostics import async_get_config_entry_diagnostics

from .conftest import FEED, serve, setup_entry

FORECAST = "sensor.open_dpe_tempo_forecast"
RED = "sensor.open_dpe_tempo_next_red"
WHITE = "sensor.open_dpe_tempo_next_white"
J1 = "sensor.open_dpe_tempo_j1"


async def advance(hass, freezer, **delta):
    freezer.tick(timedelta(**delta))
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)


async def test_states(hass, aioclient_mock):
    serve(aioclient_mock)
    await setup_entry(hass)
    assert len(hass.states.async_entity_ids("sensor")) == 12
    for offset in range(1, 10):
        state = hass.states.get(f"sensor.open_dpe_tempo_j{offset}")
        assert state.state == FEED[offset - 1]["tempo_color"]
        assert state.attributes["date"] == FEED[offset - 1]["date"]
    assert hass.states.get(J1).name == "Open DPE Tempo colour D+1"

    red = hass.states.get(RED)
    assert red.state == "2026-12-30"
    assert red.attributes["days_until"] == 4
    assert red.attributes["probability"] == 0.77
    assert red.attributes["reliable"] is True
    white = hass.states.get(WHITE)
    assert white.state == "2027-01-04"
    assert white.attributes["reliable"] is False


def daily_sensors(hass):
    """The daily sensors with a state, by day."""
    return [n for n in range(1, 13) if hass.states.get(f"sensor.open_dpe_tempo_j{n}")]


async def set_days(hass, entry, days):
    result = await hass.config_entries.options.async_init(entry.entry_id)
    await hass.config_entries.options.async_configure(result["flow_id"], {"days": days})
    await hass.async_block_till_done()


async def test_fewer_days_leave_the_whole_forecast(hass, aioclient_mock):
    serve(aioclient_mock)
    await setup_entry(hass, {"days": 3})
    assert daily_sensors(hass) == [1, 2, 3]
    assert hass.states.get(FORECAST).state == "13"
    assert hass.states.get(RED).state == "2026-12-30"


async def test_most_days(hass, aioclient_mock):
    serve(aioclient_mock)
    await setup_entry(hass, {"days": 12})
    assert daily_sensors(hass) == list(range(1, 13))
    state = hass.states.get("sensor.open_dpe_tempo_j12")
    assert state.state == FEED[11]["tempo_color"]
    assert state.attributes["date"] == FEED[11]["date"]


async def test_changing_the_number_of_days(hass, aioclient_mock):
    serve(aioclient_mock)
    entry = await setup_entry(hass)
    registry = er.async_get(hass)
    registry.async_update_entity(
        "sensor.open_dpe_tempo_j5", new_entity_id="sensor.in_five_days"
    )
    await hass.async_block_till_done()

    await set_days(hass, entry, 3)
    assert daily_sensors(hass) == [1, 2, 3]
    assert not hass.states.get("sensor.in_five_days")
    assert len(er.async_entries_for_config_entry(registry, entry.entry_id)) == 6

    await set_days(hass, entry, 9)
    assert daily_sensors(hass) == [1, 2, 3, 4, 6, 7, 8, 9]
    assert registry.async_get("sensor.in_five_days")


def reliability(hass):
    """``reliable`` of the next red and white days, from each sensor showing it."""
    days = {d["date"]: d for d in hass.states.get(FORECAST).attributes["days"]}
    return [
        (
            hass.states.get(entity_id).attributes["reliable"],
            days[date]["reliable"],
            hass.states.get(f"sensor.open_dpe_tempo_j{offset}").attributes["reliable"],
        )
        for entity_id, date, offset in (
            (RED, "2026-12-30", 4),
            (WHITE, "2027-01-04", 9),
        )
    ]


async def test_changing_the_reliability_threshold(hass, aioclient_mock):
    serve(aioclient_mock)
    entry = await setup_entry(hass)
    assert reliability(hass) == [(True,) * 3, (False,) * 3]

    for min_margin, red, white in ((60, False, False), (3, True, True)):
        result = await hass.config_entries.options.async_init(entry.entry_id)
        await hass.config_entries.options.async_configure(
            result["flow_id"], {"min_margin": min_margin}
        )
        await hass.async_block_till_done()
        assert reliability(hass) == [(red,) * 3, (white,) * 3]


async def test_forecast_attributes_for_the_dashboard_card(hass, aioclient_mock):
    serve(aioclient_mock)
    await setup_entry(hass)
    state = hass.states.get(FORECAST)
    assert state.state == "13"
    assert state.attributes["days"][3] == {
        "date": "2026-12-30",
        "color": "rouge",
        "probability": 0.77,
        "probability_bleu": 0.19,
        "probability_blanc": 0.04,
        "probability_rouge": 0.77,
        "margin": 0.58,
        "reliable": True,
        "change_bleu": None,
        "change_blanc": None,
        "change_rouge": None,
        "history": [
            {
                "published_at": "2026-12-26T14:45:44+01:00",
                "probability_bleu": 0.19,
                "probability_blanc": 0.04,
                "probability_rouge": 0.77,
            }
        ],
    }
    assert state.attributes["fetched_at"] == "2026-12-26T14:00:00+01:00"
    assert state.attributes["published_at"] == "2026-12-26T14:45:44+01:00"
    assert state.attributes["attribution"] == "Data from open-dpe.fr (CC BY 4.0)"


async def test_shifting_attributes_are_not_recorded(hass, aioclient_mock):
    serve(aioclient_mock)
    await setup_entry(hass)
    for offset in range(1, 10):
        state = hass.states.get(f"sensor.open_dpe_tempo_j{offset}")
        assert MATCH_ALL in state.state_info["unrecorded_attributes"]
        assert "date" in state.attributes
    for entity_id in (RED, WHITE):
        state = hass.states.get(entity_id)
        assert MATCH_ALL not in state.state_info["unrecorded_attributes"]


@pytest.mark.parametrize(
    ("now", "first", "count", "days_until"),
    [
        ("2026-12-27 00:30:00+01:00", "2026-12-27", "13", 4),
        ("2026-12-27 05:59:00+01:00", "2026-12-27", "13", 4),
        ("2026-12-27 06:00:00+01:00", "2026-12-28", "12", 3),
    ],
)
async def test_day_starts_at_six(
    hass, aioclient_mock, freezer, now, first, count, days_until
):
    freezer.move_to(now)
    serve(aioclient_mock)
    await setup_entry(hass)
    assert hass.states.get(J1).attributes["date"] == first
    assert hass.states.get(FORECAST).state == count
    assert hass.states.get(RED).attributes["days_until"] == days_until


async def test_six_shifts_the_days_without_new_data(hass, aioclient_mock, freezer):
    freezer.move_to("2026-12-27 05:59:00+01:00")
    serve(aioclient_mock)
    await setup_entry(hass)
    assert hass.states.get(J1).attributes["date"] == "2026-12-27"
    serve(aioclient_mock, exc=aiohttp.ClientError())
    await advance(hass, freezer, minutes=1, seconds=1)
    assert hass.states.get(J1).attributes["date"] == "2026-12-28"
    assert hass.states.get(RED).attributes["days_until"] == 3


@pytest.mark.parametrize("day", ["2027-03-28", "2027-10-31"])
def test_six_on_a_clock_change_day(day):
    zone = ZoneInfo("Europe/Paris")
    six = datetime.fromisoformat(f"{day} 06:00:00").replace(tzinfo=zone)
    assert tempo_day(six) == six.date()
    assert tempo_day(six.replace(hour=5, minute=59)) == six.date() - timedelta(days=1)


async def test_outage(hass, aioclient_mock, freezer):
    serve(aioclient_mock)
    entry = await setup_entry(hass)
    serve(aioclient_mock, exc=aiohttp.ClientError())
    await advance(hass, freezer, hours=1, seconds=1)
    assert not entry.runtime_data.last_update_success
    assert hass.states.get(FORECAST).state != "unavailable"
    await advance(hass, freezer, hours=22)
    assert hass.states.get(FORECAST).state != "unavailable"
    await advance(hass, freezer, hours=2)
    for entity_id in (FORECAST, J1, RED, WHITE):
        assert hass.states.get(entity_id).state == "unavailable"
    serve(aioclient_mock)
    await advance(hass, freezer, hours=1, seconds=1)
    assert hass.states.get(J1).state == "bleu"


async def test_no_red_day_and_short_feed(hass, aioclient_mock):
    serve(aioclient_mock, json=FEED[:3], headers={})
    await setup_entry(hass)
    assert hass.states.get(RED).state == "unknown"
    assert hass.states.get("sensor.open_dpe_tempo_j4").state == "unknown"
    assert hass.states.get(FORECAST).attributes["published_at"] is None


async def test_setup_retries_then_unloads(hass, aioclient_mock):
    serve(aioclient_mock, status=503)
    entry = await setup_entry(hass)
    assert entry.state is ConfigEntryState.SETUP_RETRY
    serve(aioclient_mock)
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED
    diagnostics = await async_get_config_entry_diagnostics(hass, entry)
    assert len(diagnostics["days"]) == 13
    assert await hass.config_entries.async_unload(entry.entry_id)
