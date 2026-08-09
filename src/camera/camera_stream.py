import threading
import cv2
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import time
from src.state.runtime import RuntimeState

runtime = RuntimeState()

"""
    This script is implemented to stream the camera 
    feed to a web browser using MJPEG format.
    
    ** Noted: Not recommended for production use, as it is not optimized for performance. **
"""

class StreamHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.split("?")[0] != "/stream":
            self.send_error(404)
            return

        self.send_response(200)
        self.send_header(
            "Content-Type", "multipart/x-mixed-replace; boundary=frame"
        )
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()

        boundary = b"--frame\r\n"
        
        try:
            while True:
                frame = runtime.get_latest_frame()
                if frame is None:
                    time.sleep(0.033)
                    continue
                self.wfile.write(boundary)
                self.wfile.write(b"Content-Type: image/jpeg\r\n")
                self.wfile.write(
                    f"Content-Length: {len(frame)}\r\n\r\n".encode()
                )
                self.wfile.write(frame)
                self.wfile.write(b"\r\n")
                time.sleep(0.033)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def log_message(self, *args):
        pass


def start_stream_server(host="0.0.0.0", port=8081):
    server = ThreadingHTTPServer((host, port), StreamHandler)
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    return server
