"""Document ingestion pipeline for RAG."""

import os
import uuid
import hashlib
from pathlib import Path
from typing import Optional
from dataclasses import dataclass

from rag.embeddings.embedding_service import SentenceTransformerEmbedding, EmbeddingService
from rag.vector_store.pgvector_store import PgVectorStore
from rag.chunking.text_chunker import RAGTextChunker, RAGChunk
from preprocessing.loaders.pdf_loader import PDFLoader
from preprocessing.loaders.docx_loader import DOCXLoader
from preprocessing.loaders.text_loader import TextLoader
from preprocessing.cleaning.text_cleaner import DefaultTextCleaner


@dataclass
class IngestionResult:
    """Result of document ingestion."""

    document_id: str
    title: str
    file_path: str
    chunk_count: int
    status: str
    error: Optional[str] = None


class DocumentIngestionPipeline:
    """Pipeline for ingesting documents into the RAG system."""

    def __init__(
        self,
        embedding_service: Optional[EmbeddingService] = None,
        vector_store: Optional[PgVectorStore] = None,
        chunk_size: int = 512,
        chunk_overlap: int = 64,
    ):
        """Initialize ingestion pipeline.

        Args:
            embedding_service: Service for generating embeddings.
            vector_store: Vector store for storing chunks.
            chunk_size: Size of text chunks.
            chunk_overlap: Overlap between chunks.
        """
        self.embedding_service = embedding_service or SentenceTransformerEmbedding()
        self.vector_store = vector_store
        self.chunker = RAGTextChunker(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
        self.cleaner = DefaultTextCleaner()
        
        # Loaders for different file types
        self.loaders = {
            "pdf": PDFLoader(),
            "docx": DOCXLoader(),
            "txt": TextLoader(),
            "md": TextLoader(),
        }

    def _get_loader(self, file_path: str):
        """Get appropriate loader for file type."""
        ext = Path(file_path).suffix.lower().lstrip(".")
        return self.loaders.get(ext)

    def _calculate_file_hash(self, file_path: str) -> str:
        """Calculate SHA256 hash of file."""
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()

    async def ingest_file(self, file_path: str) -> IngestionResult:
        """Ingest a single file.

        Args:
            file_path: Path to file to ingest.

        Returns:
            IngestionResult with status and metadata.
        """
        try:
            # Get appropriate loader
            loader = self._get_loader(file_path)
            if not loader:
                return IngestionResult(
                    document_id="",
                    title="",
                    file_path=file_path,
                    chunk_count=0,
                    status="error",
                    error=f"Unsupported file type: {Path(file_path).suffix}"
                )

            # Load document
            doc_data = loader.load(file_path)
            
            # Generate document ID
            document_id = str(uuid.uuid4())
            
            # Clean text
            content = self.cleaner.clean(doc_data["content"])
            
            # Extract metadata
            metadata = doc_data.get("metadata", {})
            title = metadata.get("title", Path(file_path).stem)
            
            # Determine document type from file extension
            doc_type = Path(file_path).suffix.lower().lstrip(".")
            
            # Create document record
            document = {
                "id": document_id,
                "title": title,
                "document_type": doc_type,
                "department": metadata.get("department"),
                "version": metadata.get("version"),
                "issue_date": metadata.get("issue_date"),
                "effective_date": metadata.get("effective_date"),
                "jurisdiction": metadata.get("jurisdiction"),
                "language": metadata.get("language", "en"),
                "classification": "public",
                "source": metadata.get("source", file_path),
                "file_path": file_path,
                "file_hash": self._calculate_file_hash(file_path),
            }

            # Chunk the content
            chunks = self.chunker.chunk(
                text=content,
                document_id=document_id,
                metadata={
                    "title": title,
                    "document_type": doc_type,
                }
            )

            # Add page information if available
            pages = doc_data.get("pages", [])
            if pages:
                # Distribute chunks across pages
                self._assign_page_numbers(chunks, pages, content)

            # Generate embeddings for all chunks
            chunk_texts = [chunk.text for chunk in chunks]
            embeddings = await self.embedding_service.embed(chunk_texts)

            # Prepare chunks for storage
            chunks_for_storage = []
            for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
                chunk_data = {
                    "id": str(uuid.uuid4()),
                    "document_id": document_id,
                    "chunk_index": chunk.chunk_index,
                    "content": chunk.text,
                    "embedding": embedding,
                    "title": title,
                    "document_type": doc_type,
                    "department": document.get("department"),
                    "version": document.get("version"),
                    "issue_date": document.get("issue_date"),
                    "effective_date": document.get("effective_date"),
                    "jurisdiction": document.get("jurisdiction"),
                    "language": document.get("language"),
                    "classification": document.get("classification"),
                    "source": document.get("source"),
                    "page_number": chunk.metadata.get("page_number") if chunk.metadata else None,
                    "metadata": chunk.metadata or {},
                }
                chunks_for_storage.append(chunk_data)

            # Store in vector store
            if self.vector_store:
                await self.vector_store.add_document(document)
                await self.vector_store.add(chunks_for_storage)

            return IngestionResult(
                document_id=document_id,
                title=title,
                file_path=file_path,
                chunk_count=len(chunks),
                status="success",
            )

        except Exception as e:
            return IngestionResult(
                document_id="",
                title="",
                file_path=file_path,
                chunk_count=0,
                status="error",
                error=str(e),
            )

    def _assign_page_numbers(self, chunks: list[RAGChunk], pages: list[dict], full_text: str):
        """Assign page numbers to chunks based on content position."""
        # Simple heuristic: distribute chunks evenly across pages
        if not pages:
            return
            
        total_chunks = len(chunks)
        total_pages = len(pages)
        
        for i, chunk in enumerate(chunks):
            # Calculate approximate page based on chunk position
            page_idx = min(int(i * total_pages / total_chunks), total_pages - 1)
            if chunk.metadata is None:
                chunk.metadata = {}
            chunk.metadata["page_number"] = pages[page_idx].get("page_number", page_idx + 1)

    async def ingest_directory(self, directory: str) -> list[IngestionResult]:
        """Ingest all supported files in a directory.

        Args:
            directory: Path to directory to scan.

        Returns:
            List of IngestionResult for each file.
        """
        results = []
        supported_extensions = {".pdf", ".docx", ".txt", ".md"}
        
        for root, dirs, files in os.walk(directory):
            for file in files:
                if Path(file).suffix.lower() in supported_extensions:
                    file_path = os.path.join(root, file)
                    result = await self.ingest_file(file_path)
                    results.append(result)
        
        return results
