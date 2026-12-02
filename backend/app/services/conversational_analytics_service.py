import pandas as pd

from app.schemas.analytics import AnalyticsResult
from app.services.analytics_query_service import (
    process_and_validate_query,
)
from app.services.analytics_service import (
    execute_analytics_query,
)
from app.services.genai_service import (
    generate_analytics_query,
)
from app.services.query_validator import validate_query


class ConversationalAnalyticsService:
    """
    End-to-end conversational analytics workflow.

    Supports:
    1. Deterministic query processing.
    2. Gemini-powered query understanding.

    Both workflows use the same validation
    and Pandas execution engine.
    """

    def ask(
        self,
        question: str,
        dataframe: pd.DataFrame,
        use_ai: bool = False,
    ) -> AnalyticsResult:

        # Step 1: Process the question.
        if use_ai:

            query = generate_analytics_query(
                question=question,
                columns=dataframe.columns.tolist(),
            )

            # Step 2: Validate Gemini's response.
            query = validate_query(
                query=query,
                dataframe=dataframe,
            )

        else:

            query = process_and_validate_query(
                question=question,
                dataframe=dataframe,
            )

        # Step 3: Execute using Pandas.
        result = execute_analytics_query(
            query=query,
            dataframe=dataframe,
        )

        return result


# Reusable service instance.
conversational_analytics_service = (
    ConversationalAnalyticsService()
)


def ask_analytics_question(
    question: str,
    dataframe: pd.DataFrame,
    use_ai: bool = False,
) -> AnalyticsResult:

    return conversational_analytics_service.ask(
        question=question,
        dataframe=dataframe,
        use_ai=use_ai,
    )