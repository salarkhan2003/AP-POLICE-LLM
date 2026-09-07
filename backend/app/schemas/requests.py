"""Request and response schemas."""

from pydantic import BaseModel, Field
from typing import Optional, List, Any
from uuid import UUID
from datetime import datetime


# ---- Common Schemas ----

class ErrorResponse(BaseModel):
    """Error response schema."""

    success: bool = False
    error: dict
    metadata: Optional[dict] = None


class SuccessResponse(BaseModel):
    """Success response schema."""

    success: bool = True
    data: Any
    metadata: Optional[dict] = None


# ---- Auth Schemas ----

class LoginRequest(BaseModel):
    """Login request schema."""

    username: str
    password: str


class LoginResponse(BaseModel):
    """Login response schema."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: dict


# ---- Chat Schemas ----

class ChatMessage(BaseModel):
    """Chat message schema."""

    message: str
    conversation_id: Optional[UUID] = None
    context: Optional[dict] = None


class ChatResponseData(BaseModel):
    """Chat response data schema."""

    response: str
    conversation_id: UUID
    message_id: UUID
    citations: List[dict] = []
    metadata: dict = {}


# ---- Search Schemas ----

class SearchQuery(BaseModel):
    """Search query schema."""

    query: str
    filters: Optional[dict] = None
    top_k: int = Field(default=5, ge=1, le=50)


class SearchResult(BaseModel):
    """Search result schema."""

    document_id: UUID
    chunk_id: UUID
    title: str
    document_type: str
    chunk_text: str
    relevance_score: float
    metadata: dict = {}


# ---- FIR Schemas ----

class FIRDraftRequest(BaseModel):
    """FIR draft request schema."""

    complaint_text: str
    language: str = "en"
    template_type: str = "standard"


class FIRDraftData(BaseModel):
    """FIR draft data schema."""

    draft_id: UUID
    draft_text: str
    language: str
    sections_referenced: List[str] = []
    citations: List[dict] = []
    warnings: List[str] = []


# ---- Report Schemas ----

class ReportSummaryRequest(BaseModel):
    """Report summary request schema."""

    text: str
    document_id: Optional[UUID] = None
    summary_type: str = "brief"
    language: str = "en"


class ReportSummaryData(BaseModel):
    """Report summary data schema."""

    summary_id: UUID
    summary_text: str
    language: str
    key_points: List[str] = []
    source_document_id: Optional[UUID] = None


# ---- Translation Schemas ----

class TranslationRequest(BaseModel):
    """Translation request schema."""

    text: str
    source_language: str
    target_language: str


class TranslationData(BaseModel):
    """Translation data schema."""

    translated_text: str
    source_language: str
    target_language: str
    confidence: float
