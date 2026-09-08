"""Tests for crime/case document RAG pipeline.

Uses ONLY synthetic test documents — no real confidential data.
"""

import pytest
import asyncio
import tempfile
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))


class TestCrimeIngestionPipeline:
    """Tests for crime document ingestion."""

    def _create_synthetic_crime_doc(self, tmpdir: str) -> str:
        """Create a synthetic crime-related text document for testing."""
        content = """SYNTHETIC TEST DOCUMENT - NOT REAL CASE DATA

Section 1: Overview of Criminal Procedure
The First Information Report (FIR) is a crucial document in criminal investigations.
Under Section 154 of the Code of Criminal Procedure, 1973, any information relating
to the commission of a cognizable offense must be recorded by the police.

Section 2: FIR Registration Process
When a cognizable offense is reported, the officer in charge of the police station
shall reduce the information into writing and read it over to the informant.
A copy of the FIR shall be given free of cost to the informant.

Section 3: Investigation Procedures
After registration of FIR, the investigating officer shall proceed to the spot
to investigate the case. The officer shall examine witnesses, collect evidence,
and record statements under Section 161 CrPC.

Section 4: Charges and Prosecution
Based on investigation findings, the police may file a charge sheet under
Section 173 CrPC before the appropriate court having jurisdiction.

DISCLAIMER: This is a synthetic document created for testing purposes only.
It does not contain any real case data or confidential information.
"""
        file_path = os.path.join(tmpdir, "synthetic_crime_procedure.txt")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        return file_path

    def test_crime_ingestion_loads_documents(self):
        """Test that crime ingestion loads documents from directory."""
        from rag.ingestion.crime_demo_ingest import _load_documents

        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a synthetic document
            self._create_synthetic_crime_doc(tmpdir)

            docs = _load_documents(tmpdir)

            assert len(docs) == 1
            assert docs[0]["source_category"] == "crime_case_demo"
            assert len(docs[0]["pages"]) >= 1

    def test_crime_ingestion_chunks_text(self):
        """Test that text chunking works correctly."""
        from rag.ingestion.crime_demo_ingest import _chunk_text

        text = "Word " * 600  # 600 words
        chunks = _chunk_text(text, chunk_size=100, overlap=20)

        assert len(chunks) > 1
        for chunk in chunks:
            assert len(chunk.split()) <= 120  # Some overlap allowed

    def test_crime_ingestion_metadata(self):
        """Test that correct metadata is attached to chunks."""
        from rag.ingestion.crime_demo_ingest import _load_documents

        with tempfile.TemporaryDirectory() as tmpdir:
            self._create_synthetic_crime_doc(tmpdir)
            docs = _load_documents(tmpdir)

            doc = docs[0]
            assert doc["source_category"] == "crime_case_demo"
            assert "title" in doc
            assert "id" in doc
            assert "pages" in doc

    def test_crime_index_builds(self):
        """Test that FAISS index is built from synthetic documents."""
        from rag.ingestion.crime_demo_ingest import _load_documents, _chunk_text
        from rag.vector_store.faiss_store import FaissVectorStore
        from rag.embeddings.embedding_service import SentenceTransformerEmbedding
        from backend.app.core.config import settings
        import uuid

        with tempfile.TemporaryDirectory() as tmpdir:
            # Create and load documents
            self._create_synthetic_crime_doc(tmpdir)
            docs = _load_documents(tmpdir)

            # Chunk
            all_chunks = []
            for doc in docs:
                for page in doc["pages"]:
                    chunks = _chunk_text(page["content"], chunk_size=100, overlap=20)
                    for i, text in enumerate(chunks):
                        all_chunks.append({
                            "id": str(uuid.uuid4()),
                            "document_id": doc["id"],
                            "chunk_index": i,
                            "content": text,
                            "title": doc["title"],
                            "document_type": "crime_case",
                            "page_number": page["page_number"],
                            "source_category": "crime_case_demo",
                            "metadata": {"source_category": "crime_case_demo"},
                        })

            assert len(all_chunks) > 0

            # Embed
            embedding_service = SentenceTransformerEmbedding()
            texts = [c["content"] for c in all_chunks]
            embeddings = asyncio.run(embedding_service.embed(texts))

            for chunk, emb in zip(all_chunks, embeddings):
                chunk["embedding"] = emb

            # Store
            index_dir = os.path.join(tmpdir, "test_crime_index")
            store = FaissVectorStore(index_dir=index_dir, dimension=settings.EMBEDDING_DIMENSION)
            asyncio.run(store.add(all_chunks))

            assert store.chunk_count() == len(all_chunks)


class TestCrimeRetrieval:
    """Tests for crime document retrieval."""

    def test_retrieval_service_with_crime_store(self):
        """Test retrieval service works with a crime FAISS store."""
        from rag.vector_store.faiss_store import FaissVectorStore
        from rag.retrieval.retrieval_service import RetrievalService
        from rag.embeddings.embedding_service import SentenceTransformerEmbedding
        from backend.app.core.config import settings
        import uuid

        with tempfile.TemporaryDirectory() as tmpdir:
            embedding_service = SentenceTransformerEmbedding()
            store = FaissVectorStore(index_dir=tmpdir, dimension=settings.EMBEDDING_DIMENSION)

            # Add synthetic chunks
            texts = [
                "FIR registration requires Section 154 of CrPC",
                "Investigation procedures under Section 161",
                "Charge sheet filing under Section 173 CrPC",
            ]
            embeddings = asyncio.run(embedding_service.embed(texts))

            chunks = []
            for i, (text, emb) in enumerate(zip(texts, embeddings)):
                chunks.append({
                    "id": str(uuid.uuid4()),
                    "document_id": "synthetic_doc",
                    "content": text,
                    "embedding": emb,
                    "title": "Synthetic Crime Procedure",
                    "document_type": "crime_case",
                    "source_category": "crime_case_demo",
                    "metadata": {"source_category": "crime_case_demo"},
                })

            asyncio.run(store.add(chunks))

            # Test retrieval
            retrieval_service = RetrievalService(
                embedding_service=embedding_service,
                vector_store=store,
            )

            result = asyncio.run(retrieval_service.retrieve("What is FIR?", top_k=2))

            assert result.total_results > 0
            # source_category is stored in metadata dict
            first_chunk = result.chunks[0]
            assert first_chunk.get("metadata", {}).get("source_category") == "crime_case_demo"

    def test_source_category_filtering(self):
        """Test that source_category metadata is preserved in results."""
        from rag.vector_store.faiss_store import FaissVectorStore
        from rag.retrieval.retrieval_service import RetrievalService
        from rag.embeddings.embedding_service import SentenceTransformerEmbedding
        from backend.app.core.config import settings
        import uuid

        with tempfile.TemporaryDirectory() as tmpdir:
            embedding_service = SentenceTransformerEmbedding()
            store = FaissVectorStore(index_dir=tmpdir, dimension=settings.EMBEDDING_DIMENSION)

            texts = ["Criminal procedure guidelines for police"]
            embeddings = asyncio.run(embedding_service.embed(texts))

            chunks = [{
                "id": str(uuid.uuid4()),
                "document_id": "test_doc",
                "content": texts[0],
                "embedding": embeddings[0],
                "title": "Test Crime Doc",
                "document_type": "crime_case",
                "source_category": "crime_case_demo",
                "metadata": {"source_category": "crime_case_demo"},
            }]

            asyncio.run(store.add(chunks))

            retrieval_service = RetrievalService(
                embedding_service=embedding_service,
                vector_store=store,
            )

            result = asyncio.run(retrieval_service.retrieve("crime procedure", top_k=1))

            assert len(result.chunks) == 1
            assert result.chunks[0].get("metadata", {}).get("source_category") == "crime_case_demo"


class TestCrimeCitationTracker:
    """Tests for citation tracking with crime documents."""

    def test_citation_includes_source_category(self):
        """Test that citations can track source category."""
        from rag.citations.citation_tracker import CitationTracker

        tracker = CitationTracker()
        chunk = {
            "id": "crime_chunk_1",
            "document_id": "crime_doc_1",
            "title": "Synthetic Crime Procedure",
            "document_type": "crime_case",
            "content": "Test content about FIR registration",
            "page_number": 3,
            "metadata": {"source_category": "crime_case_demo"},
        }

        tracker.add_citation(chunk, 0.92)
        citations = tracker.get_citations()

        assert len(citations) == 1
        assert citations[0].title == "Synthetic Crime Procedure"
        assert citations[0].page_number == 3

    def test_format_citations_crime_doc(self):
        """Test citation formatting for crime documents."""
        from rag.citations.citation_tracker import CitationTracker

        tracker = CitationTracker()
        chunk = {
            "id": "crime_chunk_1",
            "document_id": "crime_doc_1",
            "title": "BNS Guide",
            "document_type": "crime_case",
            "page_number": 15,
        }

        tracker.add_citation(chunk, 0.88)
        formatted = tracker.format_citations()

        assert "BNS Guide" in formatted
        assert "page 15" in formatted
        assert "crime_case" in formatted


class TestCrimePromptBuilder:
    """Tests for prompt builder with crime document context."""

    def test_prompt_with_crime_chunks(self):
        """Test prompt construction with crime document chunks."""
        from rag.generation.prompt_builder import PromptBuilder

        builder = PromptBuilder()
        chunks = [
            {
                "content": "Under Section 154 CrPC, FIR must be registered for cognizable offenses.",
                "title": "SOP FIR Registration",
                "document_type": "crime_case",
                "page_number": 1,
                "metadata": {"source_category": "crime_case_demo"},
            }
        ]

        prompt = builder.build("How to register an FIR?", chunks)

        assert "Section 154" in prompt
        assert "[Source 1]" in prompt
        assert "SOP FIR Registration" in prompt
        assert "crime_case" in prompt


class TestSourceCategoryConfig:
    """Tests for source category configuration."""

    def test_source_categories_defined(self):
        """Test that source categories are configured."""
        from backend.app.core.config import settings

        assert "crime_case_demo" in settings.SOURCE_CATEGORIES
        assert "public" in settings.SOURCE_CATEGORIES
        assert len(settings.SOURCE_CATEGORIES) >= 2

    def test_crime_index_dir_configured(self):
        """Test that crime index directory is configured."""
        from backend.app.core.config import settings

        assert settings.CRIME_INDEX_DIR
        assert settings.CRIME_INDEX_DIR != settings.DEMO_INDEX_DIR


class TestEmbeddingModelConfig:
    """Tests for embedding model configuration and index verification."""

    def test_embedding_model_is_mpnet(self):
        """Test that the configured embedding model is all-mpnet-base-v2."""
        from backend.app.core.config import settings

        assert settings.EMBEDDING_MODEL == "sentence-transformers/all-mpnet-base-v2"

    def test_embedding_dimension_is_768(self):
        """Test that the configured embedding dimension is 768."""
        from backend.app.core.config import settings

        assert settings.EMBEDDING_DIMENSION == 768

    def test_embedding_service_loads_correct_model(self):
        """Test that SentenceTransformerEmbedding loads the configured model."""
        from rag.embeddings.embedding_service import SentenceTransformerEmbedding
        from backend.app.core.config import settings

        service = SentenceTransformerEmbedding()
        assert service.model_name == settings.EMBEDDING_MODEL

    def test_embedding_service_dimension_matches_config(self):
        """Test that embedding service dimension matches configuration."""
        from rag.embeddings.embedding_service import SentenceTransformerEmbedding
        from backend.app.core.config import settings

        service = SentenceTransformerEmbedding()
        dim = service.dimension()
        assert dim == settings.EMBEDDING_DIMENSION
        assert dim == 768

    def test_crime_index_has_correct_dimension(self):
        """Test that the crime_demo_index FAISS index has dimension 768."""
        import faiss
        import os
        from backend.app.core.config import settings

        index_path = os.path.join(settings.CRIME_INDEX_DIR, "index.faiss")
        if not os.path.exists(index_path):
            pytest.skip("crime_demo_index not built yet")

        index = faiss.read_index(index_path)
        assert index.d == 768
        assert index.ntotal > 0

    def test_crime_index_chunks_have_metadata(self):
        """Test that crime_demo_index chunks contain required metadata fields."""
        import json
        import os
        from backend.app.core.config import settings

        chunks_path = os.path.join(settings.CRIME_INDEX_DIR, "chunks.json")
        if not os.path.exists(chunks_path):
            pytest.skip("crime_demo_index not built yet")

        with open(chunks_path, "r", encoding="utf-8") as f:
            chunks = json.load(f)

        assert len(chunks) > 0
        for chunk in chunks:
            assert "id" in chunk
            assert "document_id" in chunk
            assert "content" in chunk
            assert "title" in chunk
            assert "metadata" in chunk
            assert chunk["metadata"].get("source_category") == "crime_case_demo"

    def test_crime_index_returns_results_with_metadata(self):
        """Test that crime index retrieval returns chunks with correct metadata."""
        from rag.vector_store.faiss_store import FaissVectorStore
        from rag.retrieval.retrieval_service import RetrievalService
        from rag.embeddings.embedding_service import SentenceTransformerEmbedding
        from backend.app.core.config import settings
        import os

        if not os.path.exists(os.path.join(settings.CRIME_INDEX_DIR, "index.faiss")):
            pytest.skip("crime_demo_index not built yet")

        embedding_service = SentenceTransformerEmbedding()
        store = FaissVectorStore(index_dir=settings.CRIME_INDEX_DIR, dimension=settings.EMBEDDING_DIMENSION)
        retrieval_service = RetrievalService(embedding_service=embedding_service, vector_store=store)

        result = asyncio.run(retrieval_service.retrieve("FIR registration", top_k=3))

        assert result.total_results > 0
        for chunk in result.chunks:
            assert "title" in chunk
            assert "metadata" in chunk
