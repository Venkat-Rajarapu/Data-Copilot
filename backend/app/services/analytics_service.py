import pandas as pd
from pandas.api.types import is_numeric_dtype

from app.schemas.analytics import AnalyticsQuery, AnalyticsResult
from app.services.query_validator import (
    QueryValidationError,
    validate_query,
)


class AnalyticsExecutionError(ValueError):
    """Raised when an analytics operation cannot be executed."""


class AnalyticsService:
    """
    Executes validated analytics queries using Pandas.

    All calculations are performed on the actual uploaded dataset.
    """

    def execute_query(
        self,
        query: AnalyticsQuery,
        dataframe: pd.DataFrame,
    ) -> AnalyticsResult:

        # Step 1: Validate query
        try:
            validate_query(query, dataframe)
        except (QueryValidationError, ValueError) as exc:
            raise AnalyticsExecutionError(str(exc)) from exc

        # Step 2: Execute operation
        try:
            if query.intent == "count":
                result = self._count_records(query, dataframe)

            elif query.intent == "mode":
                result = self._mode(query, dataframe)

            elif query.intent in {
                "sum",
                "average",
                "minimum",
                "maximum",
            }:
                result = self._aggregate(query, dataframe)

            elif query.intent == "group_by":
                result = self._group_by(query, dataframe)

            elif query.intent == "top_n":
                result = self._top_n(query, dataframe)

            elif query.intent == "missing_values":
                result = self._missing_values(query, dataframe)

            elif query.intent == "summary":
                result = self._summary(dataframe)

            else:
                raise AnalyticsExecutionError(
                    f"Unsupported analytics intent: {query.intent}"
                )

        except AnalyticsExecutionError:
            raise

        except Exception as exc:
            raise AnalyticsExecutionError(
                f"Analytics execution failed: {str(exc)}"
            ) from exc

        # Step 3: Return standardized response
        return AnalyticsResult(
            question=query.question,
            intent=query.intent,
            success=True,
            message="Analytics query executed successfully.",
            result=result,
            metadata={
                "total_rows": len(dataframe),
                "total_columns": len(dataframe.columns),
            },
        )

    @staticmethod
    def _count_records(
        query: AnalyticsQuery,
        dataframe: pd.DataFrame,
    ):
        """Count records or non-null values."""

        if query.column:
            return int(dataframe[query.column].count())

        return int(len(dataframe))

    @staticmethod
    def _mode(
        query: AnalyticsQuery,
        dataframe: pd.DataFrame,
    ):
        """
        Calculate statistical mode.

        Supports numeric and categorical columns.
        Returns all values when multiple modes exist.
        Missing values are excluded.
        """

        if query.column is None:
            raise AnalyticsExecutionError(
                "A column is required to calculate mode."
            )

        series = dataframe[query.column].dropna()

        if series.empty:
            return None

        modes = series.mode(dropna=True)

        if modes.empty:
            return None

        values = modes.tolist()

        # Convert NumPy scalar values into native Python values.
        values = [
            value.item() if hasattr(value, "item") else value
            for value in values
        ]

        # Single mode returns a scalar.
        # Multiple modes return a list.
        return values[0] if len(values) == 1 else values

    @staticmethod
    def _aggregate(
        query: AnalyticsQuery,
        dataframe: pd.DataFrame,
    ):
        """Perform numerical aggregation."""

        column = query.column
        aggregation = query.aggregation or query.intent

        if column is None:
            raise AnalyticsExecutionError(
                "A column is required for aggregation."
            )

        if not is_numeric_dtype(dataframe[column]):
            raise AnalyticsExecutionError(
                f"Column '{column}' must contain numeric data."
            )

        series = dataframe[column]

        if aggregation == "sum":
            value = series.sum()

        elif aggregation == "average":
            value = series.mean()

        elif aggregation == "minimum":
            value = series.min()

        elif aggregation == "maximum":
            value = series.max()

        else:
            raise AnalyticsExecutionError(
                f"Unsupported aggregation: {aggregation}"
            )

        if pd.isna(value):
            return None

        return float(value)

    @staticmethod
    def _group_by(
        query: AnalyticsQuery,
        dataframe: pd.DataFrame,
    ):
        """Group records and perform aggregation."""

        group_column = query.group_by
        metric_column = query.column
        aggregation = query.aggregation or "count"

        if group_column is None:
            raise AnalyticsExecutionError(
                "A grouping column is required."
            )

        grouped = dataframe.groupby(
            group_column,
            dropna=False,
        )

        if aggregation == "count":
            if metric_column:
                result = grouped[metric_column].count()
            else:
                result = grouped.size()

        else:
            if metric_column is None:
                raise AnalyticsExecutionError(
                    "A metric column is required."
                )

            if not is_numeric_dtype(dataframe[metric_column]):
                raise AnalyticsExecutionError(
                    f"Column '{metric_column}' must be numeric."
                )

            if aggregation == "sum":
                result = grouped[metric_column].sum()

            elif aggregation == "average":
                result = grouped[metric_column].mean()

            elif aggregation == "minimum":
                result = grouped[metric_column].min()

            elif aggregation == "maximum":
                result = grouped[metric_column].max()

            else:
                raise AnalyticsExecutionError(
                    f"Unsupported aggregation: {aggregation}"
                )

        return result.reset_index().to_dict(orient="records")

    @staticmethod
    def _top_n(
        query: AnalyticsQuery,
        dataframe: pd.DataFrame,
    ):
        """Return top or bottom N records or groups."""

        metric_column = query.column
        group_column = query.group_by
        limit = query.limit
        sort_order = query.sort_order or "descending"

        if metric_column is None or limit is None:
            raise AnalyticsExecutionError(
                "Top-N queries require a metric column and limit."
            )

        ascending = sort_order == "ascending"

        if group_column:
            result = (
                dataframe.groupby(
                    group_column,
                    dropna=False,
                )[metric_column]
                .sum()
                .reset_index()
            )
        else:
            result = dataframe[[metric_column]].copy()

        result = result.sort_values(
            by=metric_column,
            ascending=ascending,
            na_position="last",
        )

        return result.head(limit).to_dict(orient="records")

    @staticmethod
    def _missing_values(
        query: AnalyticsQuery,
        dataframe: pd.DataFrame,
    ):
        """Calculate missing-value counts."""

        if query.column:
            return {
                query.column: int(
                    dataframe[query.column].isna().sum()
                )
            }

        missing = dataframe.isna().sum()

        return {
            column: int(count)
            for column, count in missing.items()
        }

    @staticmethod
    def _summary(dataframe: pd.DataFrame):
        """Generate dataset summary."""

        column_details = {}

        for column in dataframe.columns:
            column_details[column] = {
                "data_type": str(dataframe[column].dtype),
                "missing_values": int(
                    dataframe[column].isna().sum()
                ),
                "unique_values": int(
                    dataframe[column].nunique()
                ),
            }

        return {
            "total_rows": int(len(dataframe)),
            "total_columns": int(len(dataframe.columns)),
            "columns": column_details,
        }


# Reusable service instance
analytics_service = AnalyticsService()


def execute_analytics_query(
    query: AnalyticsQuery,
    dataframe: pd.DataFrame,
) -> AnalyticsResult:

    return analytics_service.execute_query(
        query=query,
        dataframe=dataframe,
    )