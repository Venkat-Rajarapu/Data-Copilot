import pandas as pd
import pytest

from app.services.analytics_query_service import (
    process_and_validate_query,
)
from app.services.query_validator import QueryValidationError


@pytest.fixture
def sample_dataframe():
    return pd.DataFrame({
        "customer_name": [
            "Venkat",
            "Rahul",
            "Arjun",
            "Priya",
            "Kiran",
        ],
        "city": [
            "Guntur",
            "Vijayawada",
            "Guntur",
            "Hyderabad",
            "Vijayawada",
        ],
        "sales": [1000, 2000, 1500, 3000, 2500],
        "salary": [25000, 30000, 28000, 35000, 32000],
    })


def test_average_salary_workflow(sample_dataframe):
    query = process_and_validate_query(
        "What is the average salary?",
        sample_dataframe,
    )

    assert query.intent == "average"
    assert query.column == "salary"
    assert query.aggregation == "average"


def test_total_sales_by_city_workflow(sample_dataframe):
    query = process_and_validate_query(
        "Show total sales by city",
        sample_dataframe,
    )

    assert query.intent == "group_by"
    assert query.column == "sales"
    assert query.group_by == "city"
    assert query.aggregation == "sum"


def test_top_customers_workflow(sample_dataframe):
    query = process_and_validate_query(
        "Show the top 3 customers by sales",
        sample_dataframe,
    )

    assert query.intent == "top_n"
    assert query.column == "sales"
    assert query.group_by == "customer_name"
    assert query.limit == 3


def test_missing_values_workflow(sample_dataframe):
    query = process_and_validate_query(
        "Are there any missing values?",
        sample_dataframe,
    )

    assert query.intent == "missing_values"


def test_summary_workflow(sample_dataframe):
    query = process_and_validate_query(
        "Summarize this dataset",
        sample_dataframe,
    )

    assert query.intent == "summary"


def test_reject_average_on_text_column(sample_dataframe):
    with pytest.raises(QueryValidationError):
        process_and_validate_query(
            "What is the average customer name?",
            sample_dataframe,
        )


def test_reject_unknown_column(sample_dataframe):
    with pytest.raises(ValueError):
        process_and_validate_query(
            "What is the average profit?",
            sample_dataframe,
        )


def test_reject_invalid_dataframe():
    with pytest.raises(ValueError):
        process_and_validate_query(
            "What is the average salary?",
            ["invalid", "data"],
        )
        