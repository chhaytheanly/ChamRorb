import type { jsPDF } from "jspdf";

export type SessionStatus = "running" | "stopped";

export interface ProductSummary {
  id: string;
  sku: string;
  name: string;
}

export interface Session {
  id: string;
  name: string;
  operator: string | null;
  status: SessionStatus;
  startTime: string;
  endTime: string | null;
  totalCount: number;
  productId: string | null;
  product?: ProductSummary | null;
}

export interface SessionDetail extends Session {
  events: CountEvent[];
  health: SystemHealth[];
}

export interface CountEvent {
  id: number;
  sessionId: string;
  trackId: number;
  eventType: string;
  value: number;
  timestamp: string;
  x1: number | null;
  y1: number | null;
  x2: number | null;
  y2: number | null;
}


export interface SystemHealth {
  id: number;
  sessionId: string | null;
  fps: number;
  camera: boolean;
  timestamp: string;
}


export interface WsCountEvent {
  type: "count";
  sessionId: string;
  count: number;
  trackId: number;
  timestamp: number;
  x1?: number;
  y1?: number;
  x2?: number;
  y2?: number;
}

export interface WsStockEvent {
  type: "stock_updated";
  productId?: string;
  moveType?: "IN" | "OUT";
  quantity?: number;
}

export interface WsHealthEvent {
  type: "health";
  fps: number;
  camera: boolean;
  gpuTemperature?: number;
  cpuTemperature?: number;
  sessionId?: string;
}

export type WsEvent = WsCountEvent | WsHealthEvent | WsStockEvent;

export interface StartSessionBody {
  name: string;
  operator?: string;
  productId?: string;
}

export interface StopSessionBody {
  sessionId: string;
}

export interface Product {
  id: string;
  sku: string;
  name: string;
  unit: string;
  minStock: number;
  currentStock: number;
  createdAt: string;
}

export type StockMoveType = "IN" | "OUT";

export type StockMoveSource = "manual" | "session";

export interface StockMove {
  id: string;
  productId: string;
  type: StockMoveType;
  quantity: number;
  source: StockMoveSource;
  reason: string | null;
  operatorId: string | null;
  sessionId: string | null;
  timestamp: string;
  product: ProductSummary & { unit: string };
}

export interface StockMoveBody {
  productId: string;
  quantity: number;
  reason?: string;
}

export interface LiveState {
  connected: boolean;
  activeSessionId: string | null;
  liveCount: number;
  fps: number;
  cameraConnected: boolean;
  lastEventTime: string | null;
  recentEvents: WsCountEvent[];
}

export type RgbColor = [number, number, number];

export interface PdfColumn<T> {
  header: string;
  value: (row: T) => string | number;
  align?: "left" | "center" | "right";
  color?: (row: T) => RgbColor | undefined;
  fontStyle?: "normal" | "bold" | "italic";
}

export interface PdfSummaryItem {
  label: string;
  value: string;
  accent?: boolean;
}

export interface ExportPdfOptions<T> {
  filename?: string;
  title?: string;
  subtitle?: string;
  brandName?: string;
  brandColor?: RgbColor;
  logo?: string;
  logoWidth?: number;
  logoHeight?: number;
  columns: PdfColumn<T>[];
  rows: T[];
  summary?: PdfSummaryItem[];
  footerNote?: string;
  customize?: (doc: jsPDF) => void;
  onSuccess?: (count: number) => void;
  onError?: (err: unknown) => void;
}