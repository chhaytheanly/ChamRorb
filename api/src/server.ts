import app from "./app";
import http from "http";
import { WebSocketService } from "./modules/websocket";
import { RedisService } from "./modules/services/redis.service";
import { printColors } from "./utils/color";

const PORT = process.env.PORT || 3000;

const server = http.createServer(app);

WebSocketService.initialize(server);

server.listen(PORT, async () => {
    console.log(`${printColors.GREEN}Server is running on ${printColors.RESET} ${printColors.BLUE}http://localhost:${PORT}${printColors.RESET}`);

    await RedisService.initialize();
});