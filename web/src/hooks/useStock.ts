import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { stockApi } from "@/services/stock";
import type { StockMoveBody } from "@/types";
import { toast } from "sonner";

export const stockKeys = {
  all: ["stock"] as const,
  products: () => [...stockKeys.all, "products"] as const,
  moves: () => [...stockKeys.all, "moves"] as const,
};

export function useProducts() {
  return useQuery({
    queryKey: stockKeys.products(),
    queryFn: () => stockApi.listProducts(),
    refetchInterval: 10_000,
    staleTime: 5_000,
  });
}

export function useStockMoves() {
  return useQuery({
    queryKey: stockKeys.moves(),
    queryFn: () => stockApi.listMoves(),
    refetchInterval: 10_000,
    staleTime: 5_000,
  });
}

export function useCreateProduct() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: stockApi.createProduct,
    onSuccess: (product) => {
      toast.success(`Product "${product.name}" created`);
      qc.invalidateQueries({ queryKey: stockKeys.products() });
    },
    onError: (err: Error) => {
      toast.error(err.message ?? "Failed to create product");
    },
  });
}

export function useUpdateProduct() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, ...body }: { id: string; sku?: string; name?: string; unit?: string; minStock?: number }) =>
      stockApi.updateProduct(id, { sku: body.sku, name: body.name, unit: body.unit, minStock: body.minStock }),
    onSuccess: (product) => {
      toast.success(`Product "${product.name}" updated`);
      qc.invalidateQueries({ queryKey: stockKeys.products() });
    },
    onError: (err: Error) => {
      toast.error(err.message ?? "Failed to update product");
    },
  });
}

export function useDeleteProduct() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => stockApi.deleteProduct(id),
    onSuccess: () => {
      toast.success("Product deleted");
      qc.invalidateQueries({ queryKey: stockKeys.products() });
      qc.invalidateQueries({ queryKey: stockKeys.moves() });
    },
    onError: (err: Error) => {
      toast.error(err.message ?? "Failed to delete product");
    },
  });
}

function useStockMove(type: "IN" | "OUT") {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: StockMoveBody) =>
      type === "IN" ? stockApi.stockIn(body) : stockApi.stockOut(body),
    onSuccess: (move) => {
      toast.success(
        type === "IN"
          ? `Stock in: +${move.quantity} ${move.product.unit} — ${move.product.name}`
          : `Stock out: -${move.quantity} ${move.product.unit} — ${move.product.name}`
      );
      qc.invalidateQueries({ queryKey: stockKeys.products() });
      qc.invalidateQueries({ queryKey: stockKeys.moves() });
    },
    onError: (err: Error) => {
      toast.error(err.message ?? `Failed to record stock ${type === "IN" ? "in" : "out"}`);
    },
  });
}

export function useStockIn() {
  return useStockMove("IN");
}

export function useStockOut() {
  return useStockMove("OUT");
}
