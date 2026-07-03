import { useState, useMemo } from "react";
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
import { format } from "date-fns";
import {
  ArrowUpDown,
  ChevronLeft,
  ChevronRight,
  Download,
  Search,
  Zap,
} from "lucide-react";


import { PageHeader } from "@/components/common/PageHeader";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { useWebSocket } from "@/providers/WebSocketProvider";
import type { WsCountEvent } from "@/types";

interface EventRow {
  id: string;
  timestamp: string;
  sessionId: string;
  trackId: number;
  value: number;
  x1?: number | null;
  y1?: number | null;
  x2?: number | null;
  y2?: number | null;
  source: "api" | "live";
}

const col = createColumnHelper<EventRow>();

export default function EventsPage() {
  const [sorting, setSorting] = useState<SortingState>([
    { id: "timestamp", desc: true },
  ]);
  const [columnFilters, setColumnFilters] = useState<ColumnFiltersState>([]);
  const [columnVisibility, setColumnVisibility] = useState<VisibilityState>({});
  const [globalFilter, setGlobalFilter] = useState("");

  const { recentEvents } = useWebSocket();

  // Convert live WS events to EventRow format
  const liveEventRows: EventRow[] = useMemo(
    () =>
      recentEvents.map((e: WsCountEvent) => ({
        id: `live-${e.trackId}-${e.timestamp}`,
        timestamp: new Date(e.timestamp * 1000).toISOString(),
        sessionId: e.sessionId ?? "",
        trackId: e.trackId,
        value: e.count,
        x1: e.x1,
        y1: e.y1,
        x2: e.x2,
        y2: e.y2,
        source: "live" as const,
      })),
    [recentEvents]
  );

  // For archived session events, we'd query API. For now use live events.
  const data: EventRow[] = liveEventRows;

  const columns = useMemo(
    () => [
      col.accessor("timestamp", {
        header: ({ column }) => (
          <Button
            variant="ghost"
            size="sm"
            className="-ml-3 h-8"
            onClick={() => column.toggleSorting(column.getIsSorted() === "asc")}
          >
            Timestamp
            <ArrowUpDown className="ml-2 h-3.5 w-3.5" />
          </Button>
        ),
        cell: ({ getValue }) => (
          <div>
            <div className="font-mono text-xs">
              {format(new Date(getValue()), "HH:mm:ss.SSS")}
            </div>
            <div className="text-xs text-muted-foreground">
              {format(new Date(getValue()), "MMM d, yyyy")}
            </div>
          </div>
        ),
        sortingFn: "datetime",
      }),
      col.accessor("sessionId", {
        header: "Session",
        cell: ({ getValue }) => (
          <span className="font-mono text-xs">
            {(getValue() as string).slice(0, 8)}…
          </span>
        ),
        filterFn: (row, _id, value: string) =>
          !value || (row.getValue("sessionId") as string).startsWith(value),
      }),
      col.accessor("trackId", {
        header: "Track ID",
        cell: ({ getValue }) => (
          <span className="font-mono text-sm">#{getValue()}</span>
        ),
      }),
      col.accessor("value", {
        header: "Count",
        cell: ({ getValue }) => (
          <span className="font-mono font-semibold text-emerald-600 dark:text-emerald-400">
            +{getValue()}
          </span>
        ),
      }),
      col.accessor("x1", {
        header: "Bounding Box",
        cell: ({ row }) => {
          const x1 = row.original.x1;
          const y1 = row.original.y1;
          const x2 = row.original.x2;
          const y2 = row.original.y2;
          if (x1 == null) return <span className="text-muted-foreground">—</span>;
          return (
            <span className="font-mono text-xs text-muted-foreground">
              ({Math.round(x1)},{Math.round(y1 ?? 0)}) → ({Math.round(x2 ?? 0)},{Math.round(y2 ?? 0)})
            </span>
          );
        },
        enableSorting: false,
      }),
      col.accessor("source", {
        header: "Source",
        cell: ({ getValue }) =>
          getValue() === "live" ? (
            <span className="text-xs text-emerald-600 dark:text-emerald-400 font-medium">
              Live
            </span>
          ) : (
            <span className="text-xs text-muted-foreground">Archived</span>
          ),
        filterFn: (row, _id, value: string) =>
          !value || row.getValue("source") === value,
      }),
    ],
    []
  );

  const table = useReactTable({
    data,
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
    initialState: { pagination: { pageSize: 25 } },
  });

  // Export CSV
  function exportCsv() {
    const rows = table.getFilteredRowModel().rows;
    const headers = ["Timestamp", "Session ID", "Track ID", "Count", "Source", "X1", "Y1", "X2", "Y2"];
    const csv = [
      headers.join(","),
      ...rows.map((r) => {
        const o = r.original;
        return [
          o.timestamp,
          o.sessionId,
          o.trackId,
          o.value,
          o.source,
          o.x1 ?? "",
          o.y1 ?? "",
          o.x2 ?? "",
          o.y2 ?? "",
        ].join(",");
      }),
    ].join("\n");

    const blob = new Blob([csv], { type: "text/csv;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `pyfarm-events-${format(new Date(), "yyyy-MM-dd-HHmmss")}.csv`;
    a.click();
    URL.revokeObjectURL(url);
  }

  return (
    <div className="p-6 space-y-5 max-w-7xl mx-auto">
      <PageHeader
        title="Events"
        description="Real-time and archived detection events from the vision engine"
        actions={
          data.length > 0 && (
            <Button variant="outline" size="sm" onClick={exportCsv}>
              <Download className="h-3.5 w-3.5 mr-1.5" />
              Export CSV
            </Button>
          )
        }
      />

      {/* Toolbar */}
      <div className="flex items-center justify-between gap-3">
        <div className="relative flex-1 max-w-sm">
          <Search className="absolute left-2.5 top-1/2 -translate-y-1/2 h-3.5 w-3.5 text-muted-foreground" />
          <Input
            placeholder="Search events..."
            value={globalFilter}
            onChange={(e) => setGlobalFilter(e.target.value)}
            className="pl-8 h-8 text-sm"
          />
        </div>
        <div className="flex items-center gap-2">
          <Button
            variant="outline"
            size="sm"
            className="h-8 text-xs"
            onClick={() => {
              const current = columnFilters.find((f) => f.id === "source")
                ?.value as string | undefined;
              if (current === "live") {
                setColumnFilters((p) => p.filter((f) => f.id !== "source"));
              } else {
                setColumnFilters((p) => [
                  ...p.filter((f) => f.id !== "source"),
                  { id: "source", value: "live" },
                ]);
              }
            }}
          >
            <Zap className="h-3 w-3 mr-1" />
            Live only
          </Button>
        </div>
      </div>

      {/* Table */}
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
            {data.length === 0 ? (
              <TableRow>
                <TableCell colSpan={6} className="text-center py-16">
                  <div className="space-y-2">
                    <Zap className="h-8 w-8 mx-auto text-muted-foreground/30" />
                    <p className="text-sm text-muted-foreground">
                      No events yet. Start a session to see detection events.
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
                    <TableCell key={cell.id} className="py-2">
                      {flexRender(cell.column.columnDef.cell, cell.getContext())}
                    </TableCell>
                  ))}
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
      </div>

      {/* Pagination */}
      {data.length > 25 && (
        <div className="flex items-center justify-between text-sm">
          <span className="text-muted-foreground text-xs">
            {table.getFilteredRowModel().rows.length} event(s)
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
              Page {table.getState().pagination.pageIndex + 1} of{" "}
              {table.getPageCount()}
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
    </div>
  );
}
