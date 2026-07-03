import { useMemo } from "react";
import {
  Activity,
  Box,
  Camera,
  Clock,
  Cpu,
  Radio,
  RefreshCw,
  TrendingUp,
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
import { format, formatDistanceToNow } from "date-fns";
import { MetricCard } from "@/components/common/MetricCard";
import { PageHeader } from "@/components/common/PageHeader";
import { StatusBadge } from "@/components/common/StatusBadge";
import { useWebSocket } from "@/providers/WebSocketProvider";
import { useSessions } from "@/hooks/useSessions";
import { Button } from "@/components/ui/button";
import { useQueryClient } from "@tanstack/react-query";
import { sessionKeys } from "@/hooks/useSessions";

export default function DashboardPage() {
  const { connected, lastHealth, liveCount, lastEventTime, recentEvents, liveSessionId } =
    useWebSocket();
  const { data: sessions, isLoading: sessionsLoading } = useSessions();
  const qc = useQueryClient();

  const runningSession = useMemo(
    () => sessions?.find((s) => s.status === "running"),
    [sessions]
  );

  // Build count-over-time chart data from recent events (last 20)
  const countChartData = useMemo(() => {
    const reversed = [...recentEvents].reverse();
    return reversed.map((e, i) => ({
      time: format(new Date(e.timestamp * 1000), "HH:mm:ss"),
      count: i + 1,
    }));
  }, [recentEvents]);

  // Fake FPS history from lastHealth
  const fpsValue = lastHealth?.fps ?? 0;

  const totalSessions = sessions?.length ?? 0;
  const stoppedSessions = sessions?.filter((s) => s.status === "stopped").length ?? 0;
  const totalFasteners = sessions?.reduce((acc, s) => acc + s.totalCount, 0) ?? 0;

  return (
    <div className="p-6 space-y-6 max-w-7xl mx-auto">
      <PageHeader
        title="Dashboard"
        description="Real-time overview of the fastener counting system"
        actions={
          <Button
            variant="outline"
            size="sm"
            onClick={() =>
              qc.invalidateQueries({ queryKey: sessionKeys.list() })
            }
          >
            <RefreshCw className="h-3.5 w-3.5 mr-1.5" />
            Refresh
          </Button>
        }
      />

      {/* KPI Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
        <MetricCard
          label="Active Session"
          value={
            runningSession ? (
              <span className="text-xl font-semibold truncate block">
                {runningSession.name}
              </span>
            ) : (
              <span className="text-muted-foreground text-base font-normal">
                None
              </span>
            )
          }
          sub={
            runningSession ? (
              <StatusBadge status="running" />
            ) : (
              <StatusBadge status="stopped" label="Idle" pulse={false} />
            )
          }
          icon={<Box className="h-4 w-4" />}
          loading={sessionsLoading}
          className="col-span-2"
        />

        <MetricCard
          label="Live Count"
          value={liveCount.toLocaleString()}
          sub={
            lastEventTime
              ? `Last: ${formatDistanceToNow(new Date(lastEventTime), { addSuffix: true })}`
              : "No events yet"
          }
          icon={<TrendingUp className="h-4 w-4" />}
        />

        <MetricCard
          label="Frame Rate"
          value={
            fpsValue > 0 ? (
              <span>
                {fpsValue.toFixed(1)}
                <span className="text-sm font-normal text-muted-foreground ml-1">
                  fps
                </span>
              </span>
            ) : (
              <span className="text-muted-foreground text-base">—</span>
            )
          }
          sub={fpsValue > 0 ? (fpsValue >= 30 ? "Good" : "Degraded") : "No data"}
          icon={<Cpu className="h-4 w-4" />}
        />

        <MetricCard
          label="Camera"
          value={
            <StatusBadge
              status={lastHealth?.camera === true}
              label={lastHealth?.camera ? "Connected" : "Disconnected"}
              pulse={lastHealth?.camera === true}
            />
          }
          sub={connected ? "Stream active" : "No stream"}
          icon={<Camera className="h-4 w-4" />}
        />

        <MetricCard
          label="WebSocket"
          value={
            <StatusBadge
              status={connected ? "online" : "offline"}
              label={connected ? "Connected" : "Disconnected"}
            />
          }
          sub={connected ? "Real-time updates active" : "Reconnecting..."}
          icon={<Radio className="h-4 w-4" />}
        />
      </div>

      {/* Secondary stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          label="Total Sessions"
          value={totalSessions}
          sub={`${stoppedSessions} completed`}
          icon={<Activity className="h-4 w-4" />}
          loading={sessionsLoading}
        />
        <MetricCard
          label="Total Fasteners"
          value={totalFasteners.toLocaleString()}
          sub="All sessions combined"
          icon={<Box className="h-4 w-4" />}
          loading={sessionsLoading}
        />
        <MetricCard
          label="Running Sessions"
          value={sessions?.filter((s) => s.status === "running").length ?? 0}
          sub="Currently active"
          icon={<Activity className="h-4 w-4" />}
          loading={sessionsLoading}
        />
        <MetricCard
          label="Last Event"
          value={
            lastEventTime ? (
              <span className="text-lg">
                {format(new Date(lastEventTime), "HH:mm:ss")}
              </span>
            ) : (
              <span className="text-muted-foreground text-base">—</span>
            )
          }
          sub={
            lastEventTime
              ? formatDistanceToNow(new Date(lastEventTime), { addSuffix: true })
              : "No events"
          }
          icon={<Clock className="h-4 w-4" />}
        />
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* Count Over Time */}
        <div className="rounded-xl border bg-card p-5 shadow-sm">
          <div className="mb-4">
            <h3 className="font-semibold text-sm">Count Events</h3>
            <p className="text-xs text-muted-foreground mt-0.5">
              Last {recentEvents.length} detection events
            </p>
          </div>
          {countChartData.length > 0 ? (
            <ResponsiveContainer width="100%" height={200}>
              <AreaChart
                data={countChartData}
                margin={{ top: 4, right: 8, left: -20, bottom: 0 }}
              >
                <defs>
                  <linearGradient id="countGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="hsl(var(--primary))" stopOpacity={0.15} />
                    <stop offset="95%" stopColor="hsl(var(--primary))" stopOpacity={0} />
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
                  interval="preserveStartEnd"
                />
                <YAxis
                  tick={{ fontSize: 10, fill: "hsl(var(--muted-foreground))" }}
                  tickLine={false}
                  axisLine={false}
                />
                <Tooltip
                  contentStyle={{
                    background: "hsl(var(--card))",
                    border: "1px solid hsl(var(--border))",
                    borderRadius: "8px",
                    fontSize: "12px",
                  }}
                />
                <Area
                  type="monotone"
                  dataKey="count"
                  stroke="hsl(var(--primary))"
                  strokeWidth={2}
                  fill="url(#countGrad)"
                />
              </AreaChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-[200px] flex items-center justify-center">
              <p className="text-sm text-muted-foreground">
                Waiting for events...
              </p>
            </div>
          )}
        </div>

        {/* Sessions Overview */}
        <div className="rounded-xl border bg-card p-5 shadow-sm">
          <div className="mb-4">
            <h3 className="font-semibold text-sm">Recent Sessions</h3>
            <p className="text-xs text-muted-foreground mt-0.5">
              Latest counting sessions
            </p>
          </div>
          {sessionsLoading ? (
            <div className="space-y-3">
              {[1, 2, 3].map((i) => (
                <div
                  key={i}
                  className="animate-pulse h-12 rounded-lg bg-muted"
                />
              ))}
            </div>
          ) : sessions && sessions.length > 0 ? (
            <div className="space-y-2">
              {sessions.slice(0, 5).map((s) => (
                <div
                  key={s.id}
                  className="flex items-center justify-between rounded-lg border bg-muted/30 px-3 py-2.5 text-sm"
                >
                  <div className="min-w-0 flex-1">
                    <div className="font-medium truncate">{s.name}</div>
                    <div className="text-xs text-muted-foreground">
                      {s.operator ?? "—"} ·{" "}
                      {format(new Date(s.startTime), "MMM d, HH:mm")}
                    </div>
                  </div>
                  <div className="flex items-center gap-3 ml-3 shrink-0">
                    <span className="font-mono font-semibold text-sm">
                      {s.totalCount.toLocaleString()}
                    </span>
                    <StatusBadge status={s.status} pulse={s.status === "running"} />
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="h-[200px] flex items-center justify-center">
              <p className="text-sm text-muted-foreground">No sessions yet</p>
            </div>
          )}
        </div>
      </div>

      {/* Live Session Details */}
      {(runningSession || liveSessionId) && (
        <div className="rounded-xl border bg-card p-5 shadow-sm">
          <div className="flex items-center gap-2 mb-4">
            <span className="relative flex h-2 w-2">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75" />
              <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500" />
            </span>
            <h3 className="font-semibold text-sm">
              Live — {runningSession?.name ?? liveSessionId}
            </h3>
            <span className="text-xs text-muted-foreground ml-auto">
              {liveCount} fasteners counted this session
            </span>
          </div>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-sm">
            <div className="rounded-lg bg-muted/30 border p-3 text-center">
              <div className="text-2xl font-bold font-mono">{liveCount}</div>
              <div className="text-xs text-muted-foreground mt-1">Count</div>
            </div>
            <div className="rounded-lg bg-muted/30 border p-3 text-center">
              <div className="text-2xl font-bold font-mono">
                {fpsValue > 0 ? fpsValue.toFixed(1) : "—"}
              </div>
              <div className="text-xs text-muted-foreground mt-1">FPS</div>
            </div>
            <div className="rounded-lg bg-muted/30 border p-3 text-center">
              <div className="flex justify-center">
                <StatusBadge status={lastHealth?.camera === true} />
              </div>
              <div className="text-xs text-muted-foreground mt-1">Camera</div>
            </div>
            <div className="rounded-lg bg-muted/30 border p-3 text-center">
              <div className="flex justify-center">
                <StatusBadge status={connected ? "online" : "offline"} label={connected ? "Live" : "Offline"} />
              </div>
              <div className="text-xs text-muted-foreground mt-1">Stream</div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
