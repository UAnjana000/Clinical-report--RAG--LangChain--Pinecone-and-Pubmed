export interface User {
  id: number;
  name: string;
  email: string;
  age: number | null;
  gender: string | null;
  height: number | null;
  weight: number | null;
  city: string | null;
  state: string | null;
  is_active: boolean;
  is_guest: boolean;
  created_at: string;
  updated_at: string;
}

export interface PatientUpdate {
  name?: string | null;
  age?: number | null;
  gender?: string | null;
  height?: number | null;
  weight?: number | null;
  city?: string | null;
  state?: string | null;
}
