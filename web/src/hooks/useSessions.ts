import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { sessionApi } from "@/services/session";
import type { StartSessionBody } from "@/types";
import { toast } from "sonner";

export const sessionKeys = {
  all: ["sessions"] as const,
  list: () => [...sessionKeys.all, "list"] as const,
  detail: (id: string) => [...sessionKeys.all, "detail", id] as const,
};

export function useSessions() {
  return useQuery({
    queryKey: sessionKeys.list(),
    queryFn: () => sessionApi.list(),
    refetchInterval: 5_000,
    staleTime: 3_000,
  });
}

export function useSession(id: string) {
  return useQuery({
    queryKey: sessionKeys.detail(id),
    queryFn: () => sessionApi.get(id),
    enabled: Boolean(id),
    refetchInterval: 5_000,
  });
}

export function useStartSession() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: StartSessionBody) => sessionApi.start(body),
    onSuccess: (session) => {
      toast.success(`Session "${session.name}" started`);
      qc.invalidateQueries({ queryKey: sessionKeys.list() });
    },
    onError: (err: Error) => {
      toast.error(err.message ?? "Failed to start session");
    },
  });
}

export function useStopSession() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (sessionId: string) => sessionApi.stop({ sessionId }),
    onSuccess: (session) => {
      toast.success(`Session "${session.name}" stopped`);
      qc.invalidateQueries({ queryKey: sessionKeys.list() });
    },
    onError: (err: Error) => {
      toast.error(err.message ?? "Failed to stop session");
    },
  });
}

export function useDeleteSession() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => sessionApi.delete(id),
    onSuccess: () => {
      toast.success("Session deleted");
      qc.invalidateQueries({ queryKey: sessionKeys.list() });
    },
    onError: (err: Error) => {
      toast.error(err.message ?? "Failed to delete session");
    },
  });
}
