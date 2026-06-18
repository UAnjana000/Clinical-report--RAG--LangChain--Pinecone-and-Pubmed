"""Pinecone service: serverless index management + upsert/query helpers.

Index: medical-rag, dimension 768, metric cosine.
Namespaces: pubmed, guidelines, diseases, references.
Vector metadata carries: {source, year, pmid, disease}.
"""

import logging
from typing import Any

from app.ai.errors import PineconeUnavailableError
from app.config import get_settings

logger = logging.getLogger(__name__)

NAMESPACE_PUBMED = "pubmed"
NAMESPACE_GUIDELINES = "guidelines"
NAMESPACE_DISEASES = "diseases"
NAMESPACE_REFERENCES = "references"
NAMESPACES = (NAMESPACE_PUBMED, NAMESPACE_GUIDELINES, NAMESPACE_DISEASES, NAMESPACE_REFERENCES)

_METADATA_KEYS = ("source", "year", "pmid", "disease", "text")


class PineconeService:
    def __init__(self) -> None:
        settings = get_settings()
        if not settings.PINECONE_API_KEY:
            raise PineconeUnavailableError("PINECONE_API_KEY is not set")

        try:
            from pinecone import Pinecone, ServerlessSpec
        except ImportError as exc:
            raise PineconeUnavailableError("pinecone package not installed") from exc

        self._index_name = settings.PINECONE_INDEX_NAME
        self._dim = settings.EMBED_DIM
        self._spec = ServerlessSpec(cloud=settings.PINECONE_CLOUD, region=settings.PINECONE_REGION)
        try:
            self._pc = Pinecone(api_key=settings.PINECONE_API_KEY)
        except Exception as exc:  # pinecone raises a variety of error types
            raise PineconeUnavailableError(f"Failed to init Pinecone client: {exc}") from exc
        self._index = None

    def ensure_index(self) -> None:
        """Create the serverless index if it does not already exist."""
        try:
            existing = {idx["name"] for idx in self._pc.list_indexes()}
            if self._index_name not in existing:
                logger.info("Creating Pinecone index '%s' (dim=%d, cosine)", self._index_name, self._dim)
                self._pc.create_index(
                    name=self._index_name,
                    dimension=self._dim,
                    metric="cosine",
                    spec=self._spec,
                )
            self._index = self._pc.Index(self._index_name)
        except PineconeUnavailableError:
            raise
        except Exception as exc:
            raise PineconeUnavailableError(f"Failed to ensure index: {exc}") from exc

    @property
    def index(self):
        if self._index is None:
            self.ensure_index()
        return self._index

    @staticmethod
    def _clean_metadata(metadata: dict[str, Any]) -> dict[str, Any]:
        # Pinecone rejects None values; keep only known keys with concrete values.
        return {k: v for k, v in metadata.items() if k in _METADATA_KEYS and v is not None}

    def upsert(self, namespace: str, vectors: list[dict[str, Any]]) -> int:
        """Upsert vectors. Each vector: {id, values, metadata}. Returns count upserted."""
        if not vectors:
            return 0
        payload = [
            {
                "id": str(v["id"]),
                "values": v["values"],
                "metadata": self._clean_metadata(v.get("metadata", {})),
            }
            for v in vectors
        ]
        try:
            self.index.upsert(vectors=payload, namespace=namespace)
        except Exception as exc:
            raise PineconeUnavailableError(f"Upsert to '{namespace}' failed: {exc}") from exc
        return len(payload)

    def query(self, namespace: str, vector: list[float], top_k: int = 5) -> list[dict[str, Any]]:
        """Query a namespace. Returns list of {id, score, metadata}. Empty if namespace empty."""
        try:
            result = self.index.query(
                vector=vector,
                top_k=top_k,
                namespace=namespace,
                include_metadata=True,
            )
        except Exception as exc:
            raise PineconeUnavailableError(f"Query on '{namespace}' failed: {exc}") from exc

        matches = result.get("matches", []) if isinstance(result, dict) else getattr(result, "matches", [])
        out: list[dict[str, Any]] = []
        for m in matches:
            mid = m["id"] if isinstance(m, dict) else m.id
            score = m["score"] if isinstance(m, dict) else m.score
            meta = (m.get("metadata") if isinstance(m, dict) else m.metadata) or {}
            out.append({"id": mid, "score": score, "metadata": dict(meta)})
        return out


_service: PineconeService | None = None


def get_pinecone_service() -> PineconeService:
    """Return a singleton service. Raises PineconeUnavailableError if not configured."""
    global _service
    if _service is None:
        _service = PineconeService()
    return _service
