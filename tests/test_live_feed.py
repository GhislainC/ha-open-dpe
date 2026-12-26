"""The feed served today, against the format of the saved one.

Skipped unless ``OPEN_DPE_FEED`` names a downloaded answer of the site: the
tests have no network, and must not depend on it.
"""

import json
import os
from pathlib import Path

import pytest

from custom_components.open_dpe.api import parse_forecast

from .conftest import FEED

PATH = os.environ.get("OPEN_DPE_FEED", "")

pytestmark = pytest.mark.skipif(not PATH, reason="OPEN_DPE_FEED is not set")


@pytest.fixture
def feed():
    return json.loads(Path(PATH).read_text(encoding="utf-8"))


def fields(row):
    assert isinstance(row, dict), f"a day is not an object: {row!r}"
    return {name: type(value).__name__ for name, value in row.items()}


def test_format(feed):
    assert isinstance(feed, list) and feed, "the feed is not a list of days"
    expected = fields(FEED[0])
    for index, row in enumerate(feed):
        assert fields(row) == expected, f"day {index} has another format"


def test_parse(feed):
    parse_forecast(feed)
