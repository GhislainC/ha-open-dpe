"""Adding the integration."""

import aiohttp
from homeassistant.config_entries import SOURCE_USER
from homeassistant.data_entry_flow import FlowResultType, InvalidData
import pytest

from custom_components.open_dpe.const import DOMAIN

from .conftest import serve, setup_entry


async def start(hass):
    return await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )


async def test_success(hass, aioclient_mock):
    serve(aioclient_mock)
    result = await start(hass)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Open DPE"
    assert result["data"] == {}
    assert result["options"] == {"days": 9, "min_margin": 15}
    await hass.async_block_till_done()


def suggested(result, field="days"):
    """The value the form is prefilled with."""
    key = next(k for k in result["data_schema"].schema if k == field)
    return key.description["suggested_value"]


async def test_chosen_number_of_days(hass, aioclient_mock):
    serve(aioclient_mock)
    result = await start(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"days": 3.0, "min_margin": 20.0}
    )
    await hass.async_block_till_done()
    assert result["options"] == {"days": 3, "min_margin": 20}
    assert all(type(value) is int for value in result["options"].values())
    assert hass.states.get("sensor.open_dpe_tempo_j3")
    assert not hass.states.get("sensor.open_dpe_tempo_j4")


@pytest.mark.parametrize(
    "user_input",
    [{"days": 0}, {"days": 13}, {"min_margin": -1}, {"min_margin": 101}],
)
async def test_setting_out_of_range(hass, user_input):
    result = await start(hass)
    with pytest.raises(InvalidData):
        await hass.config_entries.flow.async_configure(result["flow_id"], user_input)


async def test_options(hass, aioclient_mock):
    serve(aioclient_mock)
    entry = await setup_entry(hass, {"days": 5})
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    assert suggested(result) == 5
    assert suggested(result, "min_margin") == 15
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"days": 2, "min_margin": 30}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options == {"days": 2, "min_margin": 30}
    await hass.async_block_till_done()


@pytest.mark.parametrize(
    ("response", "error"),
    [
        ({"exc": aiohttp.ClientError()}, "cannot_connect"),
        ({"exc": TimeoutError()}, "cannot_connect"),
        ({"status": 500}, "cannot_connect"),
        ({"text": "<html>"}, "invalid_response"),
        ({"json": []}, "invalid_response"),
    ],
)
async def test_errors_then_success(hass, aioclient_mock, response, error):
    serve(aioclient_mock, **response)
    result = await start(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"days": 4, "min_margin": 25}
    )
    assert result["errors"] == {"base": error}
    assert suggested(result) == 4
    assert suggested(result, "min_margin") == 25
    serve(aioclient_mock)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {"days": suggested(result), "min_margin": suggested(result, "min_margin")},
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["options"] == {"days": 4, "min_margin": 25}
    await hass.async_block_till_done()


async def test_single_entry(hass, aioclient_mock):
    serve(aioclient_mock)
    await setup_entry(hass)
    result = await start(hass)
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "single_instance_allowed"
