"""The 11 analysis nodes.

Node order (derived from the build prompt's own sequence; the original architecture
doc enumerating the nodes was not provided):

  1. load_patient_data      (deterministic)
  2. detect_abnormalities   (deterministic — rule-based engine)
  3. generate_questionnaire (LLM phrasing only; branches chosen deterministically)
  4. retrieve_evidence      (RAG: embed -> Pinecone)
  5. match_diseases         (deterministic marker/symptom match + evidence weighting)
  6. rank_conditions        (deterministic probabilities; LLM writes rationale only)
  7. recommend_tests        (deterministic)
  8. compute_cost           (deterministic)
  9. analyze_burden         (deterministic weighted formula)
 10. analyze_trends         (deterministic)
 11. generate_report        (LLM narrative, validated JSON)

Deterministic nodes never call an LLM. LLM nodes degrade gracefully to templated
text if Ollama is unreachable, so the pipeline always completes.
"""

import logging
from dataclasses import asdict

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.errors import AIServiceError
from app.ai.graph.schemas import ConditionRationale, PhrasedQuestions, ReportNarrative
from app.ai.graph.state import AnalysisState
from app.ai.logic import abnormality, burden, cost, questionnaire, ranking, trend
from app.ai.ollama_client import OllamaClient
from app.ai.rag.retriever import format_citations, retrieve
from app.models.report import Report
from app.models.user import User

logger = logging.getLogger(__name__)

_MAX_RANKED_RATIONALE = 3


class AnalysisNodes:
    """Bundles the node implementations with their DB session and LLM client."""

    def __init__(self, db: Session, ollama: OllamaClient) -> None:
        self.db = db
        self.ollama = ollama

    # ------------------------------------------------------------------ helpers
    @staticmethod
    def _warn(state: AnalysisState, message: str) -> list[str]:
        logger.warning(message)
        return [*state.get("warnings", []), message]

    # --------------------------------------------------------------------- nodes
    def load_patient_data(self, state: AnalysisState) -> AnalysisState:
        user = self.db.get(User, state["patient_id"])
        report = self.db.get(Report, state["report_id"])
        warnings = state.get("warnings", [])
        if user is None:
            warnings = self._warn(state, f"User {state['patient_id']} not found")
        if report is None:
            warnings = self._warn(state, f"Report {state['report_id']} not found")
        return {"gender": user.gender if user else None, "warnings": warnings}

    def detect_abnormalities(self, state: AnalysisState) -> AnalysisState:
        findings = abnormality.evaluate_report(self.db, state["report_id"], state.get("gender"))
        self.db.commit()  # persist recomputed statuses/bounds
        abnormal = abnormality.abnormal_findings(findings)
        return {
            "findings": [asdict(f) for f in findings],
            "abnormal": [asdict(f) for f in abnormal],
        }

    def generate_questionnaire(self, state: AnalysisState) -> AnalysisState:
        findings = [abnormality.Finding(**f) for f in state.get("findings", [])]
        branches = questionnaire.generate_questionnaire(findings)

        out: list[dict] = []
        for branch in branches:
            phrased = self._rephrase(branch.finding, branch.questions)
            out.append({"finding": branch.finding, "questions": phrased})
        return {"questionnaire": out}

    def _rephrase(self, finding: str, questions: list[str]) -> list[str]:
        """LLM may only rephrase wording. On any failure, keep the originals."""
        system = (
            "You rephrase clinical intake questions to be clearer and more empathetic. "
            "Keep the same meaning and the SAME number of questions. "
            'Respond as JSON: {"questions": ["...", ...]}'
        )
        prompt = f"Finding: {finding}\nQuestions: {questions}"
        try:
            result = self.ollama.chat_json(prompt, PhrasedQuestions, system=system, temperature=0.1)
        except AIServiceError as exc:
            logger.warning("Questionnaire rephrase fell back to templates: %s", exc)
            return questions
        if len(result.questions) != len(questions):
            return questions  # never let the LLM add/drop questions
        return result.questions

    def retrieve_evidence(self, state: AnalysisState) -> AnalysisState:
        abnormal = state.get("abnormal", [])
        if not abnormal:
            return {"evidence_chunks": [], "citations": []}
        query = "Clinical significance of: " + ", ".join(
            f"{f['analyte']} {f['status']}" for f in abnormal
        )
        chunks = retrieve(query, top_k=5)
        chunk_dicts = [asdict(c) for c in chunks]
        return {"evidence_chunks": chunk_dicts, "citations": format_citations(chunks)}

    def match_diseases(self, state: AnalysisState) -> AnalysisState:
        # Aggregate RAG evidence per disease (normalized 0-1) — deterministic.
        evidence: dict[str, float] = {}
        for chunk in state.get("evidence_chunks", []):
            disease = chunk.get("disease")
            if disease:
                evidence[disease] = evidence.get(disease, 0.0) + max(0.0, chunk.get("score", 0.0))
        if evidence:
            peak = max(evidence.values())
            if peak > 0:
                evidence = {k: v / peak for k, v in evidence.items()}

        findings = [abnormality.Finding(**f) for f in state.get("findings", [])]
        scored = ranking.rank_diseases(self.db, findings, evidence_by_disease=evidence)
        return {"evidence_by_disease": evidence, "ranked": [asdict(s) for s in scored]}

    def rank_conditions(self, state: AnalysisState) -> AnalysisState:
        ranked = state.get("ranked", [])
        for entry in ranked[:_MAX_RANKED_RATIONALE]:
            entry["rationale"] = self._rationale(entry)
        for entry in ranked[_MAX_RANKED_RATIONALE:]:
            entry["rationale"] = self._template_rationale(entry)
        return {"ranked": ranked}

    def _template_rationale(self, entry: dict) -> str:
        markers = ", ".join(entry.get("matched_markers", [])) or "matching markers"
        return (
            f"Ranked at probability {entry['probability']} based on {markers} "
            f"and supporting evidence (deterministic score)."
        )

    def _rationale(self, entry: dict) -> str:
        """LLM authors prose only; the probability number is fixed by Python."""
        system = (
            "You are a clinical decision-support assistant. Given a condition and its "
            "deterministic match details, write a one-sentence rationale. Do NOT invent "
            "or change any numbers. Respond as JSON: {\"rationale\": \"...\"}"
        )
        prompt = (
            f"Condition: {entry['name']}\n"
            f"Probability (fixed): {entry['probability']}\n"
            f"Matched markers: {entry.get('matched_markers', [])}\n"
            f"Marker match: {entry['marker_match']}, evidence: {entry['evidence']}"
        )
        try:
            result = self.ollama.chat_json(prompt, ConditionRationale, system=system, temperature=0.1)
            return result.rationale
        except AIServiceError as exc:
            logger.warning("Rationale fell back to template for %s: %s", entry["name"], exc)
            return self._template_rationale(entry)

    def recommend_tests(self, state: AnalysisState) -> AnalysisState:
        # Gather tests from the top-ranked conditions, tracking which condition motivates each.
        reasons: dict[str, list[str]] = {}
        for entry in state.get("ranked", [])[:_MAX_RANKED_RATIONALE]:
            for test in entry.get("recommended_tests", []):
                reasons.setdefault(test, []).append(entry["name"])

        requested = list(reasons.keys())
        breakdown = cost.price_tests(self.db, requested)
        # price_tests preserves order of unique inputs, so zip back to the requested names.
        priced = dict(zip(requested, breakdown.items))

        recommended: list[dict] = []
        for test, motivating in reasons.items():
            item = priced.get(test)
            recommended.append(
                {
                    "test": test,
                    "reason": "Supports: " + ", ".join(motivating),
                    "cost_inr": item.cost_inr if item else None,
                    "turnaround": item.turnaround if item else None,
                    "matched": bool(item and item.matched),
                }
            )
        return {"recommended_tests": recommended}

    def compute_cost(self, state: AnalysisState) -> AnalysisState:
        tests = [r["test"] for r in state.get("recommended_tests", [])]
        breakdown = cost.price_tests(self.db, tests)
        return {
            "cost": {
                "total_cost_inr": breakdown.total_cost_inr,
                "test_count": breakdown.test_count,
                "items": [asdict(i) for i in breakdown.items],
            }
        }

    def analyze_burden(self, state: AnalysisState) -> AnalysisState:
        cost_data = state.get("cost", {})
        turnarounds = [r.get("turnaround") for r in state.get("recommended_tests", [])]
        result = burden.compute_burden(
            total_cost_inr=cost_data.get("total_cost_inr", 0.0),
            turnarounds=turnarounds,
            test_count=cost_data.get("test_count", 0),
        )
        return {"burden": asdict(result)}

    def analyze_trends(self, state: AnalysisState) -> AnalysisState:
        analytes = sorted({f["analyte"] for f in state.get("abnormal", [])})
        results = trend.analyze_trends(self.db, state["patient_id"], analytes)
        return {"trends": [asdict(r) for r in results]}

    def generate_report(self, state: AnalysisState) -> AnalysisState:
        conditions = state.get("ranked", [])
        burden_data = state.get("burden", {})
        top = ", ".join(
            f"{c['name']} ({c['probability']})" for c in conditions[:_MAX_RANKED_RATIONALE]
        ) or "no strong matches"

        system = (
            "You write a brief, cautious clinical decision-support summary. State that this "
            "is not a diagnosis. Do not invent numbers. Respond as JSON: {\"summary\": \"...\"}"
        )
        prompt = (
            f"Top candidate conditions: {top}\n"
            f"Burden: {burden_data.get('classification')} (score {burden_data.get('score')})\n"
            f"Abnormal findings: {[f['analyte'] + ' ' + f['status'] for f in state.get('abnormal', [])]}"
        )
        try:
            result = self.ollama.chat_json(prompt, ReportNarrative, system=system, temperature=0.2)
            return {"report_text": result.summary}
        except AIServiceError as exc:
            logger.warning("Report narrative fell back to template: %s", exc)
            return {
                "report_text": (
                    f"Decision-support summary: candidate conditions are {top}. "
                    f"Estimated diagnostic burden is {burden_data.get('classification', 'unknown')}. "
                    "This is informational clinical decision support, not a diagnosis."
                )
            }
