import { createClient } from "redis";

import { EventService } from "./event.service";
import { SessionService } from "./session.service";
import { WebSocketService } from "../websocket";
import { printColors } from "../../utils/color";

export class RedisService {
  private static publisher = createClient();
  private static subscriber = createClient();

  private static readonly EVENT_CHANNEL = "counter.events";

  private static readonly CONTROL_CHANNEL = "counter.control";

  static async initialize() {
    this.publisher.on("error", (err) =>
      console.error("Redis Publisher Error:", err)
    );

    this.subscriber.on("error", (err) =>
      console.error("Redis Subscriber Error:", err)
    );

    await this.publisher.connect();
    await this.subscriber.connect();

    console.log(`${printColors.GREEN}[INFO]: ${printColors.RESET} Connected to Redis Pub|Sub channels ${printColors.RESET} ${printColors.BLUE}${this.EVENT_CHANNEL}${printColors.RESET} and ${printColors.BLUE}${this.CONTROL_CHANNEL}${printColors.RESET}`);

    await this.subscriber.subscribe(this.EVENT_CHANNEL, async (message) => {
      try {
        const data = JSON.parse(message);
        WebSocketService.broadcast(data);

        switch (data.type) {
          case "count":
            await SessionService.incrementCount(data.sessionId);

            await EventService.insertCountEvent({
              sessionId: data.sessionId,
              trackId: data.trackId,
              x1: data.x1,
              y1: data.y1,
              x2: data.x2,
              y2: data.y2,
            });
            break;

          case "health":
            await EventService.insertHealth({
              sessionId: data.sessionId,
              fps: data.fps,
              camera: data.camera,
            });
            break;

          default:
            console.warn("Unknown Redis event:", data.type);
        }
      } catch (err) {
        console.error("Error processing Redis message:", err);
      }
    });
  }

  static async publishSessionStarted(
    sessionId: string,
    name: string
  ) {
    const event = {
      type: "session_started",
      sessionId,
      name,
    };

    await this.publisher.publish(
      this.CONTROL_CHANNEL,
      JSON.stringify(event)
    );

    console.log("Published:", event);
  }

  static async publishSessionStopped(sessionId: string) {
    const event = {
      type: "session_stopped",
      sessionId,
    };

    await this.publisher.publish(
      this.CONTROL_CHANNEL,
      JSON.stringify(event)
    );

    console.log("Published:", event);
  }

  static async publishEngineTuned(section: string, patch: Record<string, any>) {
    const event = {
      type: "config_updated",
      section,
      patch,
      timestamp: Date.now(),
    };

    await this.publisher.publish(
      this.CONTROL_CHANNEL,
      JSON.stringify(event)
    );

    console.log("Published engine tune:", event);
  }

  static async close() {
    await this.publisher.quit();
    await this.subscriber.quit();
  }
}