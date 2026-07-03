import { WebSocketServer, WebSocket } from "ws";
import { Server } from "http";

export class WebSocketService {
  private static wss: WebSocketServer;

  static initialize(server: Server) {
    this.wss = new WebSocketServer({ server });

    this.wss.on("connection", (ws: WebSocket) => {
      console.log("New WebSocket client connected");
      ws.on("close", () => {
        console.log("WebSocket client disconnected");
      });
    });
    console.log("WebSocket Server initialized");
  }

  static broadcast(event: any) {
    if (!this.wss) return;
    
    const message = JSON.stringify(event);
    this.wss.clients.forEach((client: WebSocket) => {
      if (client.readyState === WebSocket.OPEN) {
        client.send(message);
      }
    });
  }
}
