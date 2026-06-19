import { api } from "./client";
import type {
  QuestionnaireBranch,
  QuestionnaireResponse,
  QuestionnaireSubmitRequest,
} from "@/types/questionnaire";

export async function getQuestionnaire(reportId: number): Promise<QuestionnaireBranch[]> {
  const { data } = await api.get<QuestionnaireBranch[]>(`/api/questionnaire/${reportId}`);
  return data;
}

export async function submitQuestionnaire(
  body: QuestionnaireSubmitRequest,
): Promise<QuestionnaireResponse[]> {
  const { data } = await api.post<QuestionnaireResponse[]>("/api/questionnaire", body);
  return data;
}
