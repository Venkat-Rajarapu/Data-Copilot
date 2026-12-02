from typing import Any, Literal, Optional

from pydantic import BaseModel, Field


# ==========================================
# QUERY TYPES
# ==========================================

QueryIntent = Literal[
    "count",
    "sum",
    "average",
    "minimum",
    "maximum",
    "mode",
    "top_n",
    "group_by",
    "missing_values",
    "summary",
]

AggregationType = Literal[
    "count",
    "sum",
    "average",
    "minimum",
    "maximum",
    "mode",
]

SortOrder = Literal[
    "ascending",
    "descending",
]


# ==========================================
# ANALYTICS QUERY
# ==========================================

class AnalyticsQuery(BaseModel):

    question: str = Field(
        ...,
        min_length=1,
        description="Original natural-language question.",
    )

    intent: QueryIntent

    column: Optional[str] = None

    group_by: Optional[str] = None

    aggregation: Optional[AggregationType] = None

    limit: Optional[int] = Field(
        default=None,
        ge=1,
        le=100,
    )

    sort_order: Optional[SortOrder] = None


# ==========================================
# ANALYTICS API REQUEST
# ==========================================

class AnalyticsRequest(BaseModel):

    dataset_id: int = Field(
        ...,
        gt=0,
    )

    question: str = Field(
        ...,
        min_length=1,
        max_length=1000,
    )

    use_ai: bool = True


# ==========================================
# ANALYTICS RESPONSE
# ==========================================

class AnalyticsResult(BaseModel):

    question: str

    intent: QueryIntent

    success: bool = True

    message: str

    result: Any = None

    metadata: dict = Field(
        default_factory=dict
    )