export interface QuestionnaireBranch {
  finding: string;
  questions: string[];
}

export interface QuestionnaireSubmitItem {
  finding: string;
  question: string;
  answer?: string | null;
}

export interface QuestionnaireSubmitRequest {
  report_id: number;
  responses: QuestionnaireSubmitItem[];
}

export interface QuestionnaireResponse {
  id: number;
  user_id: number;
  report_id: number | null;
  finding: string;
  question: string;
  answer: string | null;
  created_at: string;
}
