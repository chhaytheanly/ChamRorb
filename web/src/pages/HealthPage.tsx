import { useMemo, useEffect, useRef, useState } from "react";
import { useTranslation } from "react-i18next";
import {
  Activity,
  Camera,
  Cpu,
  Radio,
  Timer,
  Wifi,
  WifiOff,
} from "lucide-react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { format } from "date-fns";

import { PageHeader } from "@/components/common/PageHeader";
import { StatusBadge } from "@/components/common/StatusBadge";
import { MetricCard } from "@/components/common/MetricCard";
import { useWebSocket } from "@/providers/WebSocketProvider";
import type { WsHealthEvent } from "@/types";

const MAX_HISTORY = 60;

interface HealthSample {
  time: string;
  fps: number;
  camera: boolean;
}

function HealthIndicatorCard({
  label,
  status,
  value,
  sub,
  icon,
}: {
  label: string;
  status: "online" | "offline" | "warning";
  value: string;
  sub?: string;
  icon: React.ReactNode;
}) {
  return (
    <div className="rounded-xl border bg-card p-4 shadow-sm flex items-start gap-3">
      <div
        className={[
          "mt-0.5 rounded-lg p-2 shrink-0",
          status === "online"
            ? "bg-emerald-50 dark:bg-emerald-950/40 text-emerald-600 dark:text-emerald-400"
            : status === "warning"
            ? "bg-amber-50 dark:bg-amber-950/40 text-amber-600 dark:text-amber-400"
            : "bg-red-50 dark:bg-red-950/40 text-red-500",
        ].join(" ")}
      >
        {icon}
      </div>
      <div className="min-w-0 flex-1">
        <div className="flex items-center justify-between gap-2">
          <span className="text-xs font-medium text-muted-foreground uppercase tracking-widest">
            {label}
          </span>
          <StatusBadge
            status={status}
            label={value}
            pulse={status === "online"}
            className="text-xs"
          />
        </div>
        {sub && (
          <div className="text-xs text-muted-foreground mt-1">{sub}</div>
        )}
      </div>
    </div>
  );
}

export default function HealthPage() {
  const { t } = useTranslation();
  const { connected, lastHealth, subscribe } = useWebSocket();

  const historyRef = useRef<HealthSample[]>([]);
  const [history, setHistory] = useState<HealthSample[]>([]);

  useEffect(() => {
    return subscribe((e) => {
      if (e.type !== "health") return;
      const h = e as WsHealthEvent;
      const sample: HealthSample = {
        time: format(new Date(), "HH:mm:ss"),
        fps: h.fps,
        camera: h.camera,
      };
      historyRef.current = [
        ...historyRef.current.slice(-(MAX_HISTORY - 1)),
        sample,
      ];
      setHistory([...historyRef.current]);
    });
  }, [subscribe]);

  const fps = lastHealth?.fps ?? 0;
  const cameraOk = lastHealth?.camera === true;
  const fpsStatus: "online" | "warning" | "offline" = fps >= 30
    ? "online"
    : fps >= 10
    ? "warning"
    : "offline";

  const avgFps = useMemo(() => {
    if (history.length === 0) return 0;
    return history.reduce((a, b) => a + b.fps, 0) / history.length;
  }, [history]);

  const minFps = useMemo(
    () => (history.length > 0 ? Math.min(...history.map((h) => h.fps)) : 0),
    [history]
  );
  const maxFps = useMemo(
    () => (history.length > 0 ? Math.max(...history.map((h) => h.fps)) : 0),
    [history]
  );

  return (
    <div className="p-6 space-y-6 max-w-7xl mx-auto">
      <PageHeader
        title={t('health.title')}
        description={t('health.description')}
      />

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
        <HealthIndicatorCard
          label={t('health.webSocket')}
          status={connected ? "online" : "offline"}
          value={connected ? t('health.connected') : t('health.disconnected')}
          sub={connected ? t('health.realTimeDataStreamActive') : t('health.attemptingToReconnect')}
          icon={connected ? <Wifi className="h-4 w-4" /> : <WifiOff className="h-4 w-4" />}
        />
        <HealthIndicatorCard
          label={t('health.camera')}
          status={lastHealth ? (cameraOk ? "online" : "offline") : "warning"}
          value={
            lastHealth
              ? cameraOk
                ? t('health.connected')
                : t('health.disconnected')
              : t('health.unknown')
          }
          sub={
            lastHealth
              ? cameraOk
                ? t('health.intelRealSenseStreamOK')
                : t('health.cameraFeedLost')
              : t('health.noHealthDataReceivedYet')
          }
          icon={<Camera className="h-4 w-4" />}
        />
        <HealthIndicatorCard
          label={t('health.frameRate')}
          status={fpsStatus}
          value={fps > 0 ? `${fps.toFixed(1)} ${t('health.fps')}` : t('health.noData')}
          sub={
            fps > 0
              ? fps >= 30
                ? t('health.optimalPerformance')
                : fps >= 10
                ? t('health.degradedCheckGPU')
                : t('health.criticalSystemUnderStress')
              : t('health.visionEngineNotBroadcasting')
          }
          icon={<Timer className="h-4 w-4" />}
        />
        <HealthIndicatorCard
          label={t('health.inference')}
          status={fps > 0 ? "online" : "offline"}
          value={fps > 0 ? t('health.running') : t('health.idle')}
          sub={fps > 0 ? t('health.yoloByteTrackActive') : t('health.visionPipelineIdle')}
          icon={<Cpu className="h-4 w-4" />}
        />
      </div>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          label={t('health.currentFps')}
          value={
            fps > 0 ? (
              <span>
                {fps.toFixed(1)}
                <span className="text-sm font-normal text-muted-foreground ml-1">{t('health.fps')}</span>
              </span>
            ) : "—"
          }
          icon={<Activity className="h-4 w-4" />}
          sub={fps > 0 ? (fps >= 30 ? t('health.targetMet') : t('health.belowTarget')) : t('health.noData')}
        />
        <MetricCard
          label={t('health.averageFps')}
          value={
            avgFps > 0 ? (
              <span>
                {avgFps.toFixed(1)}
                <span className="text-sm font-normal text-muted-foreground ml-1">{t('health.fps')}</span>
              </span>
            ) : "—"
          }
          icon={<Activity className="h-4 w-4" />}
          sub={t('health.lastSamples', { n: history.length })}
        />
        <MetricCard
          label={t('health.minFps')}
          value={minFps > 0 ? `${minFps.toFixed(1)}` : "—"}
          icon={<Activity className="h-4 w-4" />}
          sub={t('health.sessionMinimum')}
        />
        <MetricCard
          label={t('health.maxFps')}
          value={maxFps > 0 ? `${maxFps.toFixed(1)}` : "—"}
          icon={<Activity className="h-4 w-4" />}
          sub={t('health.sessionMaximum')}
        />
      </div>

      <div className="rounded-xl border bg-card p-5 shadow-sm">
        <div className="mb-4 flex items-center justify-between">
          <div>
            <h3 className="font-semibold text-sm">{t('health.fpsTimeline')}</h3>
            <p className="text-xs text-muted-foreground mt-0.5">
              {t('health.fpsTimelineDescription', { n: MAX_HISTORY })}
            </p>
          </div>
          <div className="flex items-center gap-3 text-xs text-muted-foreground">
            <div className="flex items-center gap-1">
              <div className="h-2 w-2 rounded-full bg-emerald-500" />
              {t('health.good')}
            </div>
            <div className="flex items-center gap-1">
              <div className="h-2 w-2 rounded-full bg-amber-500" />
              {t('health.degraded')}
            </div>
          </div>
        </div>

        {history.length > 1 ? (
          <ResponsiveContainer width="100%" height={220}>
            <AreaChart
              data={history}
              margin={{ top: 4, right: 8, left: -20, bottom: 0 }}
            >
              <defs>
                <linearGradient id="fpsGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#10b981" stopOpacity={0.2} />
                  <stop offset="95%" stopColor="#10b981" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid
                strokeDasharray="3 3"
                stroke="hsl(var(--border))"
                vertical={false}
              />
              <XAxis
                dataKey="time"
                tick={{ fontSize: 10, fill: "hsl(var(--muted-foreground))" }}
                tickLine={false}
                axisLine={false}
                interval={Math.floor(history.length / 5)}
              />
              <YAxis
                tick={{ fontSize: 10, fill: "hsl(var(--muted-foreground))" }}
                tickLine={false}
                axisLine={false}
                domain={[0, "auto"]}
              />
              <Tooltip
                contentStyle={{
                  background: "hsl(var(--card))",
                  border: "1px solid hsl(var(--border))",
                  borderRadius: "8px",
                  fontSize: "12px",
                }}
                formatter={(v: unknown) => [`${(v as number).toFixed(1)} ${t('health.fps')}`, "FPS"]}
              />
              <Area
                type="monotone"
                dataKey="fps"
                stroke="#10b981"
                strokeWidth={2}
                fill="url(#fpsGrad)"
                dot={false}
              />
            </AreaChart>
          </ResponsiveContainer>
        ) : (
          <div className="h-[220px] flex items-center justify-center">
            <div className="text-center space-y-2">
              <Radio className="h-8 w-8 text-muted-foreground/30 mx-auto" />
              <p className="text-sm text-muted-foreground">
                {t('health.waitingForHealthData')}
              </p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
