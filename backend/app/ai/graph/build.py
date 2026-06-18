"""Compile the analysis graph and expose run_analysis()."""

import logging
from typing import Any

from langgraph.graph import END, START, StateGraph
from sqlalchemy.orm import Session

from app.ai.graph.nodes import AnalysisNodes
from app.ai.graph.state import AnalysisState
from app.ai.ollama_client import get_ollama_client
from app.database.session import SessionLocal
from app.utils.disclaimer import CLINICAL_DISCLAIMER

logger = logging.getLogger(__name__)

# The 11 nodes in execution order; the graph is linear.
_NODE_ORDER = [
    "load_patient_data",
    "detect_abnormalities",
    "generate_questionnaire",
    "retrieve_evidence",
    "match_diseases",
    "rank_conditions",
    "recommend_tests",
    "compute_cost",
    "analyze_burden",
    "analyze_trends",
    "generate_report",
]


def build_graph(db: Session):
    """Build and compile the LangGraph for a given DB session."""
    nodes = AnalysisNodes(db, get_ollama_client())
    graph = StateGraph(AnalysisState)

    for name in _NODE_ORDER:
        graph.add_node(name, getattr(nodes, name))

    graph.add_edge(START, _NODE_ORDER[0])
    for src, dst in zip(_NODE_ORDER, _NODE_ORDER[1:]):
        graph.add_edge(src, dst)
    graph.add_edge(_NODE_ORDER[-1], END)

    return graph.compile()


def run_analysis(patient_id: int, report_id: int) -> dict[str, Any]:
    """Run the full analysis pipeline for one patient + report.

    Returns conditions+confidence+reasoning+citations, recommended tests
    (reason/cost/time), and burden (low/med/high). Always carries the disclaimer.
    """
    db = SessionLocal()
    try:
        app = build_graph(db)
        final: AnalysisState = app.invoke({"patient_id": patient_id, "report_id": report_id})
    finally:
        db.close()

    conditions = [
        {
            "disease_id": c.get("disease_id"),
            "name": c["name"],
            "specialist": c.get("specialist"),
            "confidence": c.get("probability", 0.0),
            "reasoning": c.get("rationale", ""),
            "matched_markers": c.get("matched_markers", []),
        }
        for c in final.get("ranked", [])
    ]

    return {
        "patient_id": patient_id,
        "report_id": report_id,
        "conditions": conditions,
        "citations": final.get("citations", []),
        "questionnaire": final.get("questionnaire", []),
        "recommended_tests": final.get("recommended_tests", []),
        "cost": final.get("cost", {}),
        "burden": final.get("burden", {}),
        "trends": final.get("trends", []),
        "report": final.get("report_text", ""),
        "warnings": final.get("warnings", []),
        "disclaimer": CLINICAL_DISCLAIMER,
    }
