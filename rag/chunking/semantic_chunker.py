"""Section-aware semantic chunking for crime documents.

Improvements over basic word-boundary chunking:
- Detects section headings (ALL CAPS, numbered sections, etc.)
- Keeps sections together when possible
- Uses smaller overlap with section-boundary awareness
- Preserves document/section/page metadata

Does NOT modify the original ingestion script.
"""

import re
import hashlib
import uuid
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def _file_hash(file_path: str) -> str:
    sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        for block in iter(lambda: f.read(4096), b""):
            sha256.update(block)
    return sha256.hexdigest()[:12]


def _detect_sections(text: str) -> list[dict]:
    """Split text into sections based on heading patterns.

    Detects:
    - ALL CAPS lines (common in legal docs)
    - Numbered sections (1. Title, 1.1 Sub-section)
    - Lines starting with Section/Chapter/Article
    """
    lines = text.split("\n")
    sections = []
    current_heading = ""
    current_lines = []

    heading_pattern = re.compile(
        r"^("
        r"[A-Z][A-Z\s]{4,}"           # ALL CAPS (4+ chars)
        r"|Section\s+\d+"              # "Section 123"
        r"|Chapter\s+\w+"              # "Chapter V"
        r"|Article\s+\d+"              # "Article 14"
        r"|\d+\.\s+[A-Z]"             # "1. Title"
        r"|\d+\.\d+\s+[A-Z]"          # "1.1 Sub-title"
        r"|Part\s+\w+"                 # "Part I"
        r"|Rule\s+\d+"                 # "Rule 5"
        r"|Regulation\s+\d+"           # "Regulation 3"
        r"|Paragraph\s+\w+"            # "Paragraph A"
        r"|Schedule\s+\w+"             # "Schedule I"
        r")"
    )

    for line in lines:
        stripped = line.strip()
        if stripped and heading_pattern.match(stripped) and len(stripped) < 120:
            if current_lines:
                sections.append({
                    "heading": current_heading,
                    "content": "\n".join(current_lines),
                })
            current_heading = stripped
            current_lines = []
        else:
            current_lines.append(line)

    if current_lines:
        sections.append({
            "heading": current_heading,
            "content": "\n".join(current_lines),
        })

    return sections


def _chunk_section(
    section_text: str,
    heading: str,
    max_words: int = 400,
    min_words: int = 80,
) -> list[str]:
    """Chunk a section, trying to keep it together if small enough."""
    words = section_text.split()

    if len(words) <= max_words:
        if len(words) >= min_words:
            return [section_text]
        return []

    # Split large sections at paragraph boundaries first
    paragraphs = re.split(r"\n\s*\n", section_text)
    chunks = []
    current_chunk_words = []

    for para in paragraphs:
        para_words = para.split()
        if len(current_chunk_words) + len(para_words) <= max_words:
            current_chunk_words.extend(para_words)
        else:
            if len(current_chunk_words) >= min_words:
                chunks.append(" ".join(current_chunk_words))
            current_chunk_words = para_words

    if len(current_chunk_words) >= min_words:
        chunks.append(" ".join(current_chunk_words))
    elif current_chunk_words and chunks:
        # Merge small trailing chunk into last
        chunks[-1] += " " + " ".join(current_chunk_words)
    elif current_chunk_words:
        chunks.append(" ".join(current_chunk_words))

    return chunks


def section_aware_chunk(
    text: str,
    max_words: int = 400,
    min_words: int = 80,
    overlap_sentences: int = 2,
) -> list[dict]:
    """Section-aware chunking with metadata.

    Returns list of dicts with 'content' and optional 'section_heading'.
    """
    sections = _detect_sections(text)
    all_chunks = []

    for section in sections:
        heading = section["heading"]
        content = section["content"]
        section_chunks = _chunk_section(content, heading, max_words, min_words)

        for chunk_text in section_chunks:
            all_chunks.append({
                "content": chunk_text,
                "section_heading": heading,
            })

    # If no sections detected, fall back to paragraph-based chunking
    if not all_chunks:
        paragraphs = re.split(r"\n\s*\n", text)
        current_words = []
        for para in paragraphs:
            para_words = para.split()
            if len(current_words) + len(para_words) <= max_words:
                current_words.extend(para_words)
            else:
                if len(current_words) >= min_words:
                    all_chunks.append({
                        "content": " ".join(current_words),
                        "section_heading": "",
                    })
                current_words = para_words
        if len(current_words) >= min_words:
            all_chunks.append({
                "content": " ".join(current_words),
                "section_heading": "",
            })

    # Add overlap between consecutive chunks
    if overlap_sentences > 0 and len(all_chunks) > 1:
        for i in range(1, len(all_chunks)):
            prev_text = all_chunks[i - 1]["content"]
            sentences = re.split(r"(?<=[.!?])\s+", prev_text)
            overlap_text = " ".join(sentences[-overlap_sentences:])
            all_chunks[i]["content"] = overlap_text + " " + all_chunks[i]["content"]

    return all_chunks


def load_and_chunk_documents(
    data_dir: str,
    max_words: int = 400,
    min_words: int = 80,
) -> list[dict]:
    """Load documents and apply section-aware chunking.

    Returns list of chunk dicts ready for embedding + indexing.
    No document content is logged.
    """
    data_path = Path(data_dir)
    if not data_path.exists():
        logger.error(f"Directory not found: {data_dir}")
        return []

    supported = {".pdf", ".docx", ".txt", ".md"}
    all_chunks = []
    loaded_files = 0

    for file_path in sorted(data_path.rglob("*")):
        if file_path.suffix.lower() not in supported:
            continue
        if not file_path.is_file():
            continue

        ext = file_path.suffix.lower()
        rel_path = file_path.relative_to(data_path)
        doc_id = _file_hash(str(file_path))
        title = file_path.stem.replace("_", " ").replace("-", " ").title()

        # Load text
        pages_text = _load_file(str(file_path), ext)
        if not pages_text:
            continue

        loaded_files += 1

        for page_num, page_content in enumerate(pages_text, 1):
            chunks = section_aware_chunk(page_content, max_words, min_words)
            for i, chunk_data in enumerate(chunks):
                all_chunks.append({
                    "id": str(uuid.uuid4()),
                    "document_id": doc_id,
                    "chunk_index": i,
                    "content": chunk_data["content"],
                    "title": title,
                    "document_type": "crime_case",
                    "page_number": page_num,
                    "source_category": "crime_case_demo",
                    "file_path": str(rel_path),
                    "section_heading": chunk_data.get("section_heading", ""),
                    "metadata": {
                        "source_category": "crime_case_demo",
                        "file_path": str(rel_path),
                        "section_heading": chunk_data.get("section_heading", ""),
                    },
                })

    logger.info(f"Loaded {loaded_files} documents, created {len(all_chunks)} chunks")
    return all_chunks


def _load_file(file_path: str, ext: str) -> list[str]:
    """Load file and return list of page texts."""
    if ext == ".pdf":
        return _load_pdf(file_path)
    elif ext == ".docx":
        return _load_docx(file_path)
    elif ext in (".txt", ".md"):
        return _load_text(file_path)
    return []


def _load_pdf(file_path: str) -> list[str]:
    try:
        import pymupdf
        doc = pymupdf.open(file_path)
        pages = []
        for page_num in range(len(doc)):
            text = doc[page_num].get_text()
            if text.strip():
                pages.append(text.strip())
        doc.close()
        return pages
    except Exception as e:
        logger.warning(f"Failed to load PDF {file_path}: {e}")
        return []


def _load_docx(file_path: str) -> list[str]:
    try:
        from docx import Document
        doc = Document(file_path)
        full_text = "\n\n".join(p.text for p in doc.paragraphs if p.text.strip())
        return [full_text] if full_text.strip() else []
    except Exception as e:
        logger.warning(f"Failed to load DOCX {file_path}: {e}")
        return []


def _load_text(file_path: str) -> list[str]:
    try:
        content = Path(file_path).read_text(encoding="utf-8", errors="replace")
        return [content] if content.strip() else []
    except Exception as e:
        logger.warning(f"Failed to load text {file_path}: {e}")
        return []
