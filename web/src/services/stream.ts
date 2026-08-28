export const videoStreamUrl =
  import.meta.env.VITE_VIDEO_WS_URL || "ws://localhost:8000/ws/video";

if (!videoStreamUrl) {
  console.warn(
    "Stream URL is not defined. Please set VITE_VIDEO_WS_URL in your .env file.",
  );
}
