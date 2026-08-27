import type { UUID } from "crypto";

export interface User {
  id: string;
  username: string;
  email: string;
  password: string;
  role:
    | string
    | {
        id: UUID;
        name: string;
      };
}

export interface CreateProductInput {
  sku: string;
  name: string;
  unit?: string;
  minStock?: number;
}

export interface UpdateProductInput {
  sku?: string;
  name?: string;
  unit?: string;
  minStock?: number;
}

export interface RecordMoveInput {
  productId: string;
  type: "IN" | "OUT";
  quantity: number;
  source?: "manual" | "session";
  reason?: string;
  operatorId?: string;
  sessionId?: string;
}
