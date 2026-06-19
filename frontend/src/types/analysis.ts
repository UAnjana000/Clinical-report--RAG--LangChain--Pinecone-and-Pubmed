import type { QuestionnaireBranch } from "./questionnaire";

export interface Condition {
  disease_id: number | null;
  name: string;
  specialist: string | null;
  confidence: number;
  reasoning: string;
  matched_markers: string[];
}

export interface Citation {
  source: string;
  year?: string | null;
  pmid?: string | null;
  disease?: string | null;
  score?: number;
}

export interface RecommendedTest {
  test: string;
  reason: string;
  cost_inr: number | null;
  turnaround: string | null;
  matched: boolean;
}

export interface CostBreakdown {
  total_cost_inr: number;
  test_count: number;
  items?: Array<{
    test: string;
    cost_inr: number | null;
    turnaround: string | null;
    matched: boolean;
  }>;
}

export interface Burden {
  score: number;
  classification: string;
  total_cost_inr: number;
  total_time_days: number;
  test_count: number;
}

export interface AnalysisRequest {
  report_id: number;
}

export interface AnalysisResult {
  patient_id: number;
  report_id: number;
  conditions: Condition[];
  citations: Citation[];
  questionnaire: QuestionnaireBranch[];
  recommended_tests: RecommendedTest[];
  cost: CostBreakdown;
  burden: Burden;
  trends: Array<{
    analyte: string;
    direction: string;
    latest: number | null;
    previous: number | null;
  }>;
  report: string;
  warnings: string[];
  disclaimer: string;
}
