from typing import Any
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
_MODEL: SentenceTransformer | None = None


def get_embedding_model() -> SentenceTransformer:
    """
    Lazily loads and caches the all-MiniLM-L6-v2 SentenceTransformer model.
    """
    global _MODEL
    if _MODEL is None:
        _MODEL = SentenceTransformer(MODEL_NAME)
    return _MODEL


def embed_texts(texts: list[str], normalize: bool = True) -> list[list[float]]:
    """
    Encodes a list of strings into 384-dimensional dense vectors.
    """
    if not texts:
        return []

    model = get_embedding_model()
    vectors = model.encode(texts, normalize_embeddings=normalize, show_progress_bar=False)
    return [vec.tolist() for vec in vectors]


def embed_claim_and_chunks(
    claim: str,
    chunks: list[dict[str, Any]],
    normalize: bool = True,
) -> dict[str, Any]:
    """
    Generates 384-d embeddings for the claim and all chunk dictionaries.
    Attaches an 'embedding' list (length 384) to each chunk copy.
    """
    cleaned_claim = (claim or "").strip()
    if not cleaned_claim:
        raise ValueError("Claim text cannot be empty for embedding.")

    claim_vector = embed_texts([cleaned_claim], normalize=normalize)[0]

    chunk_texts = [c.get("text", "") for c in chunks]
    chunk_vectors = embed_texts(chunk_texts, normalize=normalize) if chunk_texts else []

    embedded_chunks: list[dict[str, Any]] = []
    for chunk, vector in zip(chunks, chunk_vectors):
        item = dict(chunk)
        item["embedding"] = vector
        item["embedding_dim"] = len(vector)
        embedded_chunks.append(item)

    return {
        "model": MODEL_NAME,
        "embedding_dim": len(claim_vector),
        "claim": cleaned_claim,
        "claim_embedding": claim_vector,
        "chunks": embedded_chunks,
    }