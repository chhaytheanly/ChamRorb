import http from "http";
import { WebSocketService } from "./modules/websocket";
import { RedisService } from "./modules/services/redis.service";
import { printColors } from "./utils/color";

class Server {
  constructor() {}

  async start() {
    const PORT = process.env.PORT || 3000;

    console.log(
      `${printColors.YELLOW}            =============================== ${printColors.RESET}`,
    );
    console.log(
      `${printColors.YELLOW}           ||  API Server is starting...  || ${printColors.RESET}`,
    );
    console.log(
      `${printColors.YELLOW}            =============================== ${printColors.RESET}`,
    );

    const { default: app } = await import("./app");

    const server = http.createServer(app);

    WebSocketService.initialize(server);

    console.log(
      `${printColors.GREEN}[INFO]: ${printColors.RESET} Server is running on ${printColors.RESET} ${printColors.BLUE}http://localhost:${PORT}${printColors.RESET}`,
    );

    server.listen(PORT, async () => {
      await RedisService.initialize();
    });
  }
}

export const server = new Server();
