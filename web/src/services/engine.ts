const BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:3000";

export type FieldRule = {
  type: "number" | "int" | "string" | "bool" | "object";
  min?: number;
  max?: number;
  enum?: string[];
};

export type EngineSchema = Record<string, Record<string, FieldRule>>;

export type EngineConfig = Record<string, Record<string, any>>;

export type UpdateConfigResponse = {
  section: string;
  config: Record<string, any>;
};

function authHeaders(): HeadersInit {
  const token = localStorage.getItem("pyfarm_auth_token");
  return token
    ? { "Content-Type": "application/json", Authorization: `Bearer ${token}` }
    : { "Content-Type": "application/json" };
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    ...init,
    headers: { ...authHeaders(), ...(init?.headers ?? {}) },
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ error: res.statusText }));
    throw new Error((err as { error?: string }).error ?? `Request failed (${res.status})`);
  }
  return res.json() as Promise<T>;
}

export const engineApi = {
  getConfig: () => request<EngineConfig>("/engine/config"),
  getSchema: () => request<EngineSchema>("/engine/schema"),
  updateConfig: (section: string, patch: Record<string, any>) =>
    request<UpdateConfigResponse>("/engine/config", {
      method: "PUT",
      body: JSON.stringify({ section, patch }),
    }),
  getAvailableModels: () => request<string[]>("/engine/models"),
};
