const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface User {
  id: string;
  email: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface ErrorResponse {
  detail: string;
}

export function getToken(): string | undefined {
  if (typeof document === 'undefined') return undefined;
  return document.cookie
    .split('; ')
    .find((row) => row.startsWith('access_token='))
    ?.split('=')[1];
}

export function setToken(token: string): void {
  if (typeof document === 'undefined') return;
  document.cookie = `access_token=${token}; path=/; max-age=${60 * 60 * 24 * 7}`;
}

export function clearToken(): void {
  if (typeof document === 'undefined') return;
  document.cookie = 'access_token=; path=/; max-age=0';
}

export async function signup(email: string, password: string): Promise<AuthResponse> {
  const response = await fetch(`${API_URL}/api/auth/signup`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password }),
  });

  if (!response.ok) {
    const error: ErrorResponse = await response.json();
    throw new Error(error.detail || 'Signup failed');
  }

  const data: AuthResponse = await response.json();
  setToken(data.access_token);
  return data;
}

export async function signin(email: string, password: string): Promise<AuthResponse> {
  const response = await fetch(`${API_URL}/api/auth/signin`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password }),
  });

  if (!response.ok) {
    const error: ErrorResponse = await response.json();
    throw new Error(error.detail || 'Signin failed');
  }

  const data: AuthResponse = await response.json();
  setToken(data.access_token);
  return data;
}

export async function getCurrentUser(): Promise<User | null> {
  const token = getToken();
  if (!token) return null;

  const response = await fetch(`${API_URL}/api/auth/me`, {
    headers: { 'Authorization': `Bearer ${token}` },
  });

  if (!response.ok) {
    clearToken();
    return null;
  }

  const data = await response.json();
  return data.user;
}

export async function signout(): Promise<void> {
  const token = getToken();
  if (token) {
    await fetch(`${API_URL}/api/auth/signout`, {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${token}` },
    });
  }
  clearToken();
}
