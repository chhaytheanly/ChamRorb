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
} from "@tanstack/react-table";
import { format } from "date-fns";
import {
  ArrowUpDown,
  ChevronLeft,
  ChevronRight,
  Download,
  Loader2,
  MoveVertical,
  Search,
  TrendingDown,
  TrendingUp,
} from "lucide-react";

import { PageHeader } from "@/components/common/PageHeader";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { useStockMoves, useProducts } from "@/hooks/useStock";
import { exportRowsToCsv } from "@/services/csv";
import type { StockMove } from "@/types";

const col = createColumnHelper<StockMove>();

const ALL = "all";

export default function StockMovesPage() {
  const { t } = useTranslation();
  const { data: moves, isLoading, isError } = useStockMoves();
  const { data: products } = useProducts();

  const [sorting, setSorting] = useState<SortingState>([
    { id: "timestamp", desc: true },
  ]);
  const [globalFilter, setGlobalFilter] = useState("");
  const [productFilter, setProductFilter] = useState(ALL);
  const [typeFilter, setTypeFilter] = useState(ALL);

  const filtered = useMemo(
    () =>
      (moves ?? []).filter(
        (m) =>
          (productFilter === ALL || m.productId === productFilter) &&
          (typeFilter === ALL || m.type === typeFilter)
      ),
    [moves, productFilter, typeFilter]
  );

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
            {t("stockMoves.time")}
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
      col.accessor("type", {
        header: t("stockMoves.type"),
        cell: ({ getValue }) => {
          const isIn = getValue() === "IN";
          return (
            <span
              className={
                isIn
                  ? "inline-flex items-center gap-1.5 text-xs font-medium text-emerald-700 dark:text-emerald-400"
                  : "inline-flex items-center gap-1.5 text-xs font-medium text-red-700 dark:text-red-400"
              }
            >
              {isIn ? (
                <TrendingUp className="h-3.5 w-3.5" />
              ) : (
                <TrendingDown className="h-3.5 w-3.5" />
              )}
              {isIn ? t("stockMoves.stockIn") : t("stockMoves.stockOut")}
            </span>
          );
        },
      }),
      col.accessor("productId", {
        header: t("stockMoves.product"),
        cell: ({ row }) => (
          <div>
            <div className="font-medium">{row.original.product.name}</div>
            <div className="text-xs text-muted-foreground font-mono">
              {row.original.product.sku}
            </div>
          </div>
        ),
      }),
      col.accessor("quantity", {
        header: ({ column }) => (
          <Button
            variant="ghost"
            size="sm"
            className="-ml-3 h-8"
            onClick={() => column.toggleSorting(column.getIsSorted() === "asc")}
          >
            {t("stockMoves.quantity")}
            <ArrowUpDown className="ml-2 h-3.5 w-3.5" />
          </Button>
        ),
        cell: ({ row }) => (
          <span className="font-mono font-semibold text-sm">
            {row.original.type === "IN" ? "+" : "-"}
            {row.original.quantity.toLocaleString()}
            <span className="ml-1 text-xs font-normal text-muted-foreground">
              {row.original.product.unit}
            </span>
          </span>
        ),
      }),
      col.accessor("source", {
        header: t("stockMoves.source"),
        cell: ({ getValue }) => (
          <span className="text-sm text-muted-foreground">
            {getValue() === "session" ? t("stockMoves.sourceSession") : t("stockMoves.sourceManual")}
          </span>
        ),
      }),
      col.accessor("reason", {
        header: t("stockMoves.reason"),
        cell: ({ getValue }) =>
          getValue() ?? <span className="text-muted-foreground">—</span>,
      }),
    ],
    [t]
  );

  const table = useReactTable({
    data: filtered,
    columns,
    state: { sorting, globalFilter },
    onSortingChange: setSorting,
    onGlobalFilterChange: setGlobalFilter,
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
    getFilteredRowModel: getFilteredRowModel(),
    getPaginationRowModel: getPaginationRowModel(),
    initialState: { pagination: { pageSize: 15 } },
  });

  function handleExportCsv() {
    exportRowsToCsv(table.getFilteredRowModel().rows.map((r) => r.original), {
      filename: `pyfarm-stock-moves-${format(new Date(), "yyyy-MM-dd-HHmmss")}.csv`,
      columns: [
        { header: "Timestamp", value: (m) => m.timestamp },
        { header: "Type", value: (m) => m.type },
        { header: "SKU", value: (m) => m.product.sku },
        { header: "Product", value: (m) => m.product.name },
        { header: "Quantity", value: (m) => (m.type === "IN" ? m.quantity : -m.quantity) },
        { header: "Unit", value: (m) => m.product.unit },
        { header: "Source", value: (m) => m.source },
        { header: "Reason", value: (m) => m.reason ?? "" },
      ],
    });
  }

  return (
    <div className="p-6 space-y-5 max-w-7xl mx-auto">
      <PageHeader
        title={t("stockMoves.title")}
        description={t("stockMoves.description")}
        actions={
          filtered.length > 0 && (
            <Button variant="outline" size="sm" onClick={handleExportCsv}>
              <Download className="h-3.5 w-3.5 mr-1.5" />
              {t("stockMoves.exportCsv")}
            </Button>
          )
        }
      />

      <div className="flex items-center gap-3 flex-wrap">
        <div className="relative flex-1 min-w-48 max-w-sm">
          <Search className="absolute left-2.5 top-1/2 -translate-y-1/2 h-3.5 w-3.5 text-muted-foreground" />
          <Input
            placeholder={t("stockMoves.searchPlaceholder")}
            value={globalFilter}
            onChange={(e) => setGlobalFilter(e.target.value)}
            className="pl-8 h-8 text-sm"
          />
        </div>
        <Select value={productFilter} onValueChange={setProductFilter}>
          <SelectTrigger className="w-52 h-8 text-sm">
            <SelectValue placeholder={t("stockMoves.allProducts")} />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value={ALL}>{t("stockMoves.allProducts")}</SelectItem>
            {(products ?? []).map((p) => (
              <SelectItem key={p.id} value={p.id}>
                {p.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
        <Select value={typeFilter} onValueChange={setTypeFilter}>
          <SelectTrigger className="w-36 h-8 text-sm">
            <SelectValue placeholder={t("stockMoves.allTypes")} />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value={ALL}>{t("stockMoves.allTypes")}</SelectItem>
            <SelectItem value="IN">{t("stockMoves.stockIn")}</SelectItem>
            <SelectItem value="OUT">{t("stockMoves.stockOut")}</SelectItem>
          </SelectContent>
        </Select>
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
                <TableCell colSpan={6} className="text-center py-16">
                  <Loader2 className="h-5 w-5 animate-spin mx-auto text-muted-foreground" />
                </TableCell>
              </TableRow>
            ) : isError ? (
              <TableRow>
                <TableCell colSpan={6} className="text-center py-16 text-muted-foreground text-sm">
                  {t("stockMoves.errorLoading")}
                </TableCell>
              </TableRow>
            ) : table.getRowModel().rows.length === 0 ? (
              <TableRow>
                <TableCell colSpan={6} className="text-center py-16">
                  <div className="space-y-2">
                    <MoveVertical className="h-8 w-8 mx-auto text-muted-foreground/30" />
                    <p className="text-sm text-muted-foreground">
                      {t("stockMoves.noMoves")}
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
            {t("stockMoves.moveCountTotal", {
              n: table.getFilteredRowModel().rows.length,
            })}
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
              {t("stockMoves.pageXofY", {
                x: table.getState().pagination.pageIndex + 1,
                y: table.getPageCount(),
              })}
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
