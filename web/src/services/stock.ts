import type { Product, StockMove, StockMoveBody } from "@/types";

const BASE = `${import.meta.env.VITE_API_BASE_URL || "http://localhost:3000"}/stock`;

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

export interface ProductBody {
  sku: string;
  name: string;
  unit?: string;
  minStock?: number;
}

export interface StockMoveFilters {
  productId?: string;
  type?: string;
}

export const stockApi = {
  listProducts: () => request<Product[]>("/products"),

  createProduct: (body: ProductBody) =>
    request<Product>("/products", { method: "POST", body: JSON.stringify(body) }),

  updateProduct: (id: string, body: Partial<ProductBody>) =>
    request<Product>(`/products/${id}`, { method: "PUT", body: JSON.stringify(body) }),

  deleteProduct: (id: string) =>
    request<{ success: boolean }>(`/products/${id}`, { method: "DELETE" }),

  stockIn: (body: StockMoveBody) =>
    request<StockMove>("/in", { method: "POST", body: JSON.stringify(body) }),

  stockOut: (body: StockMoveBody) =>
    request<StockMove>("/out", { method: "POST", body: JSON.stringify(body) }),

  listMoves: (filters?: StockMoveFilters) => {
    const params = new URLSearchParams();
    if (filters?.productId) params.set("productId", filters.productId);
    if (filters?.type) params.set("type", filters.type);
    const qs = params.toString();
    return request<StockMove[]>(`/moves${qs ? `?${qs}` : ""}`);
  },
};
