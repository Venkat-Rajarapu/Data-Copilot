import pandas as pd
import pytest
from pydantic import ValidationError

from app.schemas.analytics import AnalyticsQuery
from app.services.query_validator import (
    QueryValidationError,
    validate_query,
)


@pytest.fixture
def sample_dataframe():
    return pd.DataFrame({
        "customer_name": ["Venkat", "Rahul", "Arjun", "Priya"],
        "city": ["Guntur", "Vijayawada", "Guntur", "Hyderabad"],
        "sales": [1000, 2000, 1500, 3000],
        "salary": [25000, 30000, 28000, 35000],
    })


def test_valid_average_query(sample_dataframe):
    query = AnalyticsQuery(
        question="What is the average salary?",
        intent="average",
        column="salary",
        aggregation="average",
    )

    result = validate_query(query, sample_dataframe)

    assert result.column == "salary"


def test_valid_group_by_query(sample_dataframe):
    query = AnalyticsQuery(
        question="Show total sales by city",
        intent="group_by",
        column="sales",
        group_by="city",
        aggregation="sum",
    )

    result = validate_query(query, sample_dataframe)

    assert result.group_by == "city"


def test_valid_top_n_query(sample_dataframe):
    query = AnalyticsQuery(
        question="Show top 3 customers by sales",
        intent="top_n",
        column="sales",
        group_by="customer_name",
        limit=3,
        sort_order="descending",
    )

    result = validate_query(query, sample_dataframe)

    assert result.limit == 3


def test_reject_unknown_column(sample_dataframe):
    query = AnalyticsQuery(
        question="What is the average profit?",
        intent="average",
        column="profit",
        aggregation="average",
    )

    with pytest.raises(QueryValidationError):
        validate_query(query, sample_dataframe)


def test_reject_average_on_text_column(sample_dataframe):
    query = AnalyticsQuery(
        question="What is the average customer name?",
        intent="average",
        column="customer_name",
        aggregation="average",
    )

    with pytest.raises(QueryValidationError):
        validate_query(query, sample_dataframe)


def test_reject_sum_on_text_column(sample_dataframe):
    query = AnalyticsQuery(
        question="Calculate total customer names",
        intent="sum",
        column="customer_name",
        aggregation="sum",
    )

    with pytest.raises(QueryValidationError):
        validate_query(query, sample_dataframe)


def test_reject_top_n_without_metric(sample_dataframe):
    query = AnalyticsQuery(
        question="Show top 5 customers",
        intent="top_n",
        group_by="customer_name",
        limit=5,
    )

    with pytest.raises(QueryValidationError):
        validate_query(query, sample_dataframe)


def test_reject_top_n_without_limit(sample_dataframe):
    query = AnalyticsQuery(
        question="Show top customers by sales",
        intent="top_n",
        column="sales",
        group_by="customer_name",
    )

    with pytest.raises(QueryValidationError):
        validate_query(query, sample_dataframe)


def test_reject_invalid_top_n_limit(sample_dataframe):
    # Pydantic rejects limits above 100 before query validation.
    with pytest.raises(ValidationError):
        AnalyticsQuery(
            question="Show top 150 customers by sales",
            intent="top_n",
            column="sales",
            group_by="customer_name",
            limit=150,
        )


def test_reject_same_metric_and_group_column(sample_dataframe):
    query = AnalyticsQuery(
        question="Group sales by sales",
        intent="group_by",
        column="sales",
        group_by="sales",
        aggregation="sum",
    )

    with pytest.raises(QueryValidationError):
        validate_query(query, sample_dataframe)


def test_reject_group_by_without_group_column(sample_dataframe):
    query = AnalyticsQuery(
        question="Show grouped sales",
        intent="group_by",
        column="sales",
        aggregation="sum",
    )

    with pytest.raises(QueryValidationError):
        validate_query(query, sample_dataframe)


def test_reject_empty_dataframe():
    dataframe = pd.DataFrame()

    query = AnalyticsQuery(
        question="Count records",
        intent="count",
        aggregation="count",
    )

    with pytest.raises(QueryValidationError):
        validate_query(query, dataframe)


def test_reject_invalid_dataframe():
    query = AnalyticsQuery(
        question="Count records",
        intent="count",
        aggregation="count",
    )

    with pytest.raises(QueryValidationError):
        validate_query(query, ["not", "a", "dataframe"])


# ==========================================
# MODE VALIDATION TESTS
# ==========================================


def test_valid_numeric_mode_query(sample_dataframe):
    query = AnalyticsQuery(
        question="What is the mode of salary?",
        intent="mode",
        column="salary",
        aggregation="mode",
    )

    result = validate_query(query, sample_dataframe)

    assert result.column == "salary"
    assert result.aggregation == "mode"


def test_valid_categorical_mode_query(sample_dataframe):
    query = AnalyticsQuery(
        question="Find the most frequent city",
        intent="mode",
        column="city",
        aggregation="mode",
    )

    result = validate_query(query, sample_dataframe)

    assert result.column == "city"
    assert result.aggregation == "mode"


def test_reject_mode_without_column(sample_dataframe):
    query = AnalyticsQuery(
        question="Find the mode",
        intent="mode",
        aggregation="mode",
    )

    with pytest.raises(QueryValidationError):
        validate_query(query, sample_dataframe)


def test_reject_mode_with_all_missing_values():
    dataframe = pd.DataFrame({
        "age": [None, None, None]
    })

    query = AnalyticsQuery(
        question="Find the mode of age",
        intent="mode",
        column="age",
        aggregation="mode",
    )

    with pytest.raises(QueryValidationError):
        validate_query(query, dataframe)