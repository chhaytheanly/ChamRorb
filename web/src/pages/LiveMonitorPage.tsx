import { useState, useMemo, useEffect } from "react";
import { useSearchParams } from "react-router-dom";
import { format } from "date-fns";
import {
  Camera,
  Play,
  Square,
  Timer,
  Wifi,
  WifiOff,
  Zap,
  Box,
} from "lucide-react";

import { PageHeader } from "@/components/common/PageHeader";
import { StatusBadge } from "@/components/common/StatusBadge";
import { SessionDialog } from "@/components/common/SessionDialog";
import { ConfirmDialog } from "@/components/common/ConfirmDialog";
import { Button } from "@/components/ui/button";
import { ScrollArea } from "@/components/ui/scroll-area";
import { useWebSocket } from "@/providers/WebSocketProvider";
import {
  useSessions,
  useStartSession,
  useStopSession,
} from "@/hooks/useSessions";
import { cn } from "@/lib/utils";
import type { WsCountEvent } from "@/types";
import { sessionApi } from "@/services/session";

function CameraFeed({ active }: { active: boolean }) {
  return (
    <div className="relative w-full rounded-xl overflow-hidden bg-zinc-950 border border-zinc-800 aspect-video flex items-center justify-center">
      {active ? (
        <>
          <div className="absolute inset-0 bg-zinc-900 flex items-center justify-center">
            <div className="text-center space-y-3">
              <Camera className="h-12 w-12 text-zinc-600 mx-auto" />
              <p className="text-zinc-500 text-sm">
                Camera stream at{" "}
                <code className="bg-zinc-800 px-1 rounded">
                  http://&lt;device&gt;:8080/stream
                </code>
              </p>
              <p className="text-zinc-600 text-xs">
                Embed MJPEG or WebRTC feed here
              </p>
            </div>
          </div>
          {/* Overlay */}
          <div className="absolute top-3 left-3 flex items-center gap-2">
            <span className="flex h-2 w-2">
              <span className="animate-ping absolute inline-flex h-2 w-2 rounded-full bg-red-400 opacity-75" />
              <span className="relative inline-flex rounded-full h-2 w-2 bg-red-500" />
            </span>
            <span className="text-xs font-medium text-white bg-black/60 px-2 py-0.5 rounded">
              LIVE
            </span>
          </div>
        </>
      ) : (
        <div className="text-center space-y-3">
          <Camera className="h-12 w-12 text-zinc-700 mx-auto" />
          <p className="text-zinc-600 text-sm">No active session</p>
          <p className="text-zinc-700 text-xs">
            Start a session to begin monitoring
          </p>
        </div>
      )}
    </div>
  );
}

function EventRow({ event, index }: { event: WsCountEvent; index: number }) {
  return (
    <div
      className={cn(
        "flex items-center gap-3 px-3 py-2 text-xs border-b border-border/40 last:border-0",
        index === 0 && "bg-emerald-50/50 dark:bg-emerald-950/20"
      )}
    >
      <span className="text-muted-foreground font-mono shrink-0">
        {format(new Date(event.timestamp * 1000), "HH:mm:ss.SSS")}
      </span>
      <span className="font-medium text-emerald-600 dark:text-emerald-400 shrink-0">
        +1
      </span>
      <span className="text-muted-foreground truncate">
        Track #{event.trackId}
      </span>
      {event.x1 != null && (
        <span className="text-muted-foreground/60 font-mono shrink-0">
          ({Math.round(event.x1)},{Math.round(event.y1 ?? 0)})
        </span>
      )}
    </div>
  );
}

export default function LiveMonitorPage() {
  const [params] = useSearchParams();
  const sessionParam = params.get("session");

  const { connected, lastHealth, recentEvents } =
    useWebSocket();
  const { data: sessions } = useSessions();
  const startSession = useStartSession();
  const stopSession = useStopSession();
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [totalCount, setTotalCount] = useState(0);

  const [startOpen, setStartOpen] = useState(false);
  const [stopOpen, setStopOpen] = useState(false);
  const runningSession = useMemo(
    () =>
      sessions?.find(
        (s: any) =>
          s.status === "running" &&
          (sessionParam ? s.id === sessionParam : true)
      ) ?? sessions?.find((s: any) => s.status === "running"),
    [sessions, sessionParam]
  );

  const isActive = !!runningSession;
  const fps = lastHealth?.fps ?? 0;
  const cameraOk = lastHealth?.camera === true;

  useEffect(() => {
    if (runningSession?.id) {
      setSessionId(runningSession.id);
    }
  }, [runningSession]);

  useEffect(() => {
    async function fetchCount() {
      if (!sessionId) return;

      try {
        const result = await sessionApi.get(sessionId);
        setTotalCount(result.totalCount);
      } catch (error) {
        console.error("Failed to get session count:", error);
      }
    }

    fetchCount();
  }, [sessionId]);

  return (
    <div className="p-6 space-y-4 max-w-7xl mx-auto">
      <PageHeader
        title="Live Monitor"
        description="Real-time view of the active counting session"
        actions={
          isActive ? (
            <Button
              variant="destructive"
              size="sm"
              onClick={() => setStopOpen(true)}
            >
              <Square className="h-3.5 w-3.5 mr-1.5" />
              Stop Session
            </Button>
          ) : (
            <Button size="sm" onClick={() => setStartOpen(true)}>
              <Play className="h-3.5 w-3.5 mr-1.5" />
              Start Session
            </Button>
          )
        }
      />

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-4">
        {/* Camera Feed */}
        <div className="xl:col-span-2 space-y-4">
          <CameraFeed active={isActive} />
          <div className="rounded-xl border bg-card shadow-sm overflow-hidden">
            <div className="flex items-center justify-between px-4 py-3 border-b bg-muted/30">
              <div className="flex items-center gap-2">
                <Zap className="h-4 w-4 text-muted-foreground" />
                <span className="text-sm font-medium">Event Stream</span>
              </div>
              <span className="text-xs text-muted-foreground">
                Last {recentEvents.length} events
              </span>
            </div>
            <ScrollArea className="h-52">
              {recentEvents.length === 0 ? (
                <div className="flex items-center justify-center h-52 text-sm text-muted-foreground">
                  Waiting for detection events...
                </div>
              ) : (
                recentEvents.map((e, i) => (
                  <EventRow key={`${e.trackId}-${e.timestamp}`} event={e} index={i} />
                ))
              )}
            </ScrollArea>
          </div>
        </div>

        <div className="space-y-3">
          <div className="rounded-xl border bg-card p-4 shadow-sm space-y-3">
            <div className="flex items-center gap-2">
              <Box className="h-4 w-4 text-muted-foreground" />
              <span className="text-sm font-semibold">Session</span>
              {isActive && <StatusBadge status="running" className="ml-auto" />}
            </div>
            {isActive ? (
              <div>
                <div className="font-semibold">{runningSession?.name}</div>
                <div className="text-sm text-muted-foreground mt-0.5">
                  {runningSession?.operator ?? "No operator"}
                </div>
                <div className="text-xs text-muted-foreground font-mono mt-1 break-all">
                  {runningSession?.id}
                </div>
              </div>
            ) : (
              <p className="text-sm text-muted-foreground">No active session</p>
            )}
          </div>

          <div className="rounded-xl border bg-card p-4 shadow-sm">
            <div className="text-center mb-4">
              <div className="text-6xl font-bold font-mono tracking-tight tabular-nums">
                {totalCount.toLocaleString()}
              </div>
              <div className="text-xs text-muted-foreground mt-1 uppercase tracking-widest">
                Fasteners Counted
              </div>
            </div>
            <div className="grid grid-cols-2 gap-2 text-sm">
              <div className="rounded-lg bg-muted/30 border p-3 text-center">
                <div className="text-lg font-semibold font-mono">
                  {fps > 0 ? fps.toFixed(1) : "—"}
                </div>
                <div className="text-xs text-muted-foreground">fps</div>
              </div>
              <div className="rounded-lg bg-muted/30 border p-3 text-center">
                <div className="text-lg font-semibold font-mono">
                  {recentEvents.length}
                </div>
                <div className="text-xs text-muted-foreground">events</div>
              </div>
            </div>
          </div>

          {/* System Status */}
          <div className="rounded-xl border bg-card p-4 shadow-sm space-y-2.5">
            <span className="text-sm font-semibold">System Status</span>
            <div className="space-y-2 mt-2">
              <StatusRow
                label="WebSocket"
                icon={connected ? <Wifi className="h-3.5 w-3.5" /> : <WifiOff className="h-3.5 w-3.5" />}
                status={connected}
                value={connected ? "Connected" : "Disconnected"}
              />
              <StatusRow
                label="Camera"
                icon={<Camera className="h-3.5 w-3.5" />}
                status={cameraOk}
                value={cameraOk ? "Connected" : lastHealth ? "Disconnected" : "Unknown"}
              />
              <StatusRow
                label="Frame Rate"
                icon={<Timer className="h-3.5 w-3.5" />}
                status={fps >= 25}
                value={fps > 0 ? `${fps.toFixed(1)} fps` : "No data"}
              />
              <StatusRow
                label="Session"
                icon={<Box className="h-3.5 w-3.5" />}
                status={isActive}
                value={isActive ? "Running" : "Idle"}
              />
            </div>
          </div>

          {/* Actions */}
          <div className="rounded-xl border bg-card p-4 shadow-sm space-y-2">
            <span className="text-sm font-semibold">Actions</span>
            <div className="grid grid-cols-2 gap-2 mt-2">
              {!isActive ? (
                <Button
                  className="col-span-2"
                  size="sm"
                  onClick={() => setStartOpen(true)}
                >
                  <Play className="h-3.5 w-3.5 mr-1.5" />
                  Start Session
                </Button>
              ) : (
                <Button
                  variant="destructive"
                  className="col-span-2"
                  size="sm"
                  onClick={() => setStopOpen(true)}
                >
                  <Square className="h-3.5 w-3.5 mr-1.5" />
                  Stop Session
                </Button>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Dialogs */}
      <SessionDialog
        open={startOpen}
        onOpenChange={setStartOpen}
        loading={startSession.isPending}
        onSubmit={(data) => {
          startSession.mutate(
            { name: data.name, operator: data.operator },
            { onSuccess: () => setStartOpen(false) }
          );
        }}
      />

      <ConfirmDialog
        open={stopOpen}
        onOpenChange={setStopOpen}
        title="Stop Session"
        description={`Stop session "${runningSession?.name}"? The count will be saved.`}
        confirmLabel="Stop"
        loading={stopSession.isPending}
        onConfirm={() => {
          if (runningSession) {
            stopSession.mutate(runningSession.id, {
              onSuccess: (session: any) => {
                setTotalCount(session.totalCount);
                setStopOpen(false);
              },
            });
          }
        }}
      />
    </div>
  );
}

function StatusRow({
  label,
  icon,
  status,
  value,
}: {
  label: string;
  icon: React.ReactNode;
  status: boolean;
  value: string;
}) {
  return (
    <div className="flex items-center justify-between text-sm">
      <div className="flex items-center gap-2 text-muted-foreground">
        {icon}
        <span>{label}</span>
      </div>
      <StatusBadge
        status={status}
        label={value}
        pulse={status}
        className="text-xs"
      />
    </div>
  );
}
