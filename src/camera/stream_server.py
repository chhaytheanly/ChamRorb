import asyncio
import logging
import struct
import threading
import time

import websockets

from src.state.runtime import RuntimeState

logger = logging.getLogger("app")

WS_HOST = "0.0.0.0"
WS_PORT = 8000
WS_PATH = "/ws/video"
HEADER_FMT = ">d"
HEADER_SIZE = struct.calcsize(HEADER_FMT)

_ACTIVE_SERVERS: list["VideoStreamServer"] = []


class VideoStreamServer:

    def __init__(self, runtime: RuntimeState, host: str = WS_HOST, port: int = WS_PORT):
        self.runtime = runtime
        self.host = host
        self.port = port
        self._clients: set[tuple[websockets.ServerConnection, asyncio.Task]] = set()
        self._stop = asyncio.Event()
        self._loop: asyncio.AbstractEventLoop | None = None
        self._server_thread: threading.Thread | None = None
        self._reader_thread: threading.Thread | None = None

    def start(self):
        if self._server_thread is not None and self._server_thread.is_alive():
            return

        self._loop = asyncio.new_event_loop()

        def run_loop():
            asyncio.set_event_loop(self._loop)
            self._loop.run_until_complete(self._serve())

        self._server_thread = threading.Thread(
            target=run_loop, daemon=True, name="video-ws"
        )
        self._server_thread.start()

        self._reader_thread = threading.Thread(
            target=self._reader_pump, daemon=True, name="video-reader"
        )
        self._reader_thread.start()

        _ACTIVE_SERVERS.append(self)

    async def _serve(self):
        async with websockets.serve(
            self._handler,
            self.host,
            self.port,
            max_size=None,
            compression=None,
            ping_interval=20,
            ping_timeout=20,
        ):
            logger.info(
                "Video WebSocket server listening on ws://%s:%d%s",
                self.host,
                self.port,
                WS_PATH,
            )
            try:
                await self._stop.wait()
            finally:
                for _, task in list(self._clients):
                    task.cancel()
                for ws, _ in list(self._clients):
                    await ws.close()

    async def _handler(self, ws: websockets.ServerConnection):
        path = ws.request.path
        if path.split("?")[0] != WS_PATH:
            await ws.close(code=1008, reason="not found")
            return

        queue: "asyncio.Queue[bytes]" = asyncio.Queue(maxsize=1)
        ws._client_queue = queue
        consumer = asyncio.create_task(self._consume(ws, queue))
        self._clients.add((ws, consumer))
        logger.info(
            "Video client connected: %s (clients=%d)",
            ws.remote_address,
            len(self._clients),
        )
        try:
            await ws.wait_closed()
        finally:
            self._clients.discard((ws, consumer))
            consumer.cancel()
            logger.info("Video client disconnected (clients=%d)", len(self._clients))

    async def _consume(
        self, ws: websockets.ServerConnection, queue: "asyncio.Queue[bytes]"
    ):
        try:
            while not self._stop.is_set():
                frame = await queue.get()
                if frame is None:
                    break
                await ws.send(frame)
        except websockets.exceptions.ConnectionClosed:
            pass

    def _reader_pump(self):
        loop = self._loop
        seen = None

        while True:
            if loop is None or self._stop.is_set():
                return
            frame = self.runtime.wait_for_new_stream_frame(seen, timeout=0.1)
            if frame is None:
                continue
            if self._stop.is_set():
                return
            seen = frame
            try:
                loop.call_soon_threadsafe(self._dispatch, frame, list(self._clients))
            except RuntimeError:
                return

    def _dispatch(self, frame: bytes, clients):
        ts = time.time()
        payload = struct.pack(HEADER_FMT, ts) + frame
        for client, _ in clients:
            try:
                queue = getattr(client, "_client_queue", None)
                if queue is None:
                    continue
                if queue.full():
                    try:
                        queue.get_nowait()
                    except asyncio.QueueEmpty:
                        pass
                queue.put_nowait(payload)
            except Exception:
                pass

    def client_count(self) -> int:
        return len(self._clients)

    def stop(self):
        if self._loop is not None:
            self._loop.call_soon_threadsafe(self._stop.set)
        if self._server_thread is not None:
            self._server_thread.join(timeout=2.0)
        if self._reader_thread is not None:
            self._reader_thread.join(timeout=2.0)
        try:
            _ACTIVE_SERVERS.remove(self)
        except ValueError:
            pass
