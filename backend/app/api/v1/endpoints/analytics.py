from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)

from sqlalchemy.orm import Session

from app.db.dependencies import get_db

from app.core.permissions import require_viewer

from app.schemas.analytics import (
    AnalyticsRequest,
    AnalyticsResult,
)

from app.services.dataset_service import (
    read_dataset,
    validate_stored_file_path,
)

from app.services.conversational_analytics_service import (
    ask_analytics_question,
)

from app.services.genai_service import GeminiServiceError

from app.services.query_processor import QueryProcessingError

from app.services.query_validator import QueryValidationError

from app.services.analytics_service import AnalyticsExecutionError

from database.repositories import dataset_repository


# ==========================================
# ROUTER
# ==========================================

router = APIRouter(
    prefix="/analytics",
    tags=["Conversational Analytics"],
)


# ==========================================
# VERIFY DATASET ACCESS
# ==========================================

def verify_analytics_dataset_access(
    dataset,
    current_user,
):

    # Administrators can access all datasets.

    if current_user.role_id == 1:
        return

    # Other users can access only their own datasets.

    if dataset.owner_id != current_user.id:

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this dataset.",
        )


# ==========================================
# ASK ANALYTICS QUESTION
# ==========================================

@router.post(
    "/ask",
    response_model=AnalyticsResult,
)
def ask_analytics(
    request: AnalyticsRequest,

    db: Session = Depends(get_db),

    current_user=Depends(require_viewer),
):

    # ======================================
    # STEP 1: FIND DATASET
    # ======================================

    dataset = dataset_repository.get_dataset_by_id(
        db=db,
        dataset_id=request.dataset_id,
    )

    if dataset is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dataset not found.",
        )

    # ======================================
    # STEP 2: VERIFY DATASET ACCESS
    # ======================================

    verify_analytics_dataset_access(
        dataset=dataset,
        current_user=current_user,
    )

    # ======================================
    # STEP 3: VALIDATE STORED FILE PATH
    # ======================================

    safe_path = validate_stored_file_path(
        dataset.file_path
    )

    # ======================================
    # STEP 4: LOAD CURRENT DATASET
    # ======================================

    extension = (
        f".{dataset.file_type.lower().lstrip('.')}"
    )

    dataframe = read_dataset(
        file_path=safe_path,
        extension=extension,
    )

    # ======================================
    # STEP 5: PROCESS ANALYTICS QUESTION
    # ======================================

    try:

        result = ask_analytics_question(
            question=request.question,
            dataframe=dataframe,
            use_ai=request.use_ai,
        )

        return result

    except GeminiServiceError as error:

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error),
        ) from error

    except (
        QueryProcessingError,
        QueryValidationError,
        AnalyticsExecutionError,
    ) as error:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error