"""FIR assistant endpoints."""

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from uuid import UUID, uuid4

router = APIRouter()


class FIRDraftRequest(BaseModel):
    """FIR draft request schema."""

    complaint_text: str
    language: str = "en"
    template_type: str = "standard"


class FIRDraftResponse(BaseModel):
    """FIR draft response schema."""

    draft_id: UUID
    draft_text: str
    language: str
    sections_referenced: list[str] = []
    citations: list[dict] = []
    warnings: list[str] = []


class FIRValidateRequest(BaseModel):
    """FIR validate request schema."""

    draft_text: str
    draft_id: Optional[UUID] = None


class FIRValidateResponse(BaseModel):
    """FIR validate response schema."""

    is_valid: bool
    issues: list[dict] = []


@router.post("/draft", response_model=FIRDraftResponse)
async def draft_fir(request: FIRDraftRequest):
    """Generate FIR draft.

    TODO: Implement FIR drafting:
    1. Analyze complaint text
    2. Extract relevant sections
    3. Generate FIR draft
    4. Validate format
    5. Return with citations
    """
    return FIRDraftResponse(
        draft_id=uuid4(),
        draft_text="FIR drafting endpoint is not yet implemented.",
        language=request.language,
        sections_referenced=[],
        citations=[],
        warnings=["This is a placeholder response"],
    )


@router.post("/validate", response_model=FIRValidateResponse)
async def validate_fir(request: FIRValidateRequest):
    """Validate FIR draft.

    TODO: Implement FIR validation
    """
    return FIRValidateResponse(
        is_valid=False,
        issues=[
            {
                "type": "placeholder",
                "field": "all",
                "message": "Validation not yet implemented",
                "severity": "warning",
            }
        ],
    )
