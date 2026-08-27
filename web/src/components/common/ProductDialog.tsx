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
import type { Product } from "@/types";

const createSchema = (t: (key: string) => string) =>
  z.object({
    sku: z.string().min(1, t("productDialog.validationSkuRequired")).max(50),
    name: z.string().min(1, t("productDialog.validationNameRequired")).max(100),
    unit: z.string().max(20).optional(),
    minStock: z.coerce.number().int().min(0).optional(),
  });

type FormInput = z.input<ReturnType<typeof createSchema>>;
type FormValues = z.output<ReturnType<typeof createSchema>>;

interface ProductDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onSubmit: (data: FormValues) => void;
  product?: Product | null;
  loading?: boolean;
}

export function ProductDialog({
  open,
  onOpenChange,
  onSubmit,
  product = null,
  loading = false,
}: ProductDialogProps) {
  const { t } = useTranslation();
  const schema = createSchema(t);

  const form = useForm<FormInput, any, FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { sku: "", name: "", unit: "pcs", minStock: 0 },
  });

  useEffect(() => {
    if (open) {
      form.reset({
        sku: product?.sku ?? "",
        name: product?.name ?? "",
        unit: product?.unit ?? "pcs",
        minStock: product?.minStock ?? 0,
      });
    }
  }, [open, product, form]);

  function handleSubmit(values: FormValues) {
    onSubmit(values);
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
            {product ? t("productDialog.editTitle") : t("productDialog.title")}
          </DialogTitle>
          <DialogDescription>{t("productDialog.description")}</DialogDescription>
        </DialogHeader>

        <Form {...form}>
          <form onSubmit={form.handleSubmit(handleSubmit)} className="space-y-4">
            <FormField
              control={form.control}
              name="sku"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>{t("productDialog.skuLabel")}</FormLabel>
                  <FormControl>
                    <Input placeholder={t("productDialog.skuPlaceholder")} {...field} />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />

            <FormField
              control={form.control}
              name="name"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>{t("productDialog.nameLabel")}</FormLabel>
                  <FormControl>
                    <Input placeholder={t("productDialog.namePlaceholder")} {...field} />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />

            <div className="grid grid-cols-2 gap-4">
              <FormField
                control={form.control}
                name="unit"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>{t("productDialog.unitLabel")}</FormLabel>
                    <FormControl>
                      <Input placeholder="pcs" {...field} />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />

              <FormField
                control={form.control}
                name="minStock"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>{t("productDialog.minStockLabel")}</FormLabel>
                    <FormControl>
                        <Input type="number" min={0} {...field} value={field.value as number | ""} />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />
            </div>

            <DialogFooter className="pt-2">
              <Button
                type="button"
                variant="outline"
                onClick={() => handleOpenChange(false)}
                disabled={loading}
              >
                {t("productDialog.cancel")}
              </Button>
              <Button type="submit" disabled={loading}>
                {loading
                  ? t("productDialog.saving")
                  : product
                    ? t("productDialog.saveChanges")
                    : t("productDialog.submit")}
              </Button>
            </DialogFooter>
          </form>
        </Form>
      </DialogContent>
    </Dialog>
  );
}
