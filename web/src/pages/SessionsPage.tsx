import { useState, useMemo } from "react";
import { useTranslation } from "react-i18next";
import {
  useReactTable,
  getCoreRowModel,
  getSortedRowModel,
  getFilteredRowModel,
  getPaginationRowModel,
  createColumnHelper,
  flexRender,
  type SortingState,
  type ColumnFiltersState,
  type VisibilityState,
} from "@tanstack/react-table";
import { format, formatDistanceStrict } from "date-fns";
import {
  ArrowUpDown,
  ChevronLeft,
  ChevronRight,
  Copy,
  Eye,
  FileText,
  Loader2,
  MoreHorizontal,
  Play,
  Plus,
  Search,
  Square,
  Trash2,
} from "lucide-react";
import { Link } from "react-router-dom";
import { toast } from "sonner";
import { Download } from "lucide-react";
import { exportRowsToCsv } from "@/services/csv";

import { PageHeader } from "@/components/common/PageHeader";
import { StatusBadge } from "@/components/common/StatusBadge";
import { SessionDialog } from "@/components/common/SessionDialog";
import { ConfirmDialog } from "@/components/common/ConfirmDialog";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import {
  useSessions,
  useStartSession,
  useStopSession,
  useDeleteSession,
} from "@/hooks/useSessions";
import type { Session } from "@/types";
import { exportRowsToPdf } from "@/services/pdf";
import { useProducts } from "@/hooks/useStock";

const col = createColumnHelper<Session>();

function duration(start: string, end: string | null) {
  if (!end) return "—";
  return formatDistanceStrict(new Date(start), new Date(end));
}

export default function SessionsPage() {
  const { t } = useTranslation();
  const { data: sessions, isLoading, isError } = useSessions();
  const { data: products } = useProducts();
  const startSession = useStartSession();
  const stopSession = useStopSession();
  const deleteSession = useDeleteSession();

  const [sorting, setSorting] = useState<SortingState>([
    { id: "startTime", desc: true },
  ]);
  const [columnFilters, setColumnFilters] = useState<ColumnFiltersState>([]);
  const [columnVisibility, setColumnVisibility] = useState<VisibilityState>({});
  const [globalFilter, setGlobalFilter] = useState("");

  const [startOpen, setStartOpen] = useState(false);
  const [stopTarget, setStopTarget] = useState<Session | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<Session | null>(null);

  const columns = useMemo(
    () => [
      col.accessor("name", {
        header: ({ column }) => (
          <Button
            variant="ghost"
            size="sm"
            className="-ml-3 h-8"
            onClick={() => column.toggleSorting(column.getIsSorted() === "asc")}
          >
            {t('sessions.session')}
            <ArrowUpDown className="ml-2 h-3.5 w-3.5" />
          </Button>
        ),
        cell: ({ row }) => (
          <div>
            <div className="font-medium">{row.original.name}</div>
            <div className="text-xs text-muted-foreground font-mono">
              {row.original.id.slice(0, 8)}…
            </div>
          </div>
        ),
      }),
      col.accessor("operator", {
        header: t('sessions.operator'),
        cell: ({ getValue }) => getValue() ?? <span className="text-muted-foreground">{t('sessions.noOperator')}</span>,
      }),
      col.accessor("startTime", {
        header: ({ column }) => (
          <Button
            variant="ghost"
            size="sm"
            className="-ml-3 h-8"
            onClick={() => column.toggleSorting(column.getIsSorted() === "asc")}
          >
            {t('sessions.started')}
            <ArrowUpDown className="ml-2 h-3.5 w-3.5" />
          </Button>
        ),
        cell: ({ getValue }) => (
          <div>
            <div>{format(new Date(getValue()), "MMM d, yyyy")}</div>
            <div className="text-xs text-muted-foreground">
              {format(new Date(getValue()), "HH:mm:ss")}
            </div>
          </div>
        ),
        sortingFn: "datetime",
      }),
      col.accessor("endTime", {
        header: t('sessions.duration'),
        cell: ({ row }) =>
          row.original.status === "running" ? (
            <span className="text-emerald-600 dark:text-emerald-400 text-xs font-medium">
              {t('sessions.inProgress')}
            </span>
          ) : (
            <span>
              {duration(row.original.startTime, row.original.endTime)}
            </span>
          ),
        enableSorting: false,
      }),
      col.accessor("status", {
        header: t('sessions.status'),
        cell: ({ getValue }) => (
          <StatusBadge status={getValue()} pulse={getValue() === "running"} />
        ),
        filterFn: (row, id, value: string[]) => value.includes(row.getValue(id)),
      }),
      col.accessor("totalCount", {
        header: ({ column }) => (
          <Button
            variant="ghost"
            size="sm"
            className="-ml-3 h-8"
            onClick={() => column.toggleSorting(column.getIsSorted() === "asc")}
          >
            {t('sessions.count')}
            <ArrowUpDown className="ml-2 h-3.5 w-3.5" />
          </Button>
        ),
        cell: ({ getValue }) => (
          <span className="font-mono font-semibold text-sm">
            {getValue().toLocaleString()}
          </span>
        ),
      }),
      col.display({
        id: "actions",
        header: "",
        cell: ({ row }) => {
          const s = row.original;
          return (
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button variant="ghost" size="icon" className="h-7 w-7">
                  <MoreHorizontal className="h-4 w-4" />
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end" className="w-44">
                <DropdownMenuItem asChild>
                  <Link to={`/live?session=${s.id}`}>
                    <Eye className="mr-2 h-4 w-4" />
                    {t('sessions.viewLive')}
                  </Link>
                </DropdownMenuItem>
                <DropdownMenuItem
                  onClick={() => {
                    navigator.clipboard.writeText(s.id);
                    toast.success(t('sessions.sessionIdCopied'));
                  }}
                >
                  <Copy className="mr-2 h-4 w-4" />
                  {t('sessions.copyId')}
                </DropdownMenuItem>
                {s.status === "running" && (
                  <>
                    <DropdownMenuSeparator />
                    <DropdownMenuItem onClick={() => setStopTarget(s)}>
                      <Square className="mr-2 h-4 w-4" />
                      {t('sessions.stopSession')}
                    </DropdownMenuItem>
                  </>
                )}
                <DropdownMenuSeparator />
                <DropdownMenuItem
                  className="text-destructive focus:text-destructive"
                  onClick={() => setDeleteTarget(s)}
                >
                  <Trash2 className="mr-2 h-4 w-4" />
                  {t('sessions.delete')}
                </DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>
          );
        },
      }),
    ],
    [t]
  );

  const table = useReactTable({
    data: sessions ?? [],
    columns,
    state: { sorting, columnFilters, columnVisibility, globalFilter },
    onSortingChange: setSorting,
    onColumnFiltersChange: setColumnFilters,
    onColumnVisibilityChange: setColumnVisibility,
    onGlobalFilterChange: setGlobalFilter,
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
    getFilteredRowModel: getFilteredRowModel(),
    getPaginationRowModel: getPaginationRowModel(),
    initialState: { pagination: { pageSize: 15 } },
  });

  function handleExportCsv() {
    exportRowsToCsv(table.getFilteredRowModel().rows.map((r) => r.original), {
      filename: `pyfarm-sessions-${format(new Date(), "yyyy-MM-dd-HHmmss")}.csv`,
      columns: [
        { header: "Name", value: (s) => s.name },
        { header: "ID", value: (s) => s.id },
        { header: "Operator", value: (s) => s.operator ?? "" },
        { header: "Started", value: (s) => s.startTime },
        { header: "Ended", value: (s) => s.endTime ?? "" },
        { header: "Status", value: (s) => s.status },
        { header: "Total Count", value: (s) => s.totalCount },
      ],
    });
  }

  function handleExportPdf() {
    const rows = table.getFilteredRowModel().rows.map((r) => r.original);
    const totalCount = rows.reduce((sum, s) => sum + (s.totalCount ?? 0), 0);
    const running = rows.filter((s) => s.status === "running").length;

    exportRowsToPdf({
      filename: `pyfarm-sessions-${format(new Date(), "yyyy-MM-dd-HHmmss")}.pdf`,
      title: "Counting Sessions Report",
      subtitle: `PyFarm Fastener Counter  •  ${format(
        new Date(),
        "MMM d, yyyy 'at' HH:mm:ss"
      )}`,
      brandName: "PyFarm",
      logo: "/aifarm_logo.jpg",
      logoWidth: 36,
      logoHeight: 14,
      summary: [
        { label: "Total Sessions", value: String(rows.length) },
        {
          label: "Active",
          value: String(running),
          accent: running > 0,
        },
        { label: "Total Parts Counted", value: totalCount.toLocaleString() },
      ],
      rows,
      columns: [
        { header: "Name", value: (s) => s.name },
        { header: "ID", value: (s) => s.id.slice(0, 8) },
        { header: "Operator", value: (s) => s.operator ?? "—" },
        {
          header: "Started",
          value: (s) => format(new Date(s.startTime), "MMM d, yyyy HH:mm"),
        },
        {
          header: "Ended",
          align: "left",
          value: (s) =>
            s.endTime
              ? format(new Date(s.endTime), "MMM d, yyyy HH:mm")
              : "In Progress",
        },
        {
          header: "Status",
          align: "center",
          value: (s) => (s.status === "running" ? "RUNNING" : "STOPPED"),
          color: (s) =>
            s.status === "running"
              ? [22, 163, 74]
              : [100, 116, 139],
          fontStyle: "bold",
        },
        {
          header: "Total Count",
          align: "right",
          value: (s) => (s.totalCount ?? 0).toLocaleString(),
          fontStyle: "bold",
        },
      ],
    }).catch(() => {});
  }

  return (
    <div className="p-6 space-y-5 max-w-7xl mx-auto">
      <PageHeader
        title={t('sessions.title')}
        description={t('sessions.description')}
        actions={
          <>
            {(sessions?.length ?? 0) > 0 && (
              <>
              <Button variant="outline" size="sm" onClick={handleExportCsv}>
                <Download className="h-3.5 w-3.5 mr-1.5" />
                {t('sessions.exportCsv')}
              </Button>
              <Button variant="outline" size="sm" onClick={handleExportPdf}>
                  <FileText className="h-3.5 w-3.5 mr-1.5" />
                  {t('sessions.exportPdf')}
              </Button>
              </>
            )}
            <Button onClick={() => setStartOpen(true)} size="sm">
              <Play className="h-3.5 w-3.5 mr-1.5" />
              {t('sessions.newSession')}
            </Button>
          </>
        }
      />

      <div className="flex items-center justify-between gap-3">
        <div className="relative flex-1 max-w-sm">
          <Search className="absolute left-2.5 top-1/2 -translate-y-1/2 h-3.5 w-3.5 text-muted-foreground" />
          <Input
            placeholder={t('sessions.searchPlaceholder')}
            value={globalFilter}
            onChange={(e) => setGlobalFilter(e.target.value)}
            className="pl-8 h-8 text-sm"
          />
        </div>
        <div className="flex items-center gap-2">
          <Button
            variant={
              (columnFilters.find((f) => f.id === "status")?.value as string[] | undefined)
                ?.includes("running")
                ? "secondary"
                : "outline"
            }
            size="sm"
            className="h-8 text-xs"
            onClick={() => {
              const current = columnFilters.find((f) => f.id === "status")
                ?.value as string[] | undefined;
              if (current?.includes("running")) {
                setColumnFilters((p) => p.filter((f) => f.id !== "status"));
              } else {
                setColumnFilters((p) => [
                  ...p.filter((f) => f.id !== "status"),
                  { id: "status", value: ["running"] },
                ]);
              }
            }}
          >
            {t('sessions.activeOnly')}
          </Button>
        </div>
      </div>

      <div className="rounded-xl border bg-card shadow-sm overflow-hidden">
        <Table>
          <TableHeader>
            {table.getHeaderGroups().map((hg) => (
              <TableRow key={hg.id} className="bg-muted/30 hover:bg-muted/30">
                {hg.headers.map((h) => (
                  <TableHead key={h.id} className="text-xs">
                    {h.isPlaceholder
                      ? null
                      : flexRender(h.column.columnDef.header, h.getContext())}
                  </TableHead>
                ))}
              </TableRow>
            ))}
          </TableHeader>
          <TableBody>
            {isLoading ? (
              <TableRow>
                <TableCell colSpan={7} className="text-center py-16">
                  <Loader2 className="h-5 w-5 animate-spin mx-auto text-muted-foreground" />
                </TableCell>
              </TableRow>
            ) : isError ? (
              <TableRow>
                <TableCell colSpan={7} className="text-center py-16 text-muted-foreground text-sm">
                  {t('sessions.errorLoading')}
                </TableCell>
              </TableRow>
            ) : table.getRowModel().rows.length === 0 ? (
              <TableRow>
                <TableCell colSpan={7} className="text-center py-16">
                  <div className="space-y-2">
                    <Plus className="h-8 w-8 mx-auto text-muted-foreground/30" />
                    <p className="text-sm text-muted-foreground">
                      {t('sessions.noSessionsFound')}{" "}
                      <button
                        className="underline underline-offset-2 hover:text-foreground"
                        onClick={() => setStartOpen(true)}
                      >
                        {t('sessions.startOne')}
                      </button>
                    </p>
                  </div>
                </TableCell>
              </TableRow>
            ) : (
              table.getRowModel().rows.map((row) => (
                <TableRow
                  key={row.id}
                  className="text-sm hover:bg-muted/30 transition-colors"
                >
                  {row.getVisibleCells().map((cell) => (
                    <TableCell key={cell.id} className="py-3">
                      {flexRender(cell.column.columnDef.cell, cell.getContext())}
                    </TableCell>
                  ))}
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
      </div>

      {!isLoading && table.getPageCount() > 1 && (
        <div className="flex items-center justify-between text-sm">
          <span className="text-muted-foreground text-xs">
            {t('sessions.sessionCountTotal', { n: table.getFilteredRowModel().rows.length })}
          </span>
          <div className="flex items-center gap-2">
            <Button
              variant="outline"
              size="icon"
              className="h-7 w-7"
              onClick={() => table.previousPage()}
              disabled={!table.getCanPreviousPage()}
            >
              <ChevronLeft className="h-4 w-4" />
            </Button>
            <span className="text-xs text-muted-foreground">
              {t('sessions.pageXofY', { x: table.getState().pagination.pageIndex + 1, y: table.getPageCount() })}
            </span>
            <Button
              variant="outline"
              size="icon"
              className="h-7 w-7"
              onClick={() => table.nextPage()}
              disabled={!table.getCanNextPage()}
            >
              <ChevronRight className="h-4 w-4" />
            </Button>
          </div>
        </div>
      )}

      <SessionDialog
        open={startOpen}
        onOpenChange={setStartOpen}
        loading={startSession.isPending}
        products={products ?? []}
        onSubmit={(data) => {
          startSession.mutate(
            { name: data.name, operator: data.operator, productId: data.productId },
            { onSuccess: () => setStartOpen(false) }
          );
        }}
      />
      <ConfirmDialog
        open={!!stopTarget}
        onOpenChange={(o) => !o && setStopTarget(null)}
        title={t('sessions.stopDialogTitle')}
        description={t('sessions.stopDialogDescription', { name: stopTarget?.name })}
        confirmLabel={t('sessions.stopDialogConfirm')}
        loading={stopSession.isPending}
        onConfirm={() => {
          if (stopTarget) {
            stopSession.mutate(stopTarget.id, {
              onSuccess: () => setStopTarget(null),
            });
          }
        }}
      />

      <ConfirmDialog
        open={!!deleteTarget}
        onOpenChange={(o) => !o && setDeleteTarget(null)}
        title={t('sessions.deleteDialogTitle')}
        description={t('sessions.deleteDialogDescription', { name: deleteTarget?.name })}
        confirmLabel={t('sessions.deleteDialogConfirm')}
        destructive
        loading={deleteSession.isPending}
        onConfirm={() => {
          if (deleteTarget) {
            deleteSession.mutate(deleteTarget.id, {
              onSuccess: () => setDeleteTarget(null),
            });
          }
        }}
      />
    </div>
  );
}
