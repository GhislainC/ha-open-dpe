"""The trend of each day, from one publication to the next."""

from copy import deepcopy
from datetime import date, timedelta
from unittest.mock import patch

from homeassistant.const import MATCH_ALL
from pytest_homeassistant.common import async_fire_time_changed

from custom_components.open_dpe.const import STORAGE_KEY

from .conftest import FEED, serve, setup_entry

J1 = "sensor.open_dpe_tempo_j1"
J2 = "sensor.open_dpe_tempo_j2"
J4 = "sensor.open_dpe_tempo_j4"

FIRST = "2026-12-26T14:45:44+01:00"
SECOND = "2026-12-27T07:00:00+01:00"
SECOND_HEADERS = {"Last-Modified": "Sun, 27 Dec 2026 06:00:00 GMT"}


def revised() -> list[dict]:
    """The saved feed, with 30 December less likely to be red."""
    feed = deepcopy(FEED)
    feed[3].update(probability=0.55, probability_bleu=0.4, probability_rouge=0.55)
    return feed


def changes(state) -> list[float | None]:
    return [state.attributes[f"change_{c}"] for c in ("bleu", "blanc", "rouge")]


async def advance(hass, freezer, **delta):
    freezer.tick(timedelta(**delta))
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)


async def test_first_publication(hass, aioclient_mock, hass_storage):
    serve(aioclient_mock)
    await setup_entry(hass)
    state = hass.states.get(J4)
    assert changes(state) == [None, None, None]
    assert state.attributes["history"] == [
        {
            "published_at": FIRST,
            "probability_bleu": 0.19,
            "probability_blanc": 0.04,
            "probability_rouge": 0.77,
        }
    ]
    assert len(hass_storage[STORAGE_KEY]["data"]) == 13


async def test_new_publication(hass, aioclient_mock, freezer):
    serve(aioclient_mock)
    await setup_entry(hass)
    serve(aioclient_mock, json=revised(), headers=SECOND_HEADERS)
    await advance(hass, freezer, hours=1, seconds=1)

    state = hass.states.get(J4)
    assert changes(state) == [0.21, 0.0, -0.22]
    assert [r["published_at"] for r in state.attributes["history"]] == [FIRST, SECOND]
    assert [r["probability_rouge"] for r in state.attributes["history"]] == [0.77, 0.55]
    # A day which did not move says so.
    assert changes(hass.states.get(J1)) == [0.0, 0.0, 0.0]
    days = hass.states.get("sensor.open_dpe_tempo_forecast").attributes["days"]
    assert days[3]["change_rouge"] == -0.22


async def test_trend_unchanged_while_saving(hass, aioclient_mock, freezer):
    serve(aioclient_mock)
    entry = await setup_entry(hass)
    coordinator = entry.runtime_data
    day = coordinator.day(date(2026, 12, 30))
    during = []

    async def save(data):
        during.append(coordinator.history.trend(day)["change_rouge"])

    serve(aioclient_mock, json=revised(), headers=SECOND_HEADERS)
    with patch.object(coordinator.history._store, "async_save", save):
        await advance(hass, freezer, hours=1, seconds=1)
    assert during == [None]
    assert hass.states.get(J4).attributes["change_rouge"] == -0.22


async def test_same_forecast_again(hass, aioclient_mock, freezer):
    serve(aioclient_mock)
    await setup_entry(hass)
    serve(aioclient_mock, headers=SECOND_HEADERS)
    await advance(hass, freezer, hours=1, seconds=1)
    assert len(hass.states.get(J4).attributes["history"]) == 1
    assert changes(hass.states.get(J4)) == [None, None, None]


async def test_trend_follows_the_date(hass, aioclient_mock, freezer):
    freezer.move_to("2026-12-27 04:00:00+01:00")
    serve(aioclient_mock)
    await setup_entry(hass)
    serve(aioclient_mock, json=revised(), headers=SECOND_HEADERS)
    await advance(hass, freezer, hours=1, seconds=1)
    assert hass.states.get(J4).attributes["date"] == "2026-12-30"
    assert hass.states.get(J4).attributes["change_rouge"] == -0.22
    await advance(hass, freezer, hours=1)
    state = hass.states.get("sensor.open_dpe_tempo_j3")
    assert state.attributes["date"] == "2026-12-30"
    assert state.attributes["change_rouge"] == -0.22


async def test_past_days_are_dropped(hass, aioclient_mock, freezer, hass_storage):
    serve(aioclient_mock)
    await setup_entry(hass)
    freezer.move_to("2026-12-28 07:00:00+01:00")
    serve(aioclient_mock, json=revised(), headers=SECOND_HEADERS)
    await advance(hass, freezer, seconds=1)
    assert min(hass_storage[STORAGE_KEY]["data"]) == "2026-12-29"


async def test_kept_across_a_reload(hass, aioclient_mock):
    serve(aioclient_mock)
    entry = await setup_entry(hass)
    serve(aioclient_mock, json=revised(), headers=SECOND_HEADERS)
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get(J4).attributes["change_rouge"] == -0.22


async def test_loaded_from_storage(hass, aioclient_mock, hass_storage):
    hass_storage[STORAGE_KEY] = {
        "version": 1,
        "key": STORAGE_KEY,
        "data": {
            "2026-12-30": [
                {
                    "published_at": "2026-12-25T14:00:00+00:00",
                    "probability_bleu": 0.5,
                    "probability_blanc": 0.0,
                    "probability_rouge": 0.5,
                }
            ]
        },
    }
    serve(aioclient_mock)
    await setup_entry(hass)
    assert changes(hass.states.get(J4)) == [-0.31, 0.04, 0.27]


async def test_no_publication_date(hass, aioclient_mock):
    serve(aioclient_mock, headers={})
    await setup_entry(hass)
    history = hass.states.get(J2).attributes["history"]
    assert history[0]["published_at"] == "2026-12-26T14:00:00+01:00"


async def test_removing_the_entry_deletes_the_history(
    hass, aioclient_mock, hass_storage
):
    serve(aioclient_mock)
    entry = await setup_entry(hass)
    assert STORAGE_KEY in hass_storage
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert STORAGE_KEY not in hass_storage


async def test_history_is_not_recorded(hass, aioclient_mock):
    """The day sensors record none of their attributes, so not this one."""
    serve(aioclient_mock)
    await setup_entry(hass)
    info = hass.states.get(J1).state_info
    assert MATCH_ALL in info["unrecorded_attributes"]
