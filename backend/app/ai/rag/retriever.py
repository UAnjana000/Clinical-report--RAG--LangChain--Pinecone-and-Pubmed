"""RAG retriever: embed a query, search Pinecone top-k, return chunks + citations.

Degrades gracefully: if Ollama or Pinecone are unavailable, returns empty results
so the deterministic pipeline can still complete.
"""

import logging
from dataclasses import dataclass

from app.ai.errors import AIServiceError
from app.ai.ollama_client import get_ollama_client
from app.ai.pinecone_service import NAMESPACES, get_pinecone_service
from app.config import get_settings

logger = logging.getLogger(__name__)


@dataclass
class RetrievedChunk:
    text: str
    score: float
    source: str | None
    year: str | None
    pmid: str | None
    disease: str | None
    namespace: str


def _to_chunk(match: dict, namespace: str) -> RetrievedChunk:
    meta = match.get("metadata", {})
    return RetrievedChunk(
        text=meta.get("text", ""),
        score=float(match.get("score", 0.0)),
        source=meta.get("source"),
        year=meta.get("year"),
        pmid=meta.get("pmid"),
        disease=meta.get("disease"),
        namespace=namespace,
    )


def retrieve(query: str, *, top_k: int = 5, namespaces: tuple[str, ...] = NAMESPACES) -> list[RetrievedChunk]:
    """Return ranked chunks across namespaces. Empty list if services are down."""
    if not get_settings().PINECONE_API_KEY:
        return []

    try:
        embedding = get_ollama_client().embed(query)
    except AIServiceError as exc:
        logger.warning("Retrieval skipped, embedding failed: %s", exc)
        return []

    try:
        service = get_pinecone_service()
    except AIServiceError as exc:
        logger.warning("Retrieval skipped, Pinecone unavailable: %s", exc)
        return []

    chunks: list[RetrievedChunk] = []
    for ns in namespaces:
        try:
            matches = service.query(ns, embedding, top_k=top_k)
        except AIServiceError as exc:
            logger.warning("Query failed on namespace '%s': %s", ns, exc)
            continue
        chunks.extend(_to_chunk(m, ns) for m in matches)

    chunks.sort(key=lambda c: c.score, reverse=True)
    return chunks[:top_k]


def format_citations(chunks: list[RetrievedChunk]) -> list[dict]:
    """Compact citation list for API responses."""
    citations: list[dict] = []
    for c in chunks:
        citations.append(
            {
                "source": c.source or c.namespace,
                "year": c.year,
                "pmid": c.pmid,
                "disease": c.disease,
                "score": round(c.score, 4),
            }
        )
    return citations
