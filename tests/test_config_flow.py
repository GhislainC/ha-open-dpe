"""Adding the integration."""

import aiohttp
from homeassistant.config_entries import SOURCE_USER
from homeassistant.data_entry_flow import FlowResultType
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
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["errors"] == {"base": error}
    serve(aioclient_mock)
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()


async def test_single_entry(hass, aioclient_mock):
    serve(aioclient_mock)
    await setup_entry(hass)
    result = await start(hass)
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "single_instance_allowed"
