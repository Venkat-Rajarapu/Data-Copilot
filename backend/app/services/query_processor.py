import re
from typing import List, Optional

from app.schemas.analytics import AnalyticsQuery


class QueryProcessingError(ValueError):
    """Raised when a natural-language query cannot be processed."""


class QueryProcessor:
    """
    Converts natural-language analytics questions into
    structured analytics queries.

    Uses deterministic rule-based processing.
    """

    AGGREGATION_KEYWORDS = {
    "sum": ["total", "sum", "overall"],
    "average": ["average", "mean"],
    "minimum": ["minimum", "lowest", "smallest"],
    "maximum": ["maximum", "highest", "largest"],
    "mode": [
        "mode",
        "most frequent",
        "most common",
        "most frequently",
        "occurs most frequently",
        "occur most frequently",
        "appears most often",
        "occur most often",
        "occurs most often",
        "frequently occurring",
    ],
}

    SUMMARY_KEYWORDS = [
        "summarize",
        "summary",
        "describe dataset",
        "describe the dataset",
        "dataset overview",
        "overview of dataset",
        "give me an overview",
    ]

    MISSING_KEYWORDS = [
        "missing values",
        "missing data",
        "null values",
        "null records",
        "empty values",
        "missing",
    ]

    def process_query(
        self,
        question: str,
        columns: List[str],
    ) -> AnalyticsQuery:

        if not isinstance(question, str) or not question.strip():
            raise QueryProcessingError(
                "Please enter a valid analytics question."
            )

        if not columns:
            raise QueryProcessingError(
                "The dataset does not contain any columns."
            )

        question = question.strip()
        normalized_question = question.lower()

        normalized_columns = {
            self._normalize(column): column
            for column in columns
        }

        # 1. Dataset summary
        if self._contains_keyword(
            normalized_question,
            self.SUMMARY_KEYWORDS,
        ):
            return AnalyticsQuery(
                question=question,
                intent="summary",
            )

        # 2. Missing values
        if self._contains_keyword(
            normalized_question,
            self.MISSING_KEYWORDS,
        ):
            column = self._find_column(
                normalized_question,
                normalized_columns,
            )

            return AnalyticsQuery(
                question=question,
                intent="missing_values",
                column=column,
            )

        # 3. Top N records
        top_match = re.search(
            r"\btop\s+(\d+)\b",
            normalized_question,
        )

        if top_match:
            limit = int(top_match.group(1))

            if limit < 1 or limit > 100:
                raise QueryProcessingError(
                    "Top N must be between 1 and 100."
                )

            column = self._find_column(
                normalized_question,
                normalized_columns,
                after_keyword="by",
            )

            if column is None:
                raise QueryProcessingError(
                    "Please specify the column to rank by. "
                    "Example: Show the top 5 customers by sales."
                )

            group_by = self._find_entity_column(
                normalized_question,
                normalized_columns,
                column,
            )

            sort_order = self._detect_sort_order(
                normalized_question,
                default="descending",
            )

            return AnalyticsQuery(
                question=question,
                intent="top_n",
                column=column,
                group_by=group_by,
                limit=limit,
                sort_order=sort_order,
            )

        # 4. Count
        if self._is_count_query(normalized_question):
            column = self._find_column(
                normalized_question,
                normalized_columns,
            )

            return AnalyticsQuery(
                question=question,
                intent="count",
                column=column,
                aggregation="count",
            )

        # 5. Aggregation queries
        aggregation = self._detect_aggregation(
            normalized_question
        )

        if aggregation:
            column = self._find_column(
                normalized_question,
                normalized_columns,
            )

            if column is None:
                raise QueryProcessingError(
                    "Please specify a valid dataset column "
                    "for this aggregation."
                )

            group_by = self._find_group_column(
                normalized_question,
                normalized_columns,
                column,
            )

            sort_order = self._detect_sort_order(
                normalized_question
            )

            return AnalyticsQuery(
                question=question,
                intent="group_by" if group_by else aggregation,
                column=column,
                group_by=group_by,
                aggregation=aggregation,
                sort_order=sort_order,
            )

        # 6. Group-by queries without explicit aggregation
        if self._contains_grouping_keyword(
            normalized_question
        ):
            group_by = self._find_group_column(
                normalized_question,
                normalized_columns,
            )

            if group_by is None:
                raise QueryProcessingError(
                    "Please specify a valid column to group by."
                )

            return AnalyticsQuery(
                question=question,
                intent="group_by",
                group_by=group_by,
            )

        raise QueryProcessingError(
            "I couldn't understand this analytics question. "
            "Try asking for a count, sum, average, minimum, "
            "maximum, mode, top N, grouping, missing values, "
            "or dataset summary."
        )

    @staticmethod
    def _normalize(value: str) -> str:
        return re.sub(
            r"[^a-z0-9]+",
            "",
            str(value).lower(),
        )

    @staticmethod
    def _contains_keyword(
        question: str,
        keywords: List[str],
    ) -> bool:

        return any(
            re.search(
                rf"\b{re.escape(keyword)}\b",
                question,
            )
            for keyword in keywords
        )

    def _is_count_query(self, question: str) -> bool:

        patterns = [
            r"\bhow many\b",
            r"\bcount\b",
            r"\bnumber of\b",
            r"\btotal number\b",
            r"\btotal records\b",
            r"\brow count\b",
            r"\bnumber of records\b",
        ]

        return any(
            re.search(pattern, question)
            for pattern in patterns
        )

    def _detect_aggregation(
        self,
        question: str,
    ) -> Optional[str]:

        for intent, keywords in self.AGGREGATION_KEYWORDS.items():
            if self._contains_keyword(question, keywords):
                return intent

        return None

    def _detect_sort_order(
        self,
        question: str,
        default: Optional[str] = None,
    ) -> Optional[str]:

        ascending_keywords = [
            "ascending",
            "asc",
            "lowest first",
            "smallest first",
            "lowest to highest",
            "smallest to largest",
        ]

        descending_keywords = [
            "descending",
            "desc",
            "highest first",
            "largest first",
            "highest to lowest",
            "largest to smallest",
        ]

        if self._contains_keyword(
            question,
            ascending_keywords,
        ):
            return "ascending"

        if self._contains_keyword(
            question,
            descending_keywords,
        ):
            return "descending"

        return default

    def _find_column(
        self,
        question: str,
        normalized_columns: dict,
        after_keyword: Optional[str] = None,
    ) -> Optional[str]:

        search_text = question

        if after_keyword:
            match = re.search(
                rf"\b{re.escape(after_keyword)}\b",
                question,
            )

            if match:
                search_text = question[match.end():]

        matches = []

        for normalized_name, original_name in normalized_columns.items():
            if not normalized_name:
                continue

            if normalized_name in self._normalize(search_text):
                matches.append(
                    (len(normalized_name), original_name)
                )

        if not matches:
            return None

        matches.sort(reverse=True)

        return matches[0][1]

    def _find_group_column(
        self,
        question: str,
        normalized_columns: dict,
        exclude_column: Optional[str] = None,
    ) -> Optional[str]:

        match = re.search(
            r"\b(?:by|per|for each)\s+(.+)$",
            question,
        )

        if not match:
            return None

        grouping_text = match.group(1)

        return self._find_column(
            grouping_text,
            {
                key: value
                for key, value in normalized_columns.items()
                if value != exclude_column
            },
        )

    def _find_entity_column(
        self,
        question: str,
        normalized_columns: dict,
        metric_column: str,
    ) -> Optional[str]:

        top_match = re.search(
            r"\btop\s+\d+\s+(.+?)\s+by\b",
            question,
        )

        if not top_match:
            return None

        entity_text = top_match.group(1).strip()
        entity_normalized = self._normalize(entity_text)

        if entity_normalized.endswith("s"):
            entity_normalized = entity_normalized[:-1]

        candidates = {
            key: value
            for key, value in normalized_columns.items()
            if value != metric_column
        }

        for normalized_name, original_name in candidates.items():

            if entity_normalized == normalized_name:
                return original_name

            column_words = re.findall(
                r"[a-z0-9]+",
                original_name.lower(),
            )

            normalized_words = [
                self._normalize(word)
                for word in column_words
            ]

            if entity_normalized in normalized_words:
                return original_name

        return None

    @staticmethod
    def _contains_grouping_keyword(
        question: str,
    ) -> bool:

        patterns = [
            r"\bgroup(?:ed)?\s+by\b",
            r"\bbreakdown\s+by\b",
            r"\bby\s+each\b",
            r"\bper\b",
            r"\bfor each\b",
        ]

        return any(
            re.search(pattern, question)
            for pattern in patterns
        )


query_processor = QueryProcessor()


def process_query(
    question: str,
    columns: List[str],
) -> AnalyticsQuery:

    return query_processor.process_query(
        question=question,
        columns=columns,
    )