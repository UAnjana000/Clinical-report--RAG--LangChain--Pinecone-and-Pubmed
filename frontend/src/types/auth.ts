export interface LoginRequest {
  email: string;
  password: string;
}

export interface TokenPair {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface RefreshRequest {
  refresh_token: string;
}

export interface RegisterRequest {
  name: string;
  email: string;
  password: string;
  age?: number | null;
  gender?: string | null;
  height?: number | null;
  weight?: number | null;
  city?: string | null;
  state?: string | null;
}

export interface MessageResponse {
  message: string;
}

export interface ForgotPasswordRequest {
  email: string;
}

export interface ResetPasswordRequest {
  token: string;
  new_password: string;
}
