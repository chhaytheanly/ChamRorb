import type { ExportPdfOptions, RgbColor } from "@/types";
import jsPDF from "jspdf";
import autoTable from "jspdf-autotable";
import { toast } from "sonner";
import i18n from "@/i18n";


const DEFAULT_BRAND: RgbColor = [29, 78, 216]; // royal blue
const INK: RgbColor = [15, 23, 42]; // slate-900
const MUTED: RgbColor = [100, 116, 139]; // slate-500
const ZEBRA: RgbColor = [248, 250, 252]; // slate-50
const RULE: RgbColor = [226, 232, 240]; // slate-200
const MARGIN_X = 14;

function blobToDataUrl(blob: Blob): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result as string);
    reader.onerror = reject;
    reader.readAsDataURL(blob);
  });
}

async function resolveLogo(
  logo: string | undefined
): Promise<{ dataUrl: string; format: "PNG" | "JPEG" | "WEBP" } | null> {
  if (!logo) return null;
  if (logo.startsWith("data:")) {
    const fmt = logo.includes("png")
      ? "PNG"
      : logo.includes("webp")
        ? "WEBP"
        : "JPEG";
    return { dataUrl: logo, format: fmt };
  }
  try {
    const res = await fetch(logo);
    if (!res.ok) return null;
    const blob = await res.blob();
    const fmt: "PNG" | "JPEG" | "WEBP" = blob.type.includes("png")
      ? "PNG"
      : blob.type.includes("webp")
        ? "WEBP"
        : "JPEG";
    const dataUrl = await blobToDataUrl(blob);
    return { dataUrl, format: fmt };
  } catch {
    return null;
  }
}

export async function exportRowsToPdf<T>(
  opts: ExportPdfOptions<T>
): Promise<void> {
  const filename =
    opts.filename ??
    `report-${new Date().toISOString().slice(0, 19).replace(/[:T]/g, "-")}.pdf`;
  try {
    if (opts.rows.length === 0) {
      toast.warning(i18n.t('services.pdf.noRows'));
      return;
    }

    const brand = opts.brandColor ?? DEFAULT_BRAND;
    const logo = await resolveLogo(opts.logo);
    const doc = new jsPDF({ unit: "mm", format: "a4" });

    const pageW = doc.internal.pageSize.getWidth();
    const pageH = doc.internal.pageSize.getHeight();
    const generatedAt = new Date();

    const logoH = opts.logoHeight ?? (logo ? 14 : 0);
    const logoW = opts.logoWidth ?? (logo ? 36 : 0);

    // --- Header geometry ---
    const accentBarH = 3;
    const headerTop = accentBarH + 6; // content start
    let headerBottom = headerTop + Math.max(logoH, opts.title ? 10 : 0);
    if (opts.subtitle) headerBottom += 6;
    headerBottom += 4;

    // KPI summary strip
    const summaryH = opts.summary && opts.summary.length ? 18 : 0;
    const summaryTop = headerBottom + 2;
    const tableTop =
      headerBottom + (summaryH ? summaryH + 4 : 0) + 4;

    const drawHeader = () => {
      // Accent bar
      doc.setFillColor(...brand);
      doc.rect(0, 0, pageW, accentBarH, "F");

      let titleX = MARGIN_X;

      if (logo) {
        try {
          doc.addImage(
            logo.dataUrl,
            logo.format,
            MARGIN_X,
            headerTop,
            logoW,
            logoH
          );
        } catch {
          /* ignore bad image */
        }
        titleX = MARGIN_X + logoW + 4;
      }

      const titleBaseline = headerTop + logoH / 2 + (opts.subtitle ? -2 : 3);
      if (opts.title) {
        doc.setFont("helvetica", "bold");
        doc.setFontSize(16);
        doc.setTextColor(...INK);
        doc.text(opts.title, titleX, titleBaseline, { baseline: "middle" });
      }
      if (opts.subtitle) {
        doc.setFont("helvetica", "normal");
        doc.setFontSize(9.5);
        doc.setTextColor(...MUTED);
        doc.text(opts.subtitle, titleX, titleBaseline + 6, {
          baseline: "middle",
        });
      }

      // Divider under header
      const ruleY = headerBottom - 2;
      doc.setDrawColor(...RULE);
      doc.setLineWidth(0.3);
      doc.line(MARGIN_X, ruleY, pageW - MARGIN_X, ruleY);
    };

    const drawSummary = () => {
      if (!opts.summary || opts.summary.length === 0) return;
      const items = opts.summary;
      const gap = 4;
      const totalW = pageW - MARGIN_X * 2;
      const boxW = (totalW - gap * (items.length - 1)) / items.length;
      const boxH = 14;
      items.forEach((item, i) => {
        const x = MARGIN_X + i * (boxW + gap);
        const y = summaryTop;
        doc.setFillColor(255, 255, 255);
        doc.setDrawColor(...RULE);
        doc.setLineWidth(0.3);
        doc.roundedRect(x, y, boxW, boxH, 1.5, 1.5, "FD");
        // accent left edge
        doc.setFillColor(...(item.accent ? brand : RULE));
        doc.rect(x, y, 1, boxH, "F");
        doc.setFont("helvetica", "bold");
        doc.setFontSize(13);
        doc.setTextColor(...(item.accent ? brand : INK));
        doc.text(item.value, x + 5, y + boxH / 2 - 1, { baseline: "middle" });
        doc.setFont("helvetica", "normal");
        doc.setFontSize(8);
        doc.setTextColor(...MUTED);
        doc.text(item.label.toUpperCase(), x + 5, y + boxH / 2 + 5, {
          baseline: "middle",
        });
      });
    };

    autoTable(doc, {
      head: [opts.columns.map((c) => c.header)],
      body: opts.rows.map((row) =>
        opts.columns.map((c) => String(c.value(row)))
      ),
      theme: "striped",
      startY: tableTop,
      margin: { top: tableTop, left: MARGIN_X, right: MARGIN_X, bottom: 18 },
      headStyles: {
        fillColor: brand,
        textColor: [255, 255, 255],
        fontStyle: "bold",
        fontSize: 9,
        halign: "left",
        cellPadding: 3,
      },
      bodyStyles: {
        fontSize: 9,
        textColor: INK,
        cellPadding: 3,
      },
      alternateRowStyles: { fillColor: ZEBRA },
      tableLineColor: RULE,
      tableLineWidth: 0.3,
      columnStyles: opts.columns.reduce<Record<number, { halign: "left" | "center" | "right" }>>(
        (acc, c, i) => {
          if (c.align) acc[i] = { halign: c.align };
          return acc;
        },
        {}
      ),
      didParseCell: (data) => {
        if (data.section === "body") {
          const row = opts.rows[data.row.index];
          const col = opts.columns[data.column.index];
          const color = col?.color?.(row);
          if (color) data.cell.styles.textColor = color;
          if (col?.fontStyle) data.cell.styles.fontStyle = col.fontStyle;
          if (col?.align) data.cell.styles.halign = col.align;
        }
      },
      didDrawPage: () => {
        drawHeader();
        drawSummary();
      },
    });

    // --- Footers (page numbers) ---
    const pageCount = doc.getNumberOfPages();
    const footerY = pageH - 10;
    for (let p = 1; p <= pageCount; p++) {
      doc.setPage(p);
      doc.setDrawColor(...RULE);
      doc.setLineWidth(0.3);
      doc.line(MARGIN_X, footerY - 3, pageW - MARGIN_X, footerY - 3);

      doc.setFont("helvetica", "normal");
      doc.setFontSize(8);
      doc.setTextColor(...MUTED);
      const left =
        (opts.brandName ?? "PyFarm") +
        (opts.footerNote ? `  •  ${opts.footerNote}` : "");
      doc.text(left, MARGIN_X, footerY, { baseline: "middle" });
      const right = `Page ${p} of ${pageCount}`;
      doc.text(right, pageW - MARGIN_X, footerY, {
        align: "right",
        baseline: "middle",
      });
      const center = `Generated ${generatedAt.toLocaleString()}`;
      doc.text(center, pageW / 2, footerY, {
        align: "center",
        baseline: "middle",
      });
    }

    opts.customize?.(doc);
    doc.save(filename);
    toast.success(i18n.t('services.pdf.exported', { n: opts.rows.length }));
    opts.onSuccess?.(opts.rows.length);
  } catch (err) {
    console.error("PDF export failed:", err);
    toast.error(i18n.t('services.pdf.failed'));
    opts.onError?.(err);
    throw err;
  }
}
