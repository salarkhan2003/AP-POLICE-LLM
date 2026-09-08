"""Document ingestion command for RAG."""

import asyncio
import argparse
import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from rag.ingestion.pipeline import DocumentIngestionPipeline
from rag.embeddings.embedding_service import SentenceTransformerEmbedding
from rag.vector_store.pgvector_store import PgVectorStore

DEFAULT_DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://ap_user:ap_password@localhost:5432/ap_police_llm",
)


async def main():
    """Main ingestion function."""
    parser = argparse.ArgumentParser(description="Ingest documents into RAG system")
    parser.add_argument(
        "--input", 
        type=str, 
        default="data/public/",
        help="Input directory or file path"
    )
    parser.add_argument(
        "--database-url",
        type=str,
        default=DEFAULT_DATABASE_URL,
        help="PostgreSQL connection URL (defaults to DATABASE_URL env var)"
    )
    parser.add_argument(
        "--embedding-model",
        type=str,
        default="sentence-transformers/all-mpnet-base-v2",
        help="Embedding model name"
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=512,
        help="Chunk size in characters"
    )
    parser.add_argument(
        "--chunk-overlap",
        type=int,
        default=64,
        help="Chunk overlap in characters"
    )
    parser.add_argument(
        "--initialize-db",
        action="store_true",
        help="Initialize database tables"
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("AP Police LLM - Document Ingestion")
    print("=" * 60)
    
    # Initialize components
    print("\n1. Initializing embedding service...")
    embedding_service = SentenceTransformerEmbedding(args.embedding_model)
    
    print("2. Initializing vector store...")
    vector_store = PgVectorStore(args.database_url)
    
    if args.initialize_db:
        print("3. Initializing database tables...")
        await vector_store.initialize()
        print("   Database initialized successfully!")
    
    # Create ingestion pipeline
    pipeline = DocumentIngestionPipeline(
        embedding_service=embedding_service,
        vector_store=vector_store,
        chunk_size=args.chunk_size,
        chunk_overlap=args.chunk_overlap,
    )
    
    # Process input
    input_path = Path(args.input)
    
    if input_path.is_file():
        print(f"\n4. Ingesting file: {input_path}")
        result = await pipeline.ingest_file(str(input_path))
        print(f"   Status: {result.status}")
        print(f"   Document ID: {result.document_id}")
        print(f"   Title: {result.title}")
        print(f"   Chunks: {result.chunk_count}")
        if result.error:
            print(f"   Error: {result.error}")
    
    elif input_path.is_dir():
        print(f"\n4. Scanning directory: {input_path}")
        results = await pipeline.ingest_directory(str(input_path))
        
        print(f"\n   Found {len(results)} files")
        successful = sum(1 for r in results if r.status == "success")
        failed = sum(1 for r in results if r.status == "error")
        
        print(f"   Successful: {successful}")
        print(f"   Failed: {failed}")
        
        for result in results:
            status_icon = "✓" if result.status == "success" else "✗"
            print(f"   {status_icon} {result.file_path}: {result.chunk_count} chunks")
            if result.error:
                print(f"     Error: {result.error}")
    
    else:
        print(f"\n   Error: {input_path} does not exist")
        return
    
    # Cleanup
    await vector_store.close()
    
    print("\n" + "=" * 60)
    print("Ingestion complete!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
