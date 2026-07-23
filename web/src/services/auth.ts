const BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:3000";

export interface LoginResponse {
  token: string;
}

export interface JwtPayload {
  id: string;
  email: string;
  role: string;
  exp?: number;
}

export function decodeJwt(token: string): JwtPayload {
  const payload = token.split(".")[1];
  return JSON.parse(atob(payload));
}

export async function loginApi(
  email: string,
  password: string
): Promise<LoginResponse> {
  const res = await fetch(`${BASE_URL}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });

  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.message || "Login failed");
  }

  return res.json();
}
