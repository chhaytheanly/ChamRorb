import { useEffect, useRef } from "react";
import { videoStreamUrl } from "@/services/stream";

type Props = {
  className?: string;
};

const HEADER_SIZE = 8;

export default function VideoWsStream({ className }: Props) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const wsRef = useRef<WebSocket | null>(null);
  const retryRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const retryDelayRef = useRef(1000);
  const aliveRef = useRef(true);
  const pendingRef = useRef<{ ts: number; blob: Blob } | null>(null);
  const decodingRef = useRef(false);
  const statsRef = useRef({ fps: 0, latency: 0, shown: false });
  const overlayRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    aliveRef.current = true;
    const canvas = canvasRef.current;
    const context = canvas?.getContext("2d");

    async function decodeLoop() {
      const stats = statsRef.current;
      const overlay = overlayRef.current;
      let lastRender = performance.now();

      while (aliveRef.current) {
        const item = pendingRef.current;
        if (!item || decodingRef.current) {
          await new Promise((r) => setTimeout(r, 4));
          continue;
        }
        decodingRef.current = true;
        pendingRef.current = null;
        try {
          if (!canvas || !context) continue;
          const bitmap = await createImageBitmap(item.blob);
          if (aliveRef.current) {
            canvas.width = bitmap.width;
            canvas.height = bitmap.height;
            context.drawImage(bitmap, 0, 0);
            const now = performance.now();
            stats.fps = 1000 / (now - lastRender);
            lastRender = now;
            const latMs = Date.now() / 1000 - item.ts;
            stats.latency =
              stats.latency === 0
                ? latMs
                : stats.latency * 0.9 + latMs * 0.1;
            if (!stats.shown && overlay) {
              stats.shown = true;
              overlay.style.display = "block";
            }
            if (overlay && stats.shown) {
              overlay.textContent = `${stats.fps.toFixed(1)} fps  ${stats.latency.toFixed(0)} ms delay`;
            }
          }
          bitmap.close();
        } catch {
          // Ignore malformed frame.
        } finally {
          decodingRef.current = false;
        }
      }
    }

    function onFrame(data: Blob) {
      // Split the 8-byte float64 timestamp header from the JPEG payload.
      let ts = 0;
      try {
        void data.arrayBuffer().then((ab) => {
          const view = new DataView(ab);
          ts = view.getFloat64(0, false);
          pendingRef.current = {
            ts,
            blob: new Blob([ab.slice(HEADER_SIZE)], { type: "image/jpeg" }),
          };
        });
      } catch {
        // ignore
      }
    }

    function connect() {
      if (!aliveRef.current) return;

      const ws = new WebSocket(videoStreamUrl);
      ws.binaryType = "blob";
      wsRef.current = ws;

      ws.onopen = () => {
        retryDelayRef.current = 1000;
        void decodeLoop();
      };

      ws.onmessage = (ev: MessageEvent<Blob>) => {
        if (typeof ev.data === "string") return;
        onFrame(ev.data);
      };

      ws.onclose = () => {
        if (aliveRef.current) {
          retryRef.current = setTimeout(() => {
            retryDelayRef.current = Math.min(retryDelayRef.current * 2, 5000);
            connect();
          }, retryDelayRef.current);
        }
      };

      ws.onerror = () => ws.close();
    }

    if (videoStreamUrl) {
      connect();
    }

    return () => {
      aliveRef.current = false;
      pendingRef.current = null;
      if (retryRef.current) clearTimeout(retryRef.current);
      wsRef.current?.close();
    };
  }, []);

  return (
    <div className={`${className} relative`}>
      <canvas
        ref={canvasRef}
        className="w-full h-full"
        style={{ objectFit: "contain" }}
      />
      <div
        ref={overlayRef}
        style={{ display: "none" }}
        className="absolute bottom-2 right-2 text-[11px] font-mono text-white bg-black/60 px-2 py-0.5 rounded"
      />
    </div>
  );
}
