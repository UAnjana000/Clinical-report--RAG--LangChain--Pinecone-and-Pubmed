"""Strict JSON schemas for LLM nodes. llama3.1:8b is weak at structured output,
so every LLM response is validated against one of these and retried on failure.
"""

from pydantic import BaseModel, Field


class PhrasedQuestions(BaseModel):
    questions: list[str] = Field(default_factory=list)


class ConditionRationale(BaseModel):
    rationale: str


class ReportNarrative(BaseModel):
    summary: str
