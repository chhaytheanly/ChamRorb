import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useRef,
  useState,
} from "react";
import type { WsEvent, WsCountEvent, WsHealthEvent } from "@/types";

const WS_URL = "ws://localhost:3000";
const MAX_RECONNECT_DELAY = 10_000;
const RECENT_EVENTS_LIMIT = 50;

interface WsContextValue {
  connected: boolean;
  lastHealth: WsHealthEvent | null;
  liveCount: number;
  liveSessionId: string | null;
  recentEvents: WsCountEvent[];
  lastEventTime: string | null;
  /** Subscribe to every raw WS event */
  subscribe: (cb: (e: WsEvent) => void) => () => void;
}

const WsContext = createContext<WsContextValue | null>(null);

export function WebSocketProvider({ children }: { children: React.ReactNode }) {
  const [connected, setConnected] = useState(false);
  const [lastHealth, setLastHealth] = useState<WsHealthEvent | null>(null);
  const [liveCount, setLiveCount] = useState(0);
  const [liveSessionId, setLiveSessionId] = useState<string | null>(null);
  const [recentEvents, setRecentEvents] = useState<WsCountEvent[]>([]);
  const [lastEventTime, setLastEventTime] = useState<string | null>(null);

  const wsRef = useRef<WebSocket | null>(null);
  const retryDelayRef = useRef(1000);
  const retryTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const listenersRef = useRef<Set<(e: WsEvent) => void>>(new Set());
  const unmountedRef = useRef(false);

  const connect = useCallback(() => {
    if (unmountedRef.current) return;
    const ws = new WebSocket(WS_URL);
    wsRef.current = ws;

    ws.onopen = () => {
      setConnected(true);
      retryDelayRef.current = 1000;
    };

    ws.onmessage = (ev) => {
      let data: WsEvent;
      try {
        data = JSON.parse(ev.data as string) as WsEvent;
      } catch {
        return;
      }

      // Notify all subscribers
      listenersRef.current.forEach((cb) => cb(data));

      if (data.type === "health") {
        setLastHealth(data as WsHealthEvent);
      } else if (data.type === "count") {
        const ce = data as WsCountEvent;
        if (ce.sessionId) setLiveSessionId(ce.sessionId);
        setLiveCount((c) => c + 1);
        setLastEventTime(new Date().toISOString());
        setRecentEvents((prev) =>
          [ce, ...prev].slice(0, RECENT_EVENTS_LIMIT)
        );
      }
    };

    ws.onclose = () => {
      setConnected(false);
      if (!unmountedRef.current) {
        retryTimerRef.current = setTimeout(() => {
          retryDelayRef.current = Math.min(
            retryDelayRef.current * 2,
            MAX_RECONNECT_DELAY
          );
          connect();
        }, retryDelayRef.current);
      }
    };

    ws.onerror = () => {
      ws.close();
    };
  }, []);

  useEffect(() => {
    unmountedRef.current = false;
    connect();
    return () => {
      unmountedRef.current = true;
      if (retryTimerRef.current) clearTimeout(retryTimerRef.current);
      wsRef.current?.close();
    };
  }, [connect]);

  const subscribe = useCallback((cb: (e: WsEvent) => void) => {
    listenersRef.current.add(cb);
    return () => listenersRef.current.delete(cb);
  }, []);

  return (
    <WsContext.Provider
      value={{
        connected,
        lastHealth,
        liveCount,
        liveSessionId,
        recentEvents,
        lastEventTime,
        subscribe,
      }}
    >
      {children}
    </WsContext.Provider>
  );
}

// eslint-disable-next-line react-refresh/only-export-components
export function useWebSocket() {
  const ctx = useContext(WsContext);
  if (!ctx) throw new Error("useWebSocket must be used within WebSocketProvider");
  return ctx;
}
