import pandas as pd
import pytest

from app.services.conversational_analytics_service import (
    ask_analytics_question,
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


def test_average_salary_question(sample_dataframe):
    result = ask_analytics_question(
        "What is the average salary?",
        sample_dataframe,
    )

    assert result.success is True
    assert result.result == 30000.0
    assert result.intent == "average"


def test_total_sales_by_city_question(sample_dataframe):
    result = ask_analytics_question(
        "Show total sales by city",
        sample_dataframe,
    )

    assert result.success is True
    assert result.intent == "group_by"

    city_sales = {
        item["city"]: item["sales"]
        for item in result.result
    }

    assert city_sales == {
        "Guntur": 2500,
        "Hyderabad": 3000,
        "Vijayawada": 4500,
    }


def test_top_customers_question(sample_dataframe):
    result = ask_analytics_question(
        "Show the top 3 customers by sales",
        sample_dataframe,
    )

    assert result.success is True
    assert len(result.result) == 3

    assert result.result[0]["customer_name"] == "Priya"
    assert result.result[1]["customer_name"] == "Kiran"
    assert result.result[2]["customer_name"] == "Rahul"


def test_bottom_customers_question(sample_dataframe):
    result = ask_analytics_question(
        "Show the top 2 customers by sales ascending",
        sample_dataframe,
    )

    assert result.success is True
    assert len(result.result) == 2

    assert result.result[0]["customer_name"] == "Venkat"
    assert result.result[1]["customer_name"] == "Arjun"


def test_count_records_question(sample_dataframe):
    result = ask_analytics_question(
        "Count records",
        sample_dataframe,
    )

    assert result.success is True
    assert result.result == 5


def test_missing_values_question(sample_dataframe):
    result = ask_analytics_question(
        "Are there any missing values?",
        sample_dataframe,
    )

    assert result.success is True
    assert result.result == {
        "customer_name": 0,
        "city": 0,
        "sales": 0,
        "salary": 0,
    }


def test_dataset_summary_question(sample_dataframe):
    result = ask_analytics_question(
        "Summarize this dataset",
        sample_dataframe,
    )

    assert result.success is True
    assert result.result["total_rows"] == 5
    assert result.result["total_columns"] == 4


def test_reject_average_on_text_column(sample_dataframe):
    with pytest.raises(QueryValidationError):
        ask_analytics_question(
            "What is the average customer name?",
            sample_dataframe,
        )
        