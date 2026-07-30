import { WebSocketServer, WebSocket } from "ws";
import { Server } from "http";
import { printColors } from "../utils/color"; 

export class WebSocketService {
  private static wss: WebSocketServer;

  static initialize(server: Server) {
    this.wss = new WebSocketServer({ server });

    this.wss.on("connection", (ws: WebSocket) => {
      console.log(`${printColors.GREEN}[INFO]: ${printColors.RESET} WebSocket client connected`);
      ws.on("close", () => {
        console.log(`${printColors.RED}[ERROR]: ${printColors.RESET} WebSocket client disconnected`);
      });
    });
    console.log(`${printColors.GREEN}[INFO]: ${printColors.RESET} WebSocket server initialized on ${printColors.BLUE}ws://localhost${printColors.RESET}`);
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
