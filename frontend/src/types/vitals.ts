export interface Vital {
  id: number;
  user_id: number;
  recorded_at: string;
  height: number | null;
  weight: number | null;
  bmi: number | null;
  bp_systolic: number | null;
  bp_diastolic: number | null;
  heart_rate: number | null;
  temperature: number | null;
  spo2: number | null;
  blood_sugar: number | null;
  respiratory_rate: number | null;
}

export interface VitalCreate {
  height?: number | null;
  weight?: number | null;
  bmi?: number | null;
  bp_systolic?: number | null;
  bp_diastolic?: number | null;
  heart_rate?: number | null;
  temperature?: number | null;
  spo2?: number | null;
  blood_sugar?: number | null;
  respiratory_rate?: number | null;
  recorded_at?: string | null;
}
