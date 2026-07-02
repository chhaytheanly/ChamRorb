import app from "./app";
import http from "http";
import { WebSocketService } from "./modules/websocket";
import { RedisService } from "./modules/services/redis.service";

const PORT = process.env.PORT || 3000;

const server = http.createServer(app);

// Initialize WebSockets
WebSocketService.initialize(server);

server.listen(PORT, async () => {
    console.log(`Server is running on http://localhost:${PORT}`);
    
    // Initialize Redis connection
    await RedisService.initialize();
});