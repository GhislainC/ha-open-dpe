"""Parsing of the feed."""

import pytest

from custom_components.open_dpe.api import OpenDpeDataError, parse_forecast

from .conftest import FEED


def row(**changes):
    return FEED[0] | changes


def test_saved_feed():
    days = parse_forecast(FEED)
    assert len(days) == len(FEED)
    assert [d.date for d in days] == sorted(d.date for d in days)
    assert [d.color for d in days] == [r["tempo_color"] for r in FEED]


def test_order_does_not_matter():
    assert parse_forecast(FEED[::-1]) == parse_forecast(FEED)


@pytest.mark.parametrize(
    ("bleu", "blanc", "rouge", "margin", "reliable"),
    [
        (0.5, 0.35, 0.15, 0.15, True),
        (0.49, 0.35, 0.16, 0.14, False),
        (0.33, 0.33, 0.34, 0.01, False),
        (0.0, 0.0, 1.0, 1.0, True),
    ],
)
def test_margin(bleu, blanc, rouge, margin, reliable):
    (day,) = parse_forecast(
        [row(probability_bleu=bleu, probability_blanc=blanc, probability_rouge=rouge)]
    )
    assert (day.margin, day.reliable) == (margin, reliable)


@pytest.mark.parametrize(
    ("min_margin", "reliable"), [(0, True), (14, True), (15, True), (16, False)]
)
def test_chosen_threshold(min_margin, reliable):
    payload = [
        row(probability_bleu=0.5, probability_blanc=0.35, probability_rouge=0.15)
    ]
    (day,) = parse_forecast(payload, min_margin)
    assert day.reliable is reliable


@pytest.mark.parametrize(
    "payload",
    [
        [],
        {},
        None,
        ["2026-12-27"],
        [{k: v for k, v in FEED[0].items() if k != "probability_rouge"}],
        [row(tempo_color="vert")],
        [row(date="demain")],
        [row(date=None)],
        [row(probability=1.2)],
        [row(probability="0.5")],
        [row(probability_bleu=True)],
        [row(), row()],
    ],
)
def test_invalid(payload):
    with pytest.raises(OpenDpeDataError):
        parse_forecast(payload)
