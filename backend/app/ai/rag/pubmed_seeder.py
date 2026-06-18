"""Seed Pinecone with a small curated corpus.

- PubMed: esearch + efetch a handful of abstracts per condition in the KG,
  chunk, embed with Ollama, upsert to the `pubmed` namespace.
- Knowledge graph: embed each DB disease record into the `diseases` namespace.

Respects NCBI rate limits and uses NCBI_API_KEY when set. Empty namespaces are
skipped gracefully. Run with: python -m app.ai.rag.pubmed_seeder
"""

import logging
import time
import xml.etree.ElementTree as ET

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.ai.errors import AIServiceError, PubMedFetchError
from app.ai.ollama_client import get_ollama_client
from app.ai.pinecone_service import NAMESPACE_DISEASES, NAMESPACE_PUBMED, get_pinecone_service
from app.ai.rag.chunk import chunk_text
from app.config import get_settings
from app.database.session import SessionLocal
from app.models.disease import Disease

logger = logging.getLogger(__name__)

_EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
_HTTP_TIMEOUT = 30.0

# Small curated condition set drawn from the knowledge graph.
CURATED_CONDITIONS = [
    "iron deficiency anemia",
    "hypothyroidism",
    "type 2 diabetes",
    "dyslipidemia",
    "chronic kidney disease",
]
_ABSTRACTS_PER_CONDITION = 2


def _rate_limit_delay() -> float:
    # NCBI allows 3 req/s without a key, 10 req/s with one.
    return 0.12 if get_settings().NCBI_API_KEY else 0.34


def _api_key_params() -> dict[str, str]:
    key = get_settings().NCBI_API_KEY
    return {"api_key": key} if key else {}


def esearch(condition: str, retmax: int) -> list[str]:
    params = {
        "db": "pubmed",
        "term": f"{condition} AND hasabstract[text]",
        "retmax": str(retmax),
        "retmode": "json",
        "sort": "relevance",
        **_api_key_params(),
    }
    try:
        with httpx.Client(timeout=_HTTP_TIMEOUT) as client:
            resp = client.get(f"{_EUTILS}/esearch.fcgi", params=params)
            resp.raise_for_status()
            data = resp.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise PubMedFetchError(f"esearch failed for '{condition}': {exc}") from exc
    return data.get("esearchresult", {}).get("idlist", [])


def efetch(pmids: list[str]) -> list[dict]:
    if not pmids:
        return []
    params = {"db": "pubmed", "id": ",".join(pmids), "retmode": "xml", "rettype": "abstract", **_api_key_params()}
    try:
        with httpx.Client(timeout=_HTTP_TIMEOUT) as client:
            resp = client.get(f"{_EUTILS}/efetch.fcgi", params=params)
            resp.raise_for_status()
            root = ET.fromstring(resp.content)
    except (httpx.HTTPError, ET.ParseError) as exc:
        raise PubMedFetchError(f"efetch failed: {exc}") from exc

    articles: list[dict] = []
    for article in root.findall(".//PubmedArticle"):
        pmid_el = article.find(".//PMID")
        year_el = article.find(".//PubDate/Year")
        abstract_parts = [el.text or "" for el in article.findall(".//AbstractText")]
        abstract = " ".join(p for p in abstract_parts if p).strip()
        if not abstract:
            continue
        articles.append(
            {
                "pmid": pmid_el.text if pmid_el is not None else None,
                "year": year_el.text if year_el is not None else None,
                "abstract": abstract,
            }
        )
    return articles


def seed_pubmed(service, ollama) -> int:
    upserted = 0
    for condition in CURATED_CONDITIONS:
        try:
            pmids = esearch(condition, _ABSTRACTS_PER_CONDITION)
            time.sleep(_rate_limit_delay())
            articles = efetch(pmids)
            time.sleep(_rate_limit_delay())
        except PubMedFetchError as exc:
            logger.warning("Skipping condition '%s': %s", condition, exc)
            continue

        vectors = []
        for art in articles:
            for i, chunk in enumerate(chunk_text(art["abstract"])):
                try:
                    values = ollama.embed(chunk)
                except AIServiceError as exc:
                    logger.warning("Embedding failed, aborting pubmed seed: %s", exc)
                    return upserted
                vectors.append(
                    {
                        "id": f"pubmed-{art['pmid']}-{i}",
                        "values": values,
                        "metadata": {
                            "source": "pubmed",
                            "year": art["year"],
                            "pmid": art["pmid"],
                            "disease": condition,
                            "text": chunk,
                        },
                    }
                )
        if vectors:
            upserted += service.upsert(NAMESPACE_PUBMED, vectors)

    if upserted == 0:
        logger.info("No PubMed abstracts upserted; '%s' namespace left empty.", NAMESPACE_PUBMED)
    return upserted


def _disease_document(disease: Disease) -> str:
    symptoms = ", ".join(s.symptom for s in disease.symptoms)
    markers = ", ".join(f"{m.analyte} {m.direction}" for m in disease.markers)
    tests = ", ".join(disease.recommended_tests or [])
    return (
        f"Disease: {disease.name}. Specialist: {disease.specialist}. "
        f"Description: {disease.description or 'n/a'}. "
        f"Typical symptoms: {symptoms}. Abnormal markers: {markers}. "
        f"Recommended tests: {tests}."
    )


def seed_diseases(db: Session, service, ollama) -> int:
    diseases = db.scalars(
        select(Disease).options(selectinload(Disease.markers), selectinload(Disease.symptoms))
    ).all()
    if not diseases:
        logger.info("No diseases in DB; '%s' namespace left empty.", NAMESPACE_DISEASES)
        return 0

    vectors = []
    for disease in diseases:
        document = _disease_document(disease)
        for i, chunk in enumerate(chunk_text(document)):
            try:
                values = ollama.embed(chunk)
            except AIServiceError as exc:
                logger.warning("Embedding failed, aborting disease seed: %s", exc)
                break
            vectors.append(
                {
                    "id": f"disease-{disease.id}-{i}",
                    "values": values,
                    "metadata": {"source": "knowledge_graph", "disease": disease.name, "text": chunk},
                }
            )
    return service.upsert(NAMESPACE_DISEASES, vectors) if vectors else 0


def run() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    try:
        ollama = get_ollama_client()
        service = get_pinecone_service()
        service.ensure_index()
    except AIServiceError as exc:
        logger.error("RAG seed aborted, service unavailable: %s", exc)
        return

    db = SessionLocal()
    try:
        pubmed_count = seed_pubmed(service, ollama)
        disease_count = seed_diseases(db, service, ollama)
        logger.info("RAG seed complete: %d pubmed vectors, %d disease vectors.", pubmed_count, disease_count)
    finally:
        db.close()


if __name__ == "__main__":
    run()
