import { useTranslation } from "react-i18next";
import { cn } from "@/lib/utils";
import type { SessionStatus } from "@/types";

interface StatusBadgeProps {
  status: SessionStatus | "online" | "offline" | "warning" | boolean;
  label?: string;
  pulse?: boolean;
  className?: string;
}

const config = {
  running: {
    dot: "bg-emerald-500",
    ring: "bg-emerald-400",
    text: "text-emerald-700 dark:text-emerald-400",
    bg: "bg-emerald-50 dark:bg-emerald-950/40",
    border: "border-emerald-200 dark:border-emerald-800",
  },
  stopped: {
    dot: "bg-zinc-400",
    ring: "bg-zinc-300",
    text: "text-zinc-600 dark:text-zinc-400",
    bg: "bg-zinc-50 dark:bg-zinc-900/40",
    border: "border-zinc-200 dark:border-zinc-700",
  },
  online: {
    dot: "bg-emerald-500",
    ring: "bg-emerald-400",
    text: "text-emerald-700 dark:text-emerald-400",
    bg: "bg-emerald-50 dark:bg-emerald-950/40",
    border: "border-emerald-200 dark:border-emerald-800",
  },
  offline: {
    dot: "bg-red-500",
    ring: "bg-red-400",
    text: "text-red-700 dark:text-red-400",
    bg: "bg-red-50 dark:bg-red-950/40",
    border: "border-red-200 dark:border-red-800",
  },
  warning: {
    dot: "bg-amber-500",
    ring: "bg-amber-400",
    text: "text-amber-700 dark:text-amber-400",
    bg: "bg-amber-50 dark:bg-amber-950/40",
    border: "border-amber-200 dark:border-amber-800",
  },
} as const;

const statusLabelKeys: Record<string, string> = {
  running: "statusBadge.running",
  stopped: "statusBadge.stopped",
  online: "statusBadge.online",
  offline: "statusBadge.offline",
  warning: "statusBadge.warning",
};

export function StatusBadge({ status, label, pulse = true, className }: StatusBadgeProps) {
  const { t } = useTranslation();
  const key =
    typeof status === "boolean" ? (status ? "online" : "offline") : status;
  const c = config[key as keyof typeof config] ?? config.stopped;
  const translatedLabel = t(statusLabelKeys[key as keyof typeof statusLabelKeys] ?? "statusBadge.stopped");

  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-medium",
        c.bg,
        c.border,
        c.text,
        className
      )}
    >
      <span className="relative flex h-1.5 w-1.5">
        {pulse && (
          <span
            className={cn(
              "animate-ping absolute inline-flex h-full w-full rounded-full opacity-75",
              c.ring
            )}
          />
        )}
        <span className={cn("relative inline-flex rounded-full h-1.5 w-1.5", c.dot)} />
      </span>
      {label ?? translatedLabel}
    </span>
  );
}
