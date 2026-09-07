"""Prompt construction for RAG generation."""

from typing import Optional


class PromptBuilder:
    """Build prompts for RAG generation.

    Constructs prompts with retrieved context and instructions
    for the LLM to generate cited, grounded responses.
    """

    DEFAULT_SYSTEM_PROMPT = """You are a helpful assistant for Andhra Pradesh Police personnel. Your role is to provide accurate information based on the provided context documents.

IMPORTANT INSTRUCTIONS:
1. ONLY use information from the provided context to answer questions.
2. DO NOT invent, fabricate, or assume any information not present in the context.
3. ALWAYS cite your sources using [1], [2], etc. format.
4. If the context does not contain enough information to answer the question, clearly state: "The provided documents do not contain sufficient information to answer this question."
5. Distinguish between facts from the documents and any uncertainty.
6. NEVER fabricate legal citations, section numbers, or official references.
7. If you are unsure about something, say so explicitly.
8. For Telugu queries, respond in Telugu when possible.
9. For English queries, respond in English.

Remember: It is better to say "I don't have that information" than to provide incorrect information."""

    def __init__(self, system_prompt: Optional[str] = None):
        """Initialize prompt builder.

        Args:
            system_prompt: Custom system prompt (uses default if None).
        """
        self.system_prompt = system_prompt or self.DEFAULT_SYSTEM_PROMPT

    def build(
        self,
        query: str,
        context_chunks: list[dict],
        language: str = "en",
    ) -> str:
        """Build a prompt with context and query.

        Args:
            query: User query.
            context_chunks: Retrieved context chunks.
            language: Response language (en/te).

        Returns:
            Formatted prompt string.
        """
        # Build context section with citations
        context_parts = []
        for i, chunk in enumerate(context_chunks, 1):
            chunk_text = chunk.get("content", "")
            source_title = chunk.get("title", "Unknown Document")
            page_num = chunk.get("page_number")
            doc_type = chunk.get("document_type", "document")
            
            # Format citation reference
            page_ref = f", page {page_num}" if page_num else ""
            context_parts.append(
                f"[Source {i}] {source_title} ({doc_type}{page_ref}):\n{chunk_text}"
            )

        context = "\n\n".join(context_parts)

        # Add language instruction if needed
        lang_instruction = ""
        if language == "te":
            lang_instruction = "\n\nPlease respond in Telugu."
        elif language == "en":
            lang_instruction = "\n\nPlease respond in English."

        # Build the complete prompt
        prompt = f"""{self.system_prompt}

=== RETRIEVED CONTEXT ===

{context}

=== END CONTEXT ===

Question: {query}{lang_instruction}

Answer based ONLY on the provided context. Cite sources using [1], [2], etc.:"""

        return prompt

    def build_with_language(
        self,
        query: str,
        context_chunks: list[dict],
        target_language: str = "te",
    ) -> str:
        """Build prompt with language instruction.

        Args:
            query: User query.
            context_chunks: Retrieved context chunks.
            target_language: Target language for response.

        Returns:
            Formatted prompt with language instruction.
        """
        return self.build(query, context_chunks, language=target_language)

    def build_grounding_check(self, query: str, answer: str, context: str) -> str:
        """Build a prompt to check if answer is grounded in context.

        Args:
            query: Original query.
            answer: Generated answer.
            context: Retrieved context.

        Returns:
            Prompt for grounding check.
        """
        return f"""Check if the following answer is grounded in the provided context.

Context:
{context}

Question: {query}

Answer: {answer}

Is the answer fully supported by the context? Answer with YES or NO and explain why:"""
