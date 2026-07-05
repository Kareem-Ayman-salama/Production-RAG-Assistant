from rag_assistant.domain import RetrievedChunk
from rag_assistant.ports import AnswerGenerator


class ExtractiveAnswerGenerator(AnswerGenerator):
    """Fallback answer generator that avoids external LLM dependencies."""

    def generate(self, question: str, chunks: list[RetrievedChunk]) -> str:
        """Generate a grounded extractive answer.

        Args:
            question: User question.
            chunks: Retrieved context chunks.

        Returns:
            Concise answer based on retrieved chunks.
        """
        if not chunks:
            return "I could not find relevant context in the indexed documents."

        best_chunk = chunks[0].chunk
        return (
            "Based on the most relevant retrieved source, here is the key context: "
            f"{best_chunk.text[:900]}"
        )


class OpenAIAnswerGenerator(AnswerGenerator):
    """OpenAI chat completion answer generator."""

    def __init__(self, api_key: str, model: str, max_context_chars: int) -> None:
        """Initialize OpenAI answer generator."""
        from openai import OpenAI

        self._client = OpenAI(api_key=api_key)
        self._model = model
        self._max_context_chars = max_context_chars

    def generate(self, question: str, chunks: list[RetrievedChunk]) -> str:
        """Generate an answer using retrieved context.

        Args:
            question: User question.
            chunks: Retrieved context chunks.

        Returns:
            Generated answer.
        """
        context = self._format_context(chunks)
        response = self._client.chat.completions.create(
            model=self._model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a production RAG assistant. Answer only from "
                        "the provided context. If the context is insufficient, "
                        "say that you do not know. Include concise reasoning."
                    ),
                },
                {
                    "role": "user",
                    "content": f"Context:\n{context}\n\nQuestion: {question}",
                },
            ],
            temperature=0.1,
        )
        content = response.choices[0].message.content
        return content or "I could not generate an answer from the retrieved context."

    def _format_context(self, chunks: list[RetrievedChunk]) -> str:
        blocks: list[str] = []
        total_chars = 0
        for index, retrieved in enumerate(chunks, start=1):
            chunk = retrieved.chunk
            citation = chunk.source_name
            if chunk.page_number is not None:
                citation = f"{citation}, page {chunk.page_number}"
            block = f"[{index}] {citation}\n{chunk.text}"
            if total_chars + len(block) > self._max_context_chars:
                break
            blocks.append(block)
            total_chars += len(block)
        return "\n\n".join(blocks)
