export type SessionStatus = "running" | "stopped";

export interface Session {
  id: string;
  name: string;
  operator: string | null;
  status: SessionStatus;
  startTime: string;
  endTime: string | null;
  totalCount: number;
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

export interface WsHealthEvent {
  type: "health";
  fps: number;
  camera: boolean;
  gpuTemperature?: number;
  cpuTemperature?: number;
  sessionId?: string;
}

export type WsEvent = WsCountEvent | WsHealthEvent;

export interface StartSessionBody {
  name: string;
  operator?: string;
}

export interface StopSessionBody {
  sessionId: string;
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
