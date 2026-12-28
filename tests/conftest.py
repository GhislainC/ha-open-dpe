"""Shared fixtures."""

import json
from pathlib import Path

import pytest
from pytest_homeassistant.common import MockConfigEntry

from custom_components.open_dpe.const import DOMAIN, TEMPO_URL

# A real answer of the site, saved on 2026-12-26 (CC BY 4.0).
FEED = json.loads((Path(__file__).parent / "fixtures" / "tempo_days.json").read_text())
NOW = "2026-12-26 14:00:00+01:00"
PUBLISHED = "Sat, 26 Dec 2026 13:45:44 GMT"


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    yield


@pytest.fixture(autouse=True)
async def paris(hass, freezer):
    await hass.config.async_set_time_zone("Europe/Paris")
    freezer.move_to(NOW)


def serve(aioclient_mock, **response):
    """Make the feed answer ``response``, the saved one by default."""
    aioclient_mock.clear_requests()
    response.setdefault("headers", {"Last-Modified": PUBLISHED})
    if not {"exc", "text", "status"} & response.keys():
        response.setdefault("json", FEED)
    aioclient_mock.get(TEMPO_URL, **response)


async def setup_entry(hass, options=None) -> MockConfigEntry:
    entry = MockConfigEntry(
        domain=DOMAIN, title="Open DPE", data={}, options=options or {}
    )
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry
