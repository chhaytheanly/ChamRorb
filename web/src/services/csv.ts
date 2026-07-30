import { toast } from "sonner";
import i18n from "@/i18n";

export interface CsvColumn<T> {
  header: string;
  value: (row: T) => string | number | null | undefined;
}

export interface ExportCsvOptions<T> {
  filename?: string;
  columns: CsvColumn<T>[];

  onSuccess?: (count: number) => void;
  onError?: (err: unknown) => void;
}

function escapeCsvValue(value: string | number | null | undefined): string {
  if (value === null || value === undefined) return "";
  const str = String(value);
  if (/[",\n\r]/.test(str)) {
    return `"${str.replace(/"/g, '""')}"`;
  }
  return str;
}

export function buildCsv<T>(rows: T[], columns: CsvColumn<T>[]): string {
  const header = columns.map((c) => escapeCsvValue(c.header)).join(",");
  const lines = rows.map((row) =>
    columns.map((c) => escapeCsvValue(c.value(row))).join(",")
  );
  return [header, ...lines].join("\n");
}

export async function exportRowsToCsv<T>(
  rows: T[],
  opts: ExportCsvOptions<T>
): Promise<void> {
  const filename =
    opts.filename ??
    `pyfarm-export-${new Date().toISOString().slice(0, 19).replace(/[:T]/g, "-")}.csv`;

  try {
    if (rows.length === 0) {
      toast.warning(i18n.t('services.csv.noRows'));
      return;
    }

    const csv = buildCsv(rows, opts.columns);
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);

    toast.success(
      i18n.t('services.csv.exported', { n: rows.length, filename })
    );
    opts.onSuccess?.(rows.length);
  } catch (err) {
    toast.error(i18n.t('services.csv.failed'));
    opts.onError?.(err);
    throw err;
  }
}
