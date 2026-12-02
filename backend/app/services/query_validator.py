import pandas as pd
from pandas.api.types import is_numeric_dtype

from app.schemas.analytics import AnalyticsQuery


class QueryValidationError(ValueError):
    """Raised when an analytics query fails validation."""


class QueryValidator:
    """
    Validates structured analytics queries against
    the actual uploaded dataset.
    """

    NUMERIC_AGGREGATIONS = {
        "sum",
        "average",
        "minimum",
        "maximum",
    }

    def validate_query(
        self,
        query: AnalyticsQuery,
        dataframe: pd.DataFrame,
    ) -> AnalyticsQuery:

        # 1. Validate input dataset
        if not isinstance(dataframe, pd.DataFrame):
            raise QueryValidationError(
                "Invalid dataset. Expected a Pandas DataFrame."
            )

        if dataframe.empty:
            raise QueryValidationError(
                "The dataset contains no records."
            )

        if len(dataframe.columns) == 0:
            raise QueryValidationError(
                "The dataset does not contain any columns."
            )

        # 2. Validate metric column
        if query.column is not None:
            self._validate_column(
                query.column,
                dataframe,
            )

        # 3. Validate grouping column
        if query.group_by is not None:
            self._validate_column(
                query.group_by,
                dataframe,
            )

        # 4. Prevent identical metric and grouping columns
        if (
            query.column is not None
            and query.group_by is not None
            and query.column == query.group_by
        ):
            raise QueryValidationError(
                "The metric column and grouping column "
                "must be different."
            )

        # 5. Validate numeric aggregations
        aggregation = query.aggregation

        if aggregation in self.NUMERIC_AGGREGATIONS:
            self._validate_numeric_column(
                query.column,
                dataframe,
            )

        if (
            query.intent in self.NUMERIC_AGGREGATIONS
            and aggregation is None
        ):
            self._validate_numeric_column(
                query.column,
                dataframe,
            )

        # 6. Validate Mode queries
        if query.intent == "mode" or aggregation == "mode":
            if query.column is None:
                raise QueryValidationError(
                    "A column is required to calculate mode."
                )

            if dataframe[query.column].dropna().empty:
                raise QueryValidationError(
                    f"Column '{query.column}' contains no "
                    "non-missing values to calculate mode."
                )

        # 7. Validate Top-N queries
        if query.intent == "top_n":
            self._validate_top_n(
                query,
                dataframe,
            )

        # 8. Validate count queries
        if query.intent == "count":
            if query.aggregation not in (None, "count"):
                raise QueryValidationError(
                    "Count queries must use count aggregation."
                )

        # 9. Validate grouping queries
        if query.intent == "group_by":
            if query.group_by is None:
                raise QueryValidationError(
                    "A grouping query requires a grouping column."
                )

            if (
                query.aggregation in self.NUMERIC_AGGREGATIONS
                and query.column is None
            ):
                raise QueryValidationError(
                    "An aggregation query requires a metric column."
                )

        # 10. Validate sorting configuration
        if (
            query.sort_order is not None
            and query.intent not in {"top_n", "group_by"}
        ):
            raise QueryValidationError(
                "Sorting is not supported for this query type."
            )

        return query

    @staticmethod
    def _validate_column(
        column: str,
        dataframe: pd.DataFrame,
    ) -> None:

        if column not in dataframe.columns:
            raise QueryValidationError(
                f"Column '{column}' does not exist in the dataset."
            )

    @staticmethod
    def _validate_numeric_column(
        column: str | None,
        dataframe: pd.DataFrame,
    ) -> None:

        if column is None:
            raise QueryValidationError(
                "A numeric column is required for this aggregation."
            )

        if not is_numeric_dtype(dataframe[column]):
            raise QueryValidationError(
                f"Column '{column}' must contain numeric data "
                "for this aggregation."
            )

    def _validate_top_n(
        self,
        query: AnalyticsQuery,
        dataframe: pd.DataFrame,
    ) -> None:

        if query.column is None:
            raise QueryValidationError(
                "Top-N queries require a metric column."
            )

        if query.limit is None:
            raise QueryValidationError(
                "Top-N queries require a result limit."
            )

        if not 1 <= query.limit <= 100:
            raise QueryValidationError(
                "Top-N limit must be between 1 and 100."
            )

        self._validate_numeric_column(
            query.column,
            dataframe,
        )


# Reusable validator instance
query_validator = QueryValidator()


def validate_query(
    query: AnalyticsQuery,
    dataframe: pd.DataFrame,
) -> AnalyticsQuery:

    return query_validator.validate_query(
        query=query,
        dataframe=dataframe,
    )