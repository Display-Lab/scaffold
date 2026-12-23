from types import SimpleNamespace

import pandas as pd
import pytest

from src.pictoralist.pictoralist import Pictoralist

GOAL = "http://purl.obolibrary.org/obo/PSDO_0000094"
PEER_TOP_10 = "http://purl.obolibrary.org/obo/PSDO_0000129"


@pytest.fixture
def pictoralist():
    performance_data = pd.DataFrame(
        {
            "period.start": ["2024-11-01", "2024-12-01", "2025-01-01"],
            "measure": ["PONV05"] * 3,
            "measureScore.rate": [0.5, 0.5, 0.75],
            "measureScore.denominator": [100, 100, 100],
            GOAL: [0.9, 0.9, 0.9],
            PEER_TOP_10: [0.8, 0.82, 0.866],
        }
    )
    selected_candidate = {
        "measure_name": "PONV05",
        "measure_title": "PONV-05",
        "template_id": "template",
        "template_name": "Not Top Performer",
        "display": "bar chart",
        "message_text": "[recipient performance level], [comparator performance level]",
        "comparator_type": "Peer Top 10%",
        "acceptable_by": ["Social Worse"],
    }
    settings = SimpleNamespace(
        log_level="WARNING",
        generate_image=True,
        cache_image=False,
        display_window=6,
        plot_goal_line=True,
    )
    return Pictoralist(performance_data, selected_candidate, settings)


def test_performance_comparator_and_goal_use_the_same_scale(pictoralist):
    pictoralist.prep_data_for_graphing()

    latest = pictoralist.performance_data.iloc[-1]
    assert latest["performance_level"] == pytest.approx(75.0)
    assert latest["comparator_level"] == pytest.approx(86.6)
    assert latest["goal_percent"] == pytest.approx(90.0)


def test_message_text_shows_comparator_as_percentage(pictoralist):
    pictoralist.prep_data_for_graphing()
    pictoralist.finalize_text()

    assert pictoralist.message_text == "75.0% (75/100 cases), 86.6%"
