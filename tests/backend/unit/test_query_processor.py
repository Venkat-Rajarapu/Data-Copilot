import pytest

from app.services.query_processor import (
    QueryProcessingError,
    process_query,
)


COLUMNS = [
    "customer_name",
    "city",
    "sales",
    "salary",
    "quantity",
]


def test_count_query():
    result = process_query(
        "How many records are there?",
        COLUMNS,
    )

    assert result.intent == "count"


def test_sum_query():
    result = process_query(
        "What is the total sales?",
        COLUMNS,
    )

    assert result.intent == "sum"
    assert result.column == "sales"


def test_average_query():
    result = process_query(
        "What is the average salary?",
        COLUMNS,
    )

    assert result.intent == "average"
    assert result.column == "salary"


def test_minimum_query():
    result = process_query(
        "What is the lowest salary?",
        COLUMNS,
    )

    assert result.intent == "minimum"
    assert result.column == "salary"


def test_maximum_query():
    result = process_query(
        "What is the highest sales?",
        COLUMNS,
    )

    assert result.intent == "maximum"
    assert result.column == "sales"


def test_top_n_query():
    result = process_query(
        "Show the top 5 customers by sales",
        COLUMNS,
    )

    assert result.intent == "top_n"
    assert result.column == "sales"
    assert result.group_by == "customer_name"
    assert result.limit == 5


def test_group_by_query():
    result = process_query(
        "Show total sales by city",
        COLUMNS,
    )

    assert result.intent == "group_by"
    assert result.column == "sales"
    assert result.group_by == "city"


def test_missing_values_query():
    result = process_query(
        "Are there any missing values?",
        COLUMNS,
    )

    assert result.intent == "missing_values"


def test_missing_values_for_column():
    result = process_query(
        "Are there missing values in salary?",
        COLUMNS,
    )

    assert result.intent == "missing_values"
    assert result.column == "salary"


def test_summary_query():
    result = process_query(
        "Summarize this dataset",
        COLUMNS,
    )

    assert result.intent == "summary"


def test_column_matching_with_spaces():
    columns = ["Customer Name", "Total Sales"]

    result = process_query(
        "What is the total total sales?",
        columns,
    )

    assert result.column == "Total Sales"


def test_unknown_column():
    with pytest.raises(QueryProcessingError):
        process_query(
            "What is the average profit?",
            COLUMNS,
        )


def test_empty_question():
    with pytest.raises(QueryProcessingError):
        process_query(
            "",
            COLUMNS,
        )


def test_empty_columns():
    with pytest.raises(QueryProcessingError):
        process_query(
            "What is the total sales?",
            [],
        )


def test_top_n_without_metric():
    with pytest.raises(QueryProcessingError):
        process_query(
            "Show the top 5 customers",
            COLUMNS,
        )


def test_top_n_limit_validation():
    with pytest.raises(QueryProcessingError):
        process_query(
            "Show the top 150 customers by sales",
            COLUMNS,
        )


def test_unsupported_question():
    with pytest.raises(QueryProcessingError):
        process_query(
            "Explain artificial intelligence",
            COLUMNS,
        )

# ==========================================
# MODE QUERY TESTS
# ==========================================


def test_numeric_mode_query():
    result = process_query(
        "What is the mode of salary?",
        COLUMNS,
    )

    assert result.intent == "mode"
    assert result.column == "salary"
    assert result.aggregation == "mode"


def test_categorical_mode_query():
    result = process_query(
        "Find the most frequent city",
        COLUMNS,
    )

    assert result.intent == "mode"
    assert result.column == "city"
    assert result.aggregation == "mode"


def test_mode_with_occurs_most_frequently():
    result = process_query(
        "Which quantity occurs most frequently?",
        COLUMNS,
    )

    assert result.intent == "mode"
    assert result.column == "quantity"
    assert result.aggregation == "mode"


def test_mode_with_most_common():
    result = process_query(
        "Find the most common customer_name",
        COLUMNS,
    )

    assert result.intent == "mode"
    assert result.column == "customer_name"
    assert result.aggregation == "mode"