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
import type { Product } from "@/types";

const NONE = "none";

const createSchema = (t: (key: string) => string) =>
  z.object({
    name: z.string().min(1, t('sessionDialog.validationNameRequired')).max(100),
    operator: z.string().max(100).optional(),
    productId: z.string().optional(),
  });

type FormValues = z.infer<ReturnType<typeof createSchema>>;

interface SessionDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onSubmit: (data: FormValues) => void;
  loading?: boolean;
  products?: Product[];
}

export function SessionDialog({
  open,
  onOpenChange,
  onSubmit,
  loading = false,
  products = [],
}: SessionDialogProps) {
  const { t } = useTranslation();
  const schema = createSchema(t);

  const form = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { name: "", operator: "", productId: NONE },
  });

  function handleSubmit(values: FormValues) {
    onSubmit({
      ...values,
      productId: values.productId === NONE ? undefined : values.productId,
    });
    form.reset();
  }

  function handleOpenChange(o: boolean) {
    if (!o) form.reset();
    onOpenChange(o);
  }

  return (
    <Dialog open={open} onOpenChange={handleOpenChange}>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle>{t('sessionDialog.title')}</DialogTitle>
          <DialogDescription>
            {t('sessionDialog.description')}
          </DialogDescription>
        </DialogHeader>

        <Form {...form}>
          <form
            onSubmit={form.handleSubmit(handleSubmit)}
            className="space-y-4"
          >
            <FormField
              control={form.control}
              name="name"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>{t('sessionDialog.nameLabel')}</FormLabel>
                  <FormControl>
                    <Input placeholder={t('sessionDialog.namePlaceholder')} {...field} />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />

            <FormField
              control={form.control}
              name="operator"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>
                    {t('sessionDialog.operatorLabel')}{" "}
                    <span className="text-muted-foreground font-normal">
                      {t('sessionDialog.optionalLabel')}
                    </span>
                  </FormLabel>
                  <FormControl>
                    <Input placeholder={t('sessionDialog.operatorPlaceholder')} {...field} />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />

            <FormField
              control={form.control}
              name="productId"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>
                    {t('sessionDialog.productLabel')}{" "}
                    <span className="text-muted-foreground font-normal">
                      {t('sessionDialog.optionalLabel')}
                    </span>
                  </FormLabel>
                  <Select onValueChange={field.onChange} value={field.value || NONE}>
                    <FormControl>
                      <SelectTrigger>
                        <SelectValue placeholder={t('sessionDialog.productPlaceholder')} />
                      </SelectTrigger>
                    </FormControl>
                    <SelectContent>
                      <SelectItem value={NONE}>{t('sessionDialog.productNone')}</SelectItem>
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

            <DialogFooter className="pt-2">
              <Button
                type="button"
                variant="outline"
                onClick={() => handleOpenChange(false)}
                disabled={loading}
              >
                {t('sessionDialog.cancel')}
              </Button>
              <Button type="submit" disabled={loading}>
                {loading ? t('sessionDialog.starting') : t('sessionDialog.submit')}
              </Button>
            </DialogFooter>
          </form>
        </Form>
      </DialogContent>
    </Dialog>
  );
}
