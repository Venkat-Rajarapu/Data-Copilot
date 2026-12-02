import pandas as pd
import pytest

from app.schemas.analytics import AnalyticsQuery
from app.services.analytics_service import (
    AnalyticsExecutionError,
    execute_analytics_query,
)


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


# ==========================================
# EXISTING ANALYTICS TESTS
# ==========================================

def test_count_records(sample_dataframe):
    query = AnalyticsQuery(
        question="Count records",
        intent="count",
        aggregation="count",
    )

    result = execute_analytics_query(query, sample_dataframe)

    assert result.success is True
    assert result.result == 5


def test_sum_sales(sample_dataframe):
    query = AnalyticsQuery(
        question="What are the total sales?",
        intent="sum",
        column="sales",
        aggregation="sum",
    )

    result = execute_analytics_query(query, sample_dataframe)

    assert result.result == 10000.0


def test_average_salary(sample_dataframe):
    query = AnalyticsQuery(
        question="What is the average salary?",
        intent="average",
        column="salary",
        aggregation="average",
    )

    result = execute_analytics_query(query, sample_dataframe)

    assert result.result == 30000.0


def test_minimum_salary(sample_dataframe):
    query = AnalyticsQuery(
        question="What is the minimum salary?",
        intent="minimum",
        column="salary",
        aggregation="minimum",
    )

    result = execute_analytics_query(query, sample_dataframe)

    assert result.result == 25000.0


def test_maximum_salary(sample_dataframe):
    query = AnalyticsQuery(
        question="What is the maximum salary?",
        intent="maximum",
        column="salary",
        aggregation="maximum",
    )

    result = execute_analytics_query(query, sample_dataframe)

    assert result.result == 35000.0


def test_group_by_city(sample_dataframe):
    query = AnalyticsQuery(
        question="Show total sales by city",
        intent="group_by",
        column="sales",
        group_by="city",
        aggregation="sum",
    )

    result = execute_analytics_query(query, sample_dataframe)

    city_sales = {
        item["city"]: item["sales"]
        for item in result.result
    }

    assert city_sales == {
        "Guntur": 2500,
        "Hyderabad": 3000,
        "Vijayawada": 4500,
    }


def test_top_3_customers_by_sales(sample_dataframe):
    query = AnalyticsQuery(
        question="Show top 3 customers by sales",
        intent="top_n",
        column="sales",
        group_by="customer_name",
        limit=3,
        sort_order="descending",
    )

    result = execute_analytics_query(query, sample_dataframe)

    assert len(result.result) == 3
    assert result.result[0]["customer_name"] == "Priya"
    assert result.result[1]["customer_name"] == "Kiran"
    assert result.result[2]["customer_name"] == "Rahul"


def test_bottom_2_customers_by_sales(sample_dataframe):
    query = AnalyticsQuery(
        question="Show bottom 2 customers by sales",
        intent="top_n",
        column="sales",
        group_by="customer_name",
        limit=2,
        sort_order="ascending",
    )

    result = execute_analytics_query(query, sample_dataframe)

    assert len(result.result) == 2
    assert result.result[0]["customer_name"] == "Venkat"
    assert result.result[1]["customer_name"] == "Arjun"


def test_missing_values(sample_dataframe):
    query = AnalyticsQuery(
        question="Are there missing values?",
        intent="missing_values",
    )

    result = execute_analytics_query(query, sample_dataframe)

    assert result.result == {
        "customer_name": 0,
        "city": 0,
        "sales": 0,
        "salary": 0,
    }


def test_missing_values_for_column():
    dataframe = pd.DataFrame({
        "name": ["Venkat", "Rahul", None],
        "salary": [25000, None, 30000],
    })

    query = AnalyticsQuery(
        question="Check missing values in salary",
        intent="missing_values",
        column="salary",
    )

    result = execute_analytics_query(query, dataframe)

    assert result.result == {"salary": 1}


def test_dataset_summary(sample_dataframe):
    query = AnalyticsQuery(
        question="Summarize this dataset",
        intent="summary",
    )

    result = execute_analytics_query(query, sample_dataframe)

    assert result.result["total_rows"] == 5
    assert result.result["total_columns"] == 4
    assert "customer_name" in result.result["columns"]


def test_reject_average_on_text_column(sample_dataframe):
    query = AnalyticsQuery(
        question="Average customer name",
        intent="average",
        column="customer_name",
        aggregation="average",
    )

    with pytest.raises(AnalyticsExecutionError):
        execute_analytics_query(query, sample_dataframe)


def test_reject_unknown_column(sample_dataframe):
    query = AnalyticsQuery(
        question="Average profit",
        intent="average",
        column="profit",
        aggregation="average",
    )

    with pytest.raises(AnalyticsExecutionError):
        execute_analytics_query(query, sample_dataframe)


def test_reject_empty_dataframe():
    dataframe = pd.DataFrame()

    query = AnalyticsQuery(
        question="Count records",
        intent="count",
        aggregation="count",
    )

    with pytest.raises(AnalyticsExecutionError):
        execute_analytics_query(query, dataframe)


# ==========================================
# MODE TESTS
# ==========================================

def test_numeric_mode():
    dataframe = pd.DataFrame({
        "age": [20, 25, 25, 30, 30, 30, 35]
    })

    query = AnalyticsQuery(
        question="What is the mode of age?",
        intent="mode",
        column="age",
        aggregation="mode",
    )

    result = execute_analytics_query(query, dataframe)

    assert result.success is True
    assert result.result == 30.0


def test_categorical_mode(sample_dataframe):
    query = AnalyticsQuery(
        question="Find the most frequent city",
        intent="mode",
        column="city",
        aggregation="mode",
    )

    result = execute_analytics_query(query, sample_dataframe)

    assert result.success is True
    assert result.result == ["Guntur", "Vijayawada"]


def test_multiple_modes():
    dataframe = pd.DataFrame({
        "score": [10, 10, 20, 20, 30]
    })

    query = AnalyticsQuery(
        question="Find the mode of score",
        intent="mode",
        column="score",
        aggregation="mode",
    )

    result = execute_analytics_query(query, dataframe)

    assert result.success is True
    assert result.result == [10, 20]


def test_mode_ignores_missing_values():
    dataframe = pd.DataFrame({
        "age": [20, 25, 25, 30, None, None]
    })

    query = AnalyticsQuery(
        question="Find the mode of age",
        intent="mode",
        column="age",
        aggregation="mode",
    )

    result = execute_analytics_query(query, dataframe)

    assert result.success is True
    assert result.result == 25.0


def test_mode_with_all_missing_values():
    dataframe = pd.DataFrame({
        "age": [None, None, None]
    })

    query = AnalyticsQuery(
        question="Find the mode of age",
        intent="mode",
        column="age",
        aggregation="mode",
    )

    with pytest.raises(AnalyticsExecutionError):
        execute_analytics_query(query, dataframe)


def test_mode_rejects_unknown_column(sample_dataframe):
    query = AnalyticsQuery(
        question="Find the mode of profit",
        intent="mode",
        column="profit",
        aggregation="mode",
    )

    with pytest.raises(AnalyticsExecutionError):
        execute_analytics_query(query, sample_dataframe)