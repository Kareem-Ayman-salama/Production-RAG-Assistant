import hashlib
import math

from rag_assistant.ports import EmbeddingModel


class SentenceTransformerEmbeddingModel(EmbeddingModel):
    """Sentence Transformers embedding implementation."""

    def __init__(self, model_name: str) -> None:
        """Initialize the embedding model.

        Args:
            model_name: Hugging Face sentence-transformers model name.
        """
        from sentence_transformers import SentenceTransformer

        self._model = SentenceTransformer(model_name)

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Embed multiple texts.

        Args:
            texts: Input texts.

        Returns:
            Embedding vectors.
        """
        embeddings = self._model.encode(texts, normalize_embeddings=True)
        return embeddings.tolist()

    def embed_query(self, text: str) -> list[float]:
        """Embed one query.

        Args:
            text: Input query.

        Returns:
            Embedding vector.
        """
        return self.embed_texts([text])[0]


class HashingEmbeddingModel(EmbeddingModel):
    """Lightweight multilingual hashing embeddings for local demos."""

    def __init__(self, dimension: int) -> None:
        """Initialize the hashing embedder.

        Args:
            dimension: Output vector dimension.
        """
        self._dimension = dimension

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Embed multiple texts with hashed character n-grams.

        Args:
            texts: Input texts.

        Returns:
            Deterministic normalized vectors.
        """
        return [self._embed(text) for text in texts]

    def embed_query(self, text: str) -> list[float]:
        """Embed one query.

        Args:
            text: Input query.

        Returns:
            Embedding vector.
        """
        return self._embed(text)

    def _embed(self, text: str) -> list[float]:
        normalized = " ".join(text.lower().split())
        vector = [0.0] * self._dimension
        tokens = normalized.split()
        features = tokens + _character_ngrams(normalized, min_n=3, max_n=5)
        for feature in features:
            digest = hashlib.sha256(feature.encode("utf-8")).digest()
            index = int.from_bytes(digest[:4], "big") % self._dimension
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vector[index] += sign

        norm = math.sqrt(sum(value * value for value in vector))
        if norm == 0:
            return vector
        return [value / norm for value in vector]


def _character_ngrams(text: str, min_n: int, max_n: int) -> list[str]:
    compact_text = text.replace(" ", "")
    ngrams: list[str] = []
    for n in range(min_n, max_n + 1):
        if len(compact_text) < n:
            continue
        ngrams.extend(
            compact_text[index : index + n]
            for index in range(len(compact_text) - n + 1)
        )
    return ngrams
