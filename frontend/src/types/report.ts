export interface Report {
  id: number;
  user_id: number;
  title: string;
  report_type: string | null;
  status: string;
  uploaded_at: string;
}

export interface MedicalValue {
  id: number;
  report_id: number;
  analyte: string;
  value: number;
  unit: string;
  status: string;
  reference_low: number | null;
  reference_high: number | null;
  recorded_at: string;
}

export interface UploadResult {
  report: Report;
  medical_values: MedicalValue[];
  parsed_count: number;
}
