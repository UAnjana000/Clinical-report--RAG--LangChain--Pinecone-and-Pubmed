from pydantic import BaseModel


class AnalysisRequest(BaseModel):
    report_id: int


class QuestionnaireBranchRead(BaseModel):
    finding: str
    questions: list[str]


class QuestionnaireSubmitItem(BaseModel):
    finding: str
    question: str
    answer: str | None = None


class QuestionnaireSubmitRequest(BaseModel):
    report_id: int
    responses: list[QuestionnaireSubmitItem]
