import json
from typing import List

from google import genai
from google.genai import types

from app.core.config import settings
from app.schemas.analytics import AnalyticsQuery


class GeminiServiceError(Exception):
    """Raised when Gemini query processing fails."""


class GeminiService:
    """
    Converts natural-language analytics questions
    into structured AnalyticsQuery objects using Gemini.
    """

    def __init__(self):
        self.client = None

        if settings.GEMINI_API_KEY:
            self.client = genai.Client(
                api_key=settings.GEMINI_API_KEY
            )

        self.model = settings.GEMINI_MODEL

    def generate_analytics_query(
        self,
        question: str,
        columns: List[str],
    ) -> AnalyticsQuery:

        if not question or not question.strip():
            raise GeminiServiceError(
                "Please enter an analytics question."
            )

        if not columns:
            raise GeminiServiceError(
                "The dataset does not contain any columns."
            )

        if self.client is None:
            raise GeminiServiceError(
                "Gemini API key is not configured."
            )

        prompt = f"""
You are an analytics query understanding assistant.

Convert the user's question into a structured analytics query.

Available dataset columns:
{json.dumps(columns)}

Supported intents:
- count
- sum
- average
- minimum
- maximum
- mode
- top_n
- group_by
- missing_values
- summary

Supported aggregations:
- count
- sum
- average
- minimum
- maximum
- mode

Supported sort orders:
- ascending
- descending

Rules:
1. Use only the available dataset columns.
2. Never invent column names.
3. Preserve the original question.
4. Identify the correct analytics intent.
5. Use exact dataset column names.
6. For Top-N queries, provide a limit between 1 and 100.
7. For grouped calculations, always use intent "group_by".
8. For grouped calculations, identify both the metric column
   and grouping column.
9. For Top-N customer queries, identify the customer column
   as group_by and the metric column as column.
10. Use descending order for "top" and ascending order for "bottom".
11. Never generate Python code or SQL.
12. Never execute operations.

MODE DETECTION RULES:
13. Interpret "mode", "most frequent", "most common",
    "occurs most frequently", "appears most often",
    and "most frequently occurring" as statistical mode.
14. For statistical mode questions, use intent "mode".
15. Set aggregation to "mode".
16. Identify the column whose most frequent value is requested.
17. Mode works with both numeric and categorical columns.
18. Do not interpret mode questions as maximum, minimum,
    or summary queries.
19. Do not use "maximum" just because the question contains
    words such as "most" or "frequently".

Examples:

Question: Show total sales by city
Response:
{{
    "question": "Show total sales by city",
    "intent": "group_by",
    "column": "sales",
    "group_by": "city",
    "aggregation": "sum",
    "limit": null,
    "sort_order": null
}}

Question: Show the top 2 customers by sales
Response:
{{
    "question": "Show the top 2 customers by sales",
    "intent": "top_n",
    "column": "sales",
    "group_by": "customer_name",
    "aggregation": "sum",
    "limit": 2,
    "sort_order": "descending"
}}

Question: What is the mode of Age?
Response:
{{
    "question": "What is the mode of Age?",
    "intent": "mode",
    "column": "Age",
    "group_by": null,
    "aggregation": "mode",
    "limit": null,
    "sort_order": null
}}

Question: Find the most frequent City
Response:
{{
    "question": "Find the most frequent City",
    "intent": "mode",
    "column": "City",
    "group_by": null,
    "aggregation": "mode",
    "limit": null,
    "sort_order": null
}}

Question: Which age occurs most frequently?
Response:
{{
    "question": "Which age occurs most frequently?",
    "intent": "mode",
    "column": "Age",
    "group_by": null,
    "aggregation": "mode",
    "limit": null,
    "sort_order": null
}}

User question:
{question}
"""

        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=AnalyticsQuery,
                ),
            )

            if not response.text:
                raise GeminiServiceError(
                    "Gemini returned an empty response."
                )

            query_data = json.loads(response.text)

            analytics_query = AnalyticsQuery.model_validate(
                query_data
            )

            # Preserve the original question.
            analytics_query.question = question

            # Normalize grouped aggregation queries.
            if (
                analytics_query.group_by is not None
                and analytics_query.intent in {
                    "count",
                    "sum",
                    "average",
                    "minimum",
                    "maximum",
                }
            ):
                analytics_query = analytics_query.model_copy(
                    update={"intent": "group_by"}
                )

            return analytics_query

        except GeminiServiceError:
            raise

        except Exception as exc:
            status_code = getattr(exc, "code", None)

            if status_code == 503:
                raise GeminiServiceError(
                    "Gemini is temporarily overloaded. "
                    "Please try again later."
                ) from exc

            raise GeminiServiceError(
                f"Gemini query processing failed: {exc}"
            ) from exc


# Reusable Gemini service instance.
gemini_service = GeminiService()


def generate_analytics_query(
    question: str,
    columns: List[str],
) -> AnalyticsQuery:

    return gemini_service.generate_analytics_query(
        question=question,
        columns=columns,
    )