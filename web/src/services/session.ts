import type { Session, SessionDetail, StartSessionBody, StopSessionBody } from "@/types";

const BASE = import.meta.env.VITE_API_URL ?? "http://localhost:3000/session";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ error: res.statusText }));
    throw new Error((err as { error?: string }).error ?? "Request failed");
  }
  return res.json() as Promise<T>;
}

export const sessionApi = {
  list: () => request<Session[]>("/"),

  get: (id: string) => request<SessionDetail>(`/${id}`),

  start: (body: StartSessionBody) =>
    request<Session>("/start", {
      method: "POST",
      body: JSON.stringify(body),
    }),

  stop: (body: StopSessionBody) =>
    request<Session>("/stop", {
      method: "POST",
      body: JSON.stringify(body),
    }),

  delete: (id: string) =>
    request<{ success: boolean }>(`/${id}`, { method: "DELETE" }),
};
