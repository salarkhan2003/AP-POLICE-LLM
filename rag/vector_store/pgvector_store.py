"""pgvector storage for RAG."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional
import asyncpg
import json


@dataclass
class SearchResult:
    """Search result from vector store."""

    chunk_id: str
    document_id: str
    content: str
    score: float
    title: Optional[str] = None
    document_type: Optional[str] = None
    page_number: Optional[int] = None
    metadata: Optional[dict] = None


class VectorStore(ABC):
    """Abstract base class for vector storage."""

    @abstractmethod
    async def add(self, chunks: list[dict]) -> None:
        """Add chunks to vector store.

        Args:
            chunks: List of chunk dictionaries with embeddings.
        """
        ...

    @abstractmethod
    async def search(
        self,
        query_embedding: list[float],
        top_k: int = 5,
        filters: Optional[dict] = None,
    ) -> list[SearchResult]:
        """Search for similar chunks.

        Args:
            query_embedding: Query embedding vector.
            top_k: Number of results to return.
            filters: Optional metadata filters.

        Returns:
            List of SearchResult objects.
        """
        ...

    @abstractmethod
    async def delete(self, document_id: str) -> None:
        """Delete all chunks for a document.

        Args:
            document_id: Document identifier.
        """
        ...


class PgVectorStore(VectorStore):
    """PostgreSQL + pgvector storage implementation."""

    def __init__(self, connection_string: str):
        """Initialize pgvector store.

        Args:
            connection_string: PostgreSQL connection string.
        """
        self.connection_string = connection_string
        self._pool = None

    async def _get_pool(self):
        """Get or create connection pool."""
        if self._pool is None:
            # Convert asyncpg connection string
            conn_str = self.connection_string.replace("+asyncpg", "")
            self._pool = await asyncpg.create_pool(conn_str)
        return self._pool

    async def initialize(self):
        """Initialize database tables and extensions."""
        pool = await self._get_pool()
        async with pool.acquire() as conn:
            # Enable pgvector extension
            await conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
            
            # Create documents table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    id VARCHAR(36) PRIMARY KEY,
                    title VARCHAR(500) NOT NULL,
                    document_type VARCHAR(50) NOT NULL,
                    department VARCHAR(100),
                    version VARCHAR(20),
                    issue_date VARCHAR(20),
                    effective_date VARCHAR(20),
                    jurisdiction VARCHAR(100),
                    language VARCHAR(10) DEFAULT 'en',
                    classification VARCHAR(20) DEFAULT 'public',
                    source VARCHAR(500),
                    file_path VARCHAR(1000),
                    file_hash VARCHAR(64),
                    created_at TIMESTAMP DEFAULT NOW()
                )
            """)
            
            # Create chunks table with vector column
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS chunks (
                    id VARCHAR(36) PRIMARY KEY,
                    document_id VARCHAR(36) NOT NULL,
                    chunk_index INTEGER NOT NULL,
                    content TEXT NOT NULL,
                    embedding vector(384),
                    title VARCHAR(500),
                    document_type VARCHAR(50),
                    department VARCHAR(100),
                    version VARCHAR(20),
                    issue_date VARCHAR(20),
                    effective_date VARCHAR(20),
                    jurisdiction VARCHAR(100),
                    language VARCHAR(10),
                    classification VARCHAR(20),
                    source VARCHAR(500),
                    page_number INTEGER,
                    metadata_json JSONB,
                    created_at TIMESTAMP DEFAULT NOW()
                )
            """)
            
            # Create index for vector similarity search
            await conn.execute("""
                CREATE INDEX IF NOT EXISTS chunks_embedding_idx 
                ON chunks 
                USING ivfflat (embedding vector_cosine_ops)
                WITH (lists = 100)
            """)
            
            # Create index for document_id
            await conn.execute("""
                CREATE INDEX IF NOT EXISTS chunks_document_id_idx 
                ON chunks (document_id)
            """)

    async def add(self, chunks: list[dict]) -> None:
        """Add chunks to pgvector store.

        Args:
            chunks: List of chunk dictionaries with embeddings.
        """
        pool = await self._get_pool()
        async with pool.acquire() as conn:
            for chunk in chunks:
                # Convert embedding to string format for pgvector
                embedding_str = "[" + ",".join(str(x) for x in chunk["embedding"]) + "]"
                
                await conn.execute("""
                    INSERT INTO chunks (
                        id, document_id, chunk_index, content, embedding,
                        title, document_type, department, version,
                        issue_date, effective_date, jurisdiction,
                        language, classification, source, page_number, metadata_json
                    ) VALUES (
                        $1, $2, $3, $4, $5::vector,
                        $6, $7, $8, $9, $10, $11, $12, $13, $14, $15, $16, $17::jsonb
                    )
                """,
                    chunk["id"],
                    chunk["document_id"],
                    chunk["chunk_index"],
                    chunk["content"],
                    embedding_str,
                    chunk.get("title"),
                    chunk.get("document_type"),
                    chunk.get("department"),
                    chunk.get("version"),
                    chunk.get("issue_date"),
                    chunk.get("effective_date"),
                    chunk.get("jurisdiction"),
                    chunk.get("language"),
                    chunk.get("classification"),
                    chunk.get("source"),
                    chunk.get("page_number"),
                    json.dumps(chunk.get("metadata", {})),
                )

    async def add_document(self, document: dict) -> None:
        """Add document metadata to documents table.

        Args:
            document: Document metadata dictionary.
        """
        pool = await self._get_pool()
        async with pool.acquire() as conn:
            await conn.execute("""
                INSERT INTO documents (
                    id, title, document_type, department, version,
                    issue_date, effective_date, jurisdiction,
                    language, classification, source, file_path, file_hash
                ) VALUES (
                    $1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13
                )
                ON CONFLICT (id) DO UPDATE SET
                    title = EXCLUDED.title,
                    document_type = EXCLUDED.document_type
            """,
                document["id"],
                document["title"],
                document["document_type"],
                document.get("department"),
                document.get("version"),
                document.get("issue_date"),
                document.get("effective_date"),
                document.get("jurisdiction"),
                document.get("language", "en"),
                document.get("classification", "public"),
                document.get("source"),
                document.get("file_path"),
                document.get("file_hash"),
            )

    async def search(
        self,
        query_embedding: list[float],
        top_k: int = 5,
        filters: Optional[dict] = None,
    ) -> list[SearchResult]:
        """Search for similar chunks.

        Args:
            query_embedding: Query embedding vector.
            top_k: Number of results to return.
            filters: Optional metadata filters.

        Returns:
            List of SearchResult objects.
        """
        pool = await self._get_pool()
        async with pool.acquire() as conn:
            # Build query with optional filters
            query = """
                SELECT 
                    id, document_id, content, 
                    1 - (embedding <=> $1::vector) as score,
                    title, document_type, page_number, metadata_json
                FROM chunks
                WHERE 1=1
            """
            params = ["[" + ",".join(str(x) for x in query_embedding) + "]"]
            param_idx = 2
            
            # Apply filters
            if filters:
                if "classification" in filters:
                    query += f" AND classification = ${param_idx}"
                    params.append(filters["classification"])
                    param_idx += 1
                if "document_type" in filters:
                    query += f" AND document_type = ${param_idx}"
                    params.append(filters["document_type"])
                    param_idx += 1
                if "department" in filters:
                    query += f" AND department = ${param_idx}"
                    params.append(filters["department"])
                    param_idx += 1
                if "jurisdiction" in filters:
                    query += f" AND jurisdiction = ${param_idx}"
                    params.append(filters["jurisdiction"])
                    param_idx += 1
            
            query += f" ORDER BY embedding <=> $1::vector LIMIT ${param_idx}"
            params.append(top_k)
            
            rows = await conn.fetch(query, *params)
            
            results = []
            for row in rows:
                results.append(SearchResult(
                    chunk_id=row["id"],
                    document_id=row["document_id"],
                    content=row["content"],
                    score=float(row["score"]),
                    title=row.get("title"),
                    document_type=row.get("document_type"),
                    page_number=row.get("page_number"),
                    metadata=json.loads(row["metadata_json"]) if row.get("metadata_json") else None,
                ))
            
            return results

    async def delete(self, document_id: str) -> None:
        """Delete all chunks for a document.

        Args:
            document_id: Document identifier.
        """
        pool = await self._get_pool()
        async with pool.acquire() as conn:
            await conn.execute("DELETE FROM chunks WHERE document_id = $1", document_id)
            await conn.execute("DELETE FROM documents WHERE id = $1", document_id)

    async def close(self):
        """Close connection pool."""
        if self._pool:
            await self._pool.close()
