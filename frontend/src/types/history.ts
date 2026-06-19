export interface TrendSummary {
  key: string;
  analyte: string;
  direction: string;
  raw_direction: string;
  latest: number | null;
  previous: number | null;
}

export interface TrendPoint {
  value: number;
  unit: string;
  status: string;
  recorded_at: string | null;
}

export interface TrendsResponse {
  summaries: TrendSummary[];
  series: Record<string, TrendPoint[]>;
}
