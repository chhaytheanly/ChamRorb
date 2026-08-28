import { useState, useMemo, useEffect, useCallback } from "react";
import { useTranslation } from "react-i18next";
import { useQueryClient } from "@tanstack/react-query";
import {
  useReactTable,
  getCoreRowModel,
  getSortedRowModel,
  getFilteredRowModel,
  getPaginationRowModel,
  createColumnHelper,
  flexRender,
  type SortingState,
  type VisibilityState,
} from "@tanstack/react-table";
import { format } from "date-fns";
import {
  ArrowUpDown,
  ChevronLeft,
  ChevronRight,
  Download,
  FileText,
  Loader2,
  MoreHorizontal,
  Package,
  Plus,
  Search,
  TrendingDown,
  TrendingUp,
} from "lucide-react";
import { toast } from "sonner";

import { PageHeader } from "@/components/common/PageHeader";
import { ProductDialog } from "@/components/common/ProductDialog";
import { StockMoveDialog } from "@/components/common/StockMoveDialog";
import { ConfirmDialog } from "@/components/common/ConfirmDialog";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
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
  useProducts,
  useCreateProduct,
  useUpdateProduct,
  useDeleteProduct,
  useStockIn,
  useStockOut,
  stockKeys,
} from "@/hooks/useStock";
import { useWebSocket } from "@/providers/WebSocketProvider";
import { exportRowsToCsv } from "@/services/csv";
import { exportRowsToPdf } from "@/services/pdf";
import type { Product } from "@/types";

const col = createColumnHelper<Product>();

export default function InventoryPage() {
  const { t } = useTranslation();
  const qc = useQueryClient();
  const { data: products, isLoading, isError } = useProducts();
  const createProduct = useCreateProduct();
  const updateProduct = useUpdateProduct();
  const deleteProduct = useDeleteProduct();
  const stockIn = useStockIn();
  const stockOut = useStockOut();
  const { subscribe } = useWebSocket();

  const [sorting, setSorting] = useState<SortingState>([{ id: "name", desc: false }]);
  const [columnVisibility, setColumnVisibility] = useState<VisibilityState>({});
  const [globalFilter, setGlobalFilter] = useState("");

  const [productDialogOpen, setProductDialogOpen] = useState(false);
  const [editTarget, setEditTarget] = useState<Product | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<Product | null>(null);
  const [moveTarget, setMoveTarget] = useState<{
    type: "IN" | "OUT";
    product: Product | null;
  } | null>(null);

  useEffect(() => {
    return subscribe((event) => {
      if (event.type === "stock_updated") {
        qc.invalidateQueries({ queryKey: stockKeys.products() });
        qc.invalidateQueries({ queryKey: stockKeys.moves() });
      }
    });
  }, [subscribe, qc]);

  const lowStockCount = useMemo(
    () => (products ?? []).filter((p) => p.currentStock <= p.minStock).length,
    [products]
  );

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
            {t("inventory.product")}
            <ArrowUpDown className="ml-2 h-3.5 w-3.5" />
          </Button>
        ),
        cell: ({ row }) => (
          <div>
            <div className="font-medium">{row.original.name}</div>
            <div className="text-xs text-muted-foreground font-mono">
              {row.original.sku}
            </div>
          </div>
        ),
      }),
      col.accessor("currentStock", {
        header: ({ column }) => (
          <Button
            variant="ghost"
            size="sm"
            className="-ml-3 h-8"
            onClick={() => column.toggleSorting(column.getIsSorted() === "asc")}
          >
            {t("inventory.stockLevel")}
            <ArrowUpDown className="ml-2 h-3.5 w-3.5" />
          </Button>
        ),
        cell: ({ row }) => {
          const p = row.original;
          const low = p.currentStock <= p.minStock;
          return (
            <div className="flex items-center gap-2">
              <span className="font-mono font-semibold text-sm">
                {p.currentStock.toLocaleString()}
                <span className="ml-1 text-xs font-normal text-muted-foreground">
                  {p.unit}
                </span>
              </span>
              {low && (
                <Badge
                  variant="outline"
                  className="text-xs text-amber-700 dark:text-amber-400 border-amber-200 dark:border-amber-800 bg-amber-50 dark:bg-amber-950/40"
                >
                  <TrendingDown className="h-3 w-3 mr-1" />
                  {t("inventory.lowStock")}
                </Badge>
              )}
            </div>
          );
        },
      }),
      col.accessor("minStock", {
        header: t("inventory.minStock"),
        cell: ({ getValue }) => (
          <span className="text-muted-foreground text-sm">{getValue()}</span>
        ),
      }),
      col.accessor("createdAt", {
        header: t("inventory.added"),
        cell: ({ getValue }) => (
          <span className="text-sm text-muted-foreground">
            {format(new Date(getValue()), "MMM d, yyyy")}
          </span>
        ),
        sortingFn: "datetime",
      }),
      col.display({
        id: "actions",
        header: "",
        cell: ({ row }) => {
          const p = row.original;
          return (
            <div className="flex items-center justify-end gap-1">
              <Button
                variant="outline"
                size="sm"
                className="h-7 text-xs"
                onClick={() => setMoveTarget({ type: "IN", product: p })}
              >
                <TrendingUp className="h-3.5 w-3.5 mr-1" />
                {t("inventory.stockIn")}
              </Button>
              <Button
                variant="outline"
                size="sm"
                className="h-7 text-xs"
                onClick={() => setMoveTarget({ type: "OUT", product: p })}
              >
                <TrendingDown className="h-3.5 w-3.5 mr-1" />
                {t("inventory.stockOut")}
              </Button>
              <DropdownMenu>
                <DropdownMenuTrigger asChild>
                  <Button variant="ghost" size="icon" className="h-7 w-7">
                    <MoreHorizontal className="h-4 w-4" />
                  </Button>
                </DropdownMenuTrigger>
                <DropdownMenuContent align="end" className="w-40">
                  <DropdownMenuItem
                    onClick={() => {
                      setEditTarget(p);
                      setProductDialogOpen(true);
                    }}
                  >
                    {t("inventory.edit")}
                  </DropdownMenuItem>
                  <DropdownMenuSeparator />
                  <DropdownMenuItem
                    className="text-destructive focus:text-destructive"
                    onClick={() => setDeleteTarget(p)}
                  >
                    {t("inventory.delete")}
                  </DropdownMenuItem>
                </DropdownMenuContent>
              </DropdownMenu>
            </div>
          );
        },
      }),
    ],
    [t]
  );

  const table = useReactTable({
    data: products ?? [],
    columns,
    state: { sorting, columnVisibility, globalFilter },
    onSortingChange: setSorting,
    onColumnVisibilityChange: setColumnVisibility,
    onGlobalFilterChange: setGlobalFilter,
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
    getFilteredRowModel: getFilteredRowModel(),
    getPaginationRowModel: getPaginationRowModel(),
    initialState: { pagination: { pageSize: 15 } },
  });

  const handleProductSubmit = useCallback(
    (data: { sku: string; name: string; unit?: string; minStock?: number }) => {
      if (editTarget) {
        updateProduct.mutate(
          { id: editTarget.id, ...data },
          { onSuccess: () => setProductDialogOpen(false) }
        );
      } else {
        createProduct.mutate(data, {
          onSuccess: () => setProductDialogOpen(false),
        });
      }
    },
    [editTarget, createProduct, updateProduct]
  );

  function handleExportCsv() {
    exportRowsToCsv(table.getFilteredRowModel().rows.map((r) => r.original), {
      filename: `pyfarm-inventory-${format(new Date(), "yyyy-MM-dd-HHmmss")}.csv`,
      columns: [
        { header: "SKU", value: (p) => p.sku },
        { header: "Name", value: (p) => p.name },
        { header: "Unit", value: (p) => p.unit },
        { header: "Current Stock", value: (p) => p.currentStock },
        { header: "Min Stock", value: (p) => p.minStock },
      ],
    });
  }

  function handleExportPdf() {
    const rows = table.getFilteredRowModel().rows.map((r) => r.original);
    const totalStock = rows.reduce((sum, p) => sum + p.currentStock, 0);
    const low = rows.filter((p) => p.currentStock <= p.minStock).length;

    exportRowsToPdf({
      filename: `pyfarm-inventory-${format(new Date(), "yyyy-MM-dd-HHmmss")}.pdf`,
      title: "Inventory Report",
      subtitle: `PyFarm Fastener Counter  •  ${format(new Date(), "MMM d, yyyy 'at' HH:mm:ss")}`,
      brandName: "PyFarm",
      logo: "/aifarm_logo.jpg",
      logoWidth: 36,
      logoHeight: 14,
      summary: [
        { label: "Products", value: String(rows.length) },
        { label: "Low Stock", value: String(low), accent: low > 0 },
        { label: "Total Units", value: totalStock.toLocaleString() },
      ],
      rows,
      columns: [
        { header: "SKU", value: (p) => p.sku },
        { header: "Name", value: (p) => p.name },
        {
          header: "Stock",
          align: "right",
          value: (p) => `${p.currentStock.toLocaleString()} ${p.unit}`,
          fontStyle: "bold",
        },
        { header: "Min Stock", align: "right", value: (p) => p.minStock },
        {
          header: "Status",
          align: "center",
          value: (p) => (p.currentStock <= p.minStock ? "LOW" : "OK"),
          color: (p) => (p.currentStock <= p.minStock ? [217, 119, 6] : [22, 163, 74]),
          fontStyle: "bold",
        },
      ],
    }).catch(() => {});
  }

  return (
    <div className="p-6 space-y-5 max-w-7xl mx-auto">
      <PageHeader
        title={t("inventory.title")}
        description={
          lowStockCount > 0
            ? t("inventory.lowStockAlert", { count: lowStockCount })
            : t("inventory.description")
        }
        actions={
          <>
            {(products?.length ?? 0) > 0 && (
              <>
                <Button variant="outline" size="sm" onClick={handleExportCsv}>
                  <Download className="h-3.5 w-3.5 mr-1.5" />
                  {t("inventory.exportCsv")}
                </Button>
                <Button variant="outline" size="sm" onClick={handleExportPdf}>
                  <FileText className="h-3.5 w-3.5 mr-1.5" />
                  {t("inventory.exportPdf")}
                </Button>
              </>
            )}
            <Button variant="outline" size="sm" onClick={() => setMoveTarget({ type: "IN", product: null })}>
              <TrendingUp className="h-3.5 w-3.5 mr-1.5" />
              {t("inventory.stockIn")}
            </Button>
            <Button variant="outline" size="sm" onClick={() => setMoveTarget({ type: "OUT", product: null })}>
              <TrendingDown className="h-3.5 w-3.5 mr-1.5" />
              {t("inventory.stockOut")}
            </Button>
            <Button
              size="sm"
              onClick={() => {
                setEditTarget(null);
                setProductDialogOpen(true);
              }}
            >
              <Plus className="h-3.5 w-3.5 mr-1.5" />
              {t("inventory.newProduct")}
            </Button>
          </>
        }
      />

      <div className="relative max-w-sm">
        <Search className="absolute left-2.5 top-1/2 -translate-y-1/2 h-3.5 w-3.5 text-muted-foreground" />
        <Input
          placeholder={t("inventory.searchPlaceholder")}
          value={globalFilter}
          onChange={(e) => setGlobalFilter(e.target.value)}
          className="pl-8 h-8 text-sm"
        />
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
                <TableCell colSpan={5} className="text-center py-16">
                  <Loader2 className="h-5 w-5 animate-spin mx-auto text-muted-foreground" />
                </TableCell>
              </TableRow>
            ) : isError ? (
              <TableRow>
                <TableCell colSpan={5} className="text-center py-16 text-muted-foreground text-sm">
                  {t("inventory.errorLoading")}
                </TableCell>
              </TableRow>
            ) : table.getRowModel().rows.length === 0 ? (
              <TableRow>
                <TableCell colSpan={5} className="text-center py-16">
                  <div className="space-y-2">
                    <Package className="h-8 w-8 mx-auto text-muted-foreground/30" />
                    <p className="text-sm text-muted-foreground">
                      {t("inventory.noProducts")}{" "}
                      <button
                        className="underline underline-offset-2 hover:text-foreground"
                        onClick={() => {
                          setEditTarget(null);
                          setProductDialogOpen(true);
                        }}
                      >
                        {t("inventory.addOne")}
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
            {t("inventory.productCountTotal", {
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
              {t("inventory.pageXofY", {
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

      <ProductDialog
        open={productDialogOpen}
        onOpenChange={setProductDialogOpen}
        product={editTarget}
        loading={createProduct.isPending || updateProduct.isPending}
        onSubmit={handleProductSubmit}
      />

      <StockMoveDialog
        open={!!moveTarget}
        onOpenChange={(o) => !o && setMoveTarget(null)}
        type={moveTarget?.type ?? "IN"}
        product={moveTarget?.product ?? null}
        products={products ?? []}
        loading={stockIn.isPending || stockOut.isPending}
        onSubmit={(data) => {
          const mutation = moveTarget?.type === "OUT" ? stockOut : stockIn;
          mutation.mutate(data, { onSuccess: () => setMoveTarget(null) });
        }}
      />

      <ConfirmDialog
        open={!!deleteTarget}
        onOpenChange={(o) => !o && setDeleteTarget(null)}
        title={t("inventory.deleteDialogTitle")}
        description={t("inventory.deleteDialogDescription", { name: deleteTarget?.name })}
        confirmLabel={t("inventory.deleteDialogConfirm")}
        destructive
        loading={deleteProduct.isPending}
        onConfirm={() => {
          if (deleteTarget) {
            deleteProduct.mutate(deleteTarget.id, {
              onSuccess: () => setDeleteTarget(null),
              onError: () => toast.error(t("inventory.deleteError")),
            });
          }
        }}
      />
    </div>
  );
}
