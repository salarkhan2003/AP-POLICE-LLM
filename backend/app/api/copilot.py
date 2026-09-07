"""Copilot chat endpoints."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from uuid import uuid4
import logging

from rag.retrieval.retrieval_service import RetrievalService
from rag.embeddings.embedding_service import SentenceTransformerEmbedding
from rag.vector_store.pgvector_store import PgVectorStore
from rag.generation.prompt_builder import PromptBuilder
from rag.citations.citation_tracker import CitationTracker
from backend.app.llm.provider import create_llm_provider, LLMProvider
from backend.app.core.config import settings
from backend.app.api.health import set_model_status

logger = logging.getLogger(__name__)

router = APIRouter()


def get_llm_provider() -> LLMProvider:
    """Get LLM provider from settings."""
    return create_llm_provider(
        provider_type=settings.LLM_PROVIDER,
        model_name=settings.LLM_MODEL,
        device=settings.LLM_DEVICE,
        use_4bit=settings.LOCAL_MODEL_4BIT,
    )


# Initialize services (will be replaced with proper dependency injection)
embedding_service = SentenceTransformerEmbedding()
vector_store = PgVectorStore(settings.database_url)
retrieval_service = RetrievalService(embedding_service=embedding_service, vector_store=vector_store)
prompt_builder = PromptBuilder()
llm_provider = get_llm_provider()


class ChatRequest(BaseModel):
    """Chat request schema."""

    query: str
    top_k: int = 5
    filters: Optional[dict] = None
    language: str = "en"


class SourceDocument(BaseModel):
    """Source document schema."""

    title: str
    document_type: str
    page_number: Optional[int] = None
    relevance_score: float


class ChatResponse(BaseModel):
    """Chat response schema."""

    answer: str
    sources: List[SourceDocument]
    confidence: float
    retrieved_chunks: List[dict]
    query_id: str
    model_info: dict


@router.post("/query", response_model=ChatResponse)
async def query_copilot(request: ChatRequest):
    """Query the AI copilot.

    This endpoint processes a user query through the RAG pipeline:
    1. Generates query embedding
    2. Retrieves relevant documents
    3. Builds a grounded prompt
    4. Generates response with citations
    """
    retrieval_chunks = []
    retrieval_error = None

    # Step 1: Try RAG retrieval — non-fatal if DB is unavailable
    try:
        retrieval_result = await retrieval_service.retrieve(
            query=request.query,
            top_k=request.top_k,
            filters=request.filters,
        )
        retrieval_chunks = retrieval_result.chunks
    except Exception as e:
        logger.warning(f"RAG retrieval failed (continuing without context): {e}")
        retrieval_error = str(e)

    # Step 2: Track citations from retrieved chunks
    citation_tracker = CitationTracker()
    for chunk in retrieval_chunks:
        citation_tracker.add_citation(chunk, chunk.get("score", 0.0))

    # Step 3: Build prompt (works with empty context)
    prompt = prompt_builder.build(
        query=request.query,
        context_chunks=retrieval_chunks,
        language=request.language,
    )

    # Step 4: Generate response with LLM (always called)
    response_text = await llm_provider.generate(
        prompt,
        max_tokens=settings.MAX_NEW_TOKENS,
        temperature=settings.TEMPERATURE,
        top_p=settings.TOP_P,
    )

    # Update health status on first successful generation
    set_model_status(True, settings.LLM_PROVIDER, settings.LLM_MODEL)

    # Step 5: Format sources
    sources = []
    for citation in citation_tracker.get_citations():
        sources.append(SourceDocument(
            title=citation.title,
            document_type=citation.document_type,
            page_number=citation.page_number,
            relevance_score=citation.relevance_score,
        ))

    # Calculate confidence based on retrieval scores
    if retrieval_chunks:
        avg_score = sum(c.get("score", 0) for c in retrieval_chunks) / len(retrieval_chunks)
        confidence = min(avg_score, 1.0)
    else:
        confidence = 0.0

    return ChatResponse(
        answer=response_text,
        sources=sources,
        confidence=confidence,
        retrieved_chunks=retrieval_chunks,
        query_id=str(uuid4()),
        model_info=llm_provider.get_model_info(),
    )


@router.get("/conversations")
async def list_conversations():
    """List user's conversations.

    TODO: Implement conversation listing
    """
    return {
        "conversations": [],
        "total": 0,
        "page": 1,
        "limit": 20,
    }


@router.get("/model/info")
async def get_model_info():
    """Get current LLM model information."""
    return llm_provider.get_model_info()
