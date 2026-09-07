"""Copilot chat endpoints.

Supports multiple FAISS indices by source category:
- public: sample/public documents (demo_index/)
- crime_case_demo: crime/case documents (crime_demo_index/)

SECURITY: Real confidential police case records must NOT be uploaded
to external APIs without organizational approval. This demo uses only
approved test/sample documents.
"""

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional, List
from uuid import uuid4
import logging

from rag.retrieval.retrieval_service import RetrievalService
from rag.embeddings.embedding_service import SentenceTransformerEmbedding
from rag.vector_store.faiss_store import FaissVectorStore
from rag.generation.prompt_builder import PromptBuilder
from rag.citations.citation_tracker import CitationTracker
from backend.app.llm.provider import create_llm_provider, LLMProvider
from backend.app.core.config import settings
from backend.app.api.health import set_model_status

logger = logging.getLogger(__name__)

router = APIRouter()


def get_llm_provider() -> LLMProvider:
    """Get LLM provider from settings."""
    return create_llm_provider(provider_type=settings.LLM_PROVIDER)


# Initialize embedding service (shared across all indices)
embedding_service = SentenceTransformerEmbedding()

# Initialize vector stores (one per source category)
_public_store = FaissVectorStore(index_dir=settings.DEMO_INDEX_DIR)
_crime_store = FaissVectorStore(index_dir=settings.CRIME_INDEX_DIR)

# Retrieval services per store
_public_retrieval = RetrievalService(embedding_service=embedding_service, vector_store=_public_store)
_crime_retrieval = RetrievalService(embedding_service=embedding_service, vector_store=_crime_store)

# Shared services
prompt_builder = PromptBuilder()
llm_provider = get_llm_provider()


def _get_retrieval_service(source_category: str) -> RetrievalService:
    """Route to the correct retrieval service based on source category."""
    if source_category == "crime_case_demo":
        return _crime_retrieval
    return _public_retrieval


class ChatRequest(BaseModel):
    """Chat request schema."""

    query: str
    top_k: int = 5
    filters: Optional[dict] = None
    language: str = "en"
    source_category: str = "public"  # public | crime_case_demo


class SourceDocument(BaseModel):
    """Source document schema."""

    title: str
    document_type: str
    page_number: Optional[int] = None
    relevance_score: float
    source_category: Optional[str] = None


class ChatResponse(BaseModel):
    """Chat response schema."""

    answer: str
    sources: List[SourceDocument]
    confidence: float
    retrieved_chunks: List[dict]
    query_id: str
    model_info: dict
    source_category: str


@router.post("/query", response_model=ChatResponse)
async def query_copilot(request: ChatRequest):
    """Query the AI copilot.

    Routes to the appropriate FAISS index based on source_category:
    - "public" → demo_index (sample documents)
    - "crime_case_demo" → crime_demo_index (crime/case documents)

    Only retrieved context chunks are sent to Groq — never full documents.
    """
    retrieval_service = _get_retrieval_service(request.source_category)
    retrieval_chunks = []

    # Step 1: RAG retrieval — non-fatal if index is empty
    try:
        retrieval_result = await retrieval_service.retrieve(
            query=request.query,
            top_k=request.top_k,
            filters=request.filters,
        )
        retrieval_chunks = retrieval_result.chunks
    except Exception as e:
        logger.warning(f"RAG retrieval failed (continuing without context): {e}")

    # Step 2: Track citations from retrieved chunks
    citation_tracker = CitationTracker()
    for chunk in retrieval_chunks:
        citation_tracker.add_citation(chunk, chunk.get("score", 0.0))

    # Step 3: Build prompt (only retrieved context is included)
    prompt = prompt_builder.build(
        query=request.query,
        context_chunks=retrieval_chunks,
        language=request.language,
    )

    # Step 4: Generate response via Groq (only the prompt, not full documents)
    response_text = await llm_provider.generate(
        prompt,
        max_tokens=settings.MAX_NEW_TOKENS,
        temperature=settings.TEMPERATURE,
        top_p=settings.TOP_P,
    )

    # Update health status on first successful generation
    set_model_status(True, settings.LLM_PROVIDER, settings.GROQ_MODEL)

    # Step 5: Format sources (no content exposed in response)
    sources = []
    for citation in citation_tracker.get_citations():
        sources.append(SourceDocument(
            title=citation.title,
            document_type=citation.document_type,
            page_number=citation.page_number,
            relevance_score=citation.relevance_score,
            source_category=request.source_category,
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
        source_category=request.source_category,
    )


@router.get("/conversations")
async def list_conversations():
    """List user's conversations. TODO: Implement."""
    return {"conversations": [], "total": 0, "page": 1, "limit": 20}


@router.get("/model/info")
async def get_model_info():
    """Get current LLM model information."""
    return llm_provider.get_model_info()


@router.get("/indices")
async def list_indices():
    """List available FAISS indices and their chunk counts."""
    return {
        "public": {
            "index_dir": settings.DEMO_INDEX_DIR,
            "chunks": _public_store.chunk_count(),
        },
        "crime_case_demo": {
            "index_dir": settings.CRIME_INDEX_DIR,
            "chunks": _crime_store.chunk_count(),
        },
    }
