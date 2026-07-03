import prisma from "../../db/prisma";


export class EventService {

  static async insertCountEvent(data: {
    sessionId: string;
    trackId: number;
    x1?: number;
    y1?: number;
    x2?: number;
    y2?: number;
  }) {
    return prisma.countEvent.create({
      data: {
        sessionId: data.sessionId,
        trackId: data.trackId,
        eventType: "count",
        x1: data.x1,
        y1: data.y1,
        x2: data.x2,
        y2: data.y2
      }
    });
  }

  static async insertHealth(data: {
    sessionId?: string;
    fps: number;
    camera: boolean;
  }) {
    return prisma.systemHealth.create({
      data
    });
  }
}