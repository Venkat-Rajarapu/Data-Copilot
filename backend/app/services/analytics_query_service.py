import pandas as pd

from app.schemas.analytics import AnalyticsQuery
from app.services.query_processor import process_query
from app.services.query_validator import validate_query


class AnalyticsQueryService:
    """
    Coordinates natural-language query processing
    and dataset-based query validation.
    """

    def process_and_validate(
        self,
        question: str,
        dataframe: pd.DataFrame,
    ) -> AnalyticsQuery:
        """
        Process and validate a user's analytics question.

        Args:
            question: Natural-language analytics question.
            dataframe: Actual uploaded dataset.

        Returns:
            AnalyticsQuery: Validated structured query.
        """

        # Step 1: Validate the dataset type.
        if not isinstance(dataframe, pd.DataFrame):
            raise ValueError(
                "Invalid dataset. Expected a Pandas DataFrame."
            )

        # Step 2: Process the natural-language question.
        query = process_query(
            question=question,
            columns=dataframe.columns.tolist(),
        )

        # Step 3: Validate the structured query.
        validated_query = validate_query(
            query=query,
            dataframe=dataframe,
        )

        # Step 4: Return the validated query.
        return validated_query


# Reusable service instance.
analytics_query_service = AnalyticsQueryService()


def process_and_validate_query(
    question: str,
    dataframe: pd.DataFrame,
) -> AnalyticsQuery:
    """
    Public helper function.
    """

    return analytics_query_service.process_and_validate(
        question=question,
        dataframe=dataframe,
    )