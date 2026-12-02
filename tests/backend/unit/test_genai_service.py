import json
from unittest.mock import MagicMock, patch

import pytest

from app.schemas.analytics import AnalyticsQuery
from app.services.genai_service import (
    GeminiService,
    GeminiServiceError,
)


@pytest.fixture
def gemini_service():
    """Create a Gemini service with a mocked client."""

    with patch(
        "app.services.genai_service.settings"
    ) as mock_settings:

        mock_settings.GEMINI_API_KEY = "test-api-key"
        mock_settings.GEMINI_MODEL = "test-model"

        service = GeminiService()
        service.client = MagicMock()

        return service


@pytest.fixture
def sample_columns():
    return [
        "customer_name",
        "city",
        "sales",
        "salary",
    ]


def test_generate_group_by_query(
    gemini_service,
    sample_columns,
):
    """Test successful grouped query generation."""

    response_data = {
        "question": "Show total sales by city",
        "intent": "sum",
        "column": "sales",
        "group_by": "city",
        "aggregation": "sum",
        "limit": None,
        "sort_order": None,
    }

    mock_response = MagicMock()
    mock_response.text = json.dumps(response_data)

    gemini_service.client.models.generate_content.return_value = (
        mock_response
    )

    result = gemini_service.generate_analytics_query(
        question="Show total sales by city",
        columns=sample_columns,
    )

    assert isinstance(result, AnalyticsQuery)
    assert result.intent == "group_by"
    assert result.column == "sales"
    assert result.group_by == "city"
    assert result.aggregation == "sum"


def test_generate_top_n_query(
    gemini_service,
    sample_columns,
):
    """Test successful Top-N query generation."""

    response_data = {
        "question": "Show the top 2 customers by sales",
        "intent": "top_n",
        "column": "sales",
        "group_by": "customer_name",
        "aggregation": "sum",
        "limit": 2,
        "sort_order": "descending",
    }

    mock_response = MagicMock()
    mock_response.text = json.dumps(response_data)

    gemini_service.client.models.generate_content.return_value = (
        mock_response
    )

    result = gemini_service.generate_analytics_query(
        question="Show the top 2 customers by sales",
        columns=sample_columns,
    )

    assert result.intent == "top_n"
    assert result.column == "sales"
    assert result.group_by == "customer_name"
    assert result.limit == 2
    assert result.sort_order == "descending"


def test_empty_question(
    gemini_service,
    sample_columns,
):
    with pytest.raises(
        GeminiServiceError,
        match="Please enter an analytics question",
    ):
        gemini_service.generate_analytics_query(
            question=" ",
            columns=sample_columns,
        )


def test_empty_columns(gemini_service):

    with pytest.raises(
        GeminiServiceError,
        match="does not contain any columns",
    ):
        gemini_service.generate_analytics_query(
            question="Show total sales",
            columns=[],
        )


def test_missing_api_key(sample_columns):

    with patch(
        "app.services.genai_service.settings"
    ) as mock_settings:

        mock_settings.GEMINI_API_KEY = None
        mock_settings.GEMINI_MODEL = "test-model"

        service = GeminiService()

    with pytest.raises(
        GeminiServiceError,
        match="API key is not configured",
    ):
        service.generate_analytics_query(
            question="Show total sales",
            columns=sample_columns,
        )


def test_empty_gemini_response(
    gemini_service,
    sample_columns,
):

    mock_response = MagicMock()
    mock_response.text = None

    gemini_service.client.models.generate_content.return_value = (
        mock_response
    )

    with pytest.raises(
        GeminiServiceError,
        match="Gemini returned an empty response",
    ):
        gemini_service.generate_analytics_query(
            question="Show total sales",
            columns=sample_columns,
        )


def test_invalid_gemini_response(
    gemini_service,
    sample_columns,
):

    mock_response = MagicMock()
    mock_response.text = '{"invalid": "response"}'

    gemini_service.client.models.generate_content.return_value = (
        mock_response
    )

    with pytest.raises(GeminiServiceError):
        gemini_service.generate_analytics_query(
            question="Show total sales",
            columns=sample_columns,
        )


def test_gemini_service_error_503(
    gemini_service,
    sample_columns,
):

    mock_error = Exception("Service unavailable")
    mock_error.code = 503

    gemini_service.client.models.generate_content.side_effect = (
        mock_error
    )

    with pytest.raises(
        GeminiServiceError,
        match="temporarily overloaded",
    ):
        gemini_service.generate_analytics_query(
            question="Show total sales",
            columns=sample_columns,
        )


# ==========================================
# MODE QUERY GENERATION TESTS
# ==========================================

def test_generate_numeric_mode_query(
    gemini_service,
    sample_columns,
):
    """Test Gemini generates a numeric Mode query."""

    response_data = {
        "question": "What is the mode of salary?",
        "intent": "mode",
        "column": "salary",
        "group_by": None,
        "aggregation": "mode",
        "limit": None,
        "sort_order": None,
    }

    mock_response = MagicMock()
    mock_response.text = json.dumps(response_data)

    gemini_service.client.models.generate_content.return_value = (
        mock_response
    )

    result = gemini_service.generate_analytics_query(
        question="What is the mode of salary?",
        columns=sample_columns,
    )

    assert isinstance(result, AnalyticsQuery)
    assert result.intent == "mode"
    assert result.column == "salary"
    assert result.aggregation == "mode"


def test_generate_categorical_mode_query(
    gemini_service,
    sample_columns,
):
    """Test Gemini generates a categorical Mode query."""

    response_data = {
        "question": "Find the most frequent city",
        "intent": "mode",
        "column": "city",
        "group_by": None,
        "aggregation": "mode",
        "limit": None,
        "sort_order": None,
    }

    mock_response = MagicMock()
    mock_response.text = json.dumps(response_data)

    gemini_service.client.models.generate_content.return_value = (
        mock_response
    )

    gemini_service.client.models.generate_content.return_value = (
        mock_response
    )

    result = gemini_service.generate_analytics_query(
        question="Find the most frequent city",
        columns=sample_columns,
    )

    assert result.intent == "mode"
    assert result.column == "city"
    assert result.aggregation == "mode"


def test_generate_mode_query_with_most_common(
    gemini_service,
    sample_columns,
):
    """Test Gemini handles the 'most common' Mode expression."""

    response_data = {
        "question": "Find the most common customer_name",
        "intent": "mode",
        "column": "customer_name",
        "group_by": None,
        "aggregation": "mode",
        "limit": None,
        "sort_order": None,
    }

    mock_response = MagicMock()
    mock_response.text = json.dumps(response_data)

    gemini_service.client.models.generate_content.return_value = (
        mock_response
    )

    result = gemini_service.generate_analytics_query(
        question="Find the most common customer_name",
        columns=sample_columns,
    )

    assert result.intent == "mode"
    assert result.column == "customer_name"
    assert result.aggregation == "mode"