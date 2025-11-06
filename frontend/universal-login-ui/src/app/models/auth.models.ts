export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  name: string;
  email: string;
  password: string;
}

export interface GoogleLoginRequest {
  token: string;
}

export interface TokenResponse {
  accessToken: string;
  refreshToken: string;
  expiresIn: number;
}

export interface App {
  id: number;
  key: string;
  name: string;
}

export interface UserProfile {
  id: number;
  name: string;
  email: string;
  roles: string[];
  apps: App[];
}

export interface MessageResponse {
  message: string;
}
