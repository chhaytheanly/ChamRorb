import { useEffect } from "react";
import { useTranslation } from "react-i18next";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import {
  Form,
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/components/ui/form";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import type { Product, StockMoveType } from "@/types";

const createSchema = (t: (key: string) => string) =>
  z.object({
    productId: z.string().min(1, t("stockMoveDialog.validationProductRequired")),
    quantity: z.coerce
      .number({ message: t("stockMoveDialog.validationQuantityInvalid") })
      .int(t("stockMoveDialog.validationQuantityInteger"))
      .min(1, t("stockMoveDialog.validationQuantityMin")),
    reason: z.string().max(200).optional(),
  });

type FormInput = z.input<ReturnType<typeof createSchema>>;
type FormValues = z.output<ReturnType<typeof createSchema>>;

interface StockMoveDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  type: StockMoveType;
  products: Product[];
  product?: Product | null;
  onSubmit: (data: { productId: string; quantity: number; reason?: string }) => void;
  loading?: boolean;
}

export function StockMoveDialog({
  open,
  onOpenChange,
  type,
  products,
  product = null,
  onSubmit,
  loading = false,
}: StockMoveDialogProps) {
  const { t } = useTranslation();
  const schema = createSchema(t);
  const isIn = type === "IN";

  const form = useForm<FormInput, any, FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { productId: "", quantity: 1, reason: "" },
  });

  useEffect(() => {
    if (open) {
      form.reset({ productId: product?.id ?? "", quantity: 1, reason: "" });
    }
  }, [open, product, form]);

  const selectedId = form.watch("productId");
  const selected = products.find((p) => p.id === selectedId);

  function handleSubmit(values: FormValues) {
    onSubmit({
      productId: values.productId,
      quantity: values.quantity,
      reason: values.reason || undefined,
    });
  }

  function handleOpenChange(o: boolean) {
    if (!o) form.reset();
    onOpenChange(o);
  }

  return (
    <Dialog open={open} onOpenChange={handleOpenChange}>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle>
            {isIn ? t("stockMoveDialog.titleIn") : t("stockMoveDialog.titleOut")}
          </DialogTitle>
          <DialogDescription>
            {isIn
              ? t("stockMoveDialog.descriptionIn")
              : t("stockMoveDialog.descriptionOut")}
          </DialogDescription>
        </DialogHeader>

        <Form {...form}>
          <form onSubmit={form.handleSubmit(handleSubmit)} className="space-y-4">
            {!product && (
              <FormField
                control={form.control}
                name="productId"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>{t("stockMoveDialog.productLabel")}</FormLabel>
                    <Select onValueChange={field.onChange} value={field.value}>
                      <FormControl>
                        <SelectTrigger>
                          <SelectValue placeholder={t("stockMoveDialog.productPlaceholder")} />
                        </SelectTrigger>
                      </FormControl>
                      <SelectContent>
                        {products.map((p) => (
                          <SelectItem key={p.id} value={p.id}>
                            {p.name} ({p.sku})
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                    <FormMessage />
                  </FormItem>
                )}
              />
            )}

            {product && (
              <div className="rounded-lg border bg-muted/30 px-3 py-2 text-sm">
                <div className="font-medium">{product.name}</div>
                <div className="text-xs text-muted-foreground font-mono">
                  {product.sku} • {t("stockMoveDialog.currentStock", {
                    count: product.currentStock,
                    unit: product.unit,
                  })}
                </div>
              </div>
            )}

            <FormField
              control={form.control}
              name="quantity"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>
                    {t("stockMoveDialog.quantityLabel")}
                    {selected ? ` (${selected.unit})` : ""}
                  </FormLabel>
                  <FormControl>
                    <Input type="number" min={1} step={1} {...field} value={field.value as number | ""} />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />

            {selected && !isIn && (
              <p className="text-xs text-muted-foreground -mt-2">
                {t("stockMoveDialog.afterMove", {
                  count: selected.currentStock - (Number(form.watch("quantity")) || 0),
                  unit: selected.unit,
                })}
              </p>
            )}

            <FormField
              control={form.control}
              name="reason"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>
                    {t("stockMoveDialog.reasonLabel")}{" "}
                    <span className="text-muted-foreground font-normal">
                      {t("stockMoveDialog.optionalLabel")}
                    </span>
                  </FormLabel>
                  <FormControl>
                    <Input placeholder={t("stockMoveDialog.reasonPlaceholder")} {...field} />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />

            <DialogFooter className="pt-2">
              <Button
                type="button"
                variant="outline"
                onClick={() => handleOpenChange(false)}
                disabled={loading}
              >
                {t("stockMoveDialog.cancel")}
              </Button>
              <Button type="submit" disabled={loading}>
                {loading
                  ? t("stockMoveDialog.saving")
                  : isIn
                    ? t("stockMoveDialog.submitIn")
                    : t("stockMoveDialog.submitOut")}
              </Button>
            </DialogFooter>
          </form>
        </Form>
      </DialogContent>
    </Dialog>
  );
}
