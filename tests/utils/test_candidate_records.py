import pandas as pd
import pytest
from rdflib import RDF, BNode, Graph, Literal, URIRef

from src import context
from src.utils.namespace import PSDO, SLOWMO
from src.utils.utils import candidates_records

MONTH = "2025-01-01"
GOAL = str(PSDO.goal_comparator_content)


@pytest.fixture
def graph(monkeypatch):
    monkeypatch.setattr(context, "subject", "1", raising=False)
    monkeypatch.setattr(context, "performance_month", MONTH, raising=False)
    monkeypatch.setattr(
        context,
        "performance_df",
        pd.DataFrame(
            {
                "measure": ["PONV05"],
                "period.start": [MONTH],
                "measureScore.rate": [0.85],
                "measureScore.denominator": [100],
            }
        ),
        raising=False,
    )
    monkeypatch.setattr(
        context,
        "comparator_df",
        pd.DataFrame(
            {
                "measure": ["PONV05"],
                "period.start": [MONTH],
                "group.code": [GOAL],
                "measureScore.rate": [0.9],
            }
        ),
        raising=False,
    )
    return Graph()


def add_candidate(graph, pathway, comparator):
    candidate = graph.resource(BNode())
    candidate[RDF.type] = SLOWMO.Candidate
    candidate[SLOWMO.RegardingMeasure] = BNode("PONV05")
    candidate[SLOWMO.AcceptableBy] = Literal(pathway)
    candidate[SLOWMO.RegardingComparator] = comparator


def records(graph):
    header, *rows = candidates_records(graph)
    return [dict(zip(header, row, strict=True)) for row in rows]


def test_candidate_without_comparator_has_no_comparator_value(graph):
    add_candidate(graph, "Improving", Literal(None))

    (record,) = records(graph)

    assert record["comparator_value"] is None
    assert record["rate"] == 0.85


def test_candidate_with_comparator_keeps_comparator_value(graph):
    add_candidate(graph, "Goal Worse", URIRef(GOAL))

    (record,) = records(graph)

    assert record["comparator_value"] == 0.9
