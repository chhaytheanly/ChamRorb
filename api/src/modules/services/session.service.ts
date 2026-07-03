import prisma from "../../db/prisma";


export class SessionService {
  
  static async createSession(name: string, operator: string) {
    return prisma.session.create({
      data: {
        name,
        operator,
      }
    });
  }

  static async stopSession(sessionId: string) {
    return prisma.session.update({
      where: { id: sessionId },
      data: {
        status: "stopped",
        endTime: new Date()
      }
    });
  }

  static async incrementCount(sessionId: string) {
    return prisma.session.update({
      where: { id: sessionId },
      data: {
        totalCount: {
          increment: 1
        }
      }
    });
  }

  static async getSession(sessionId: string) {
    return prisma.session.findUnique({
      where: { id: sessionId },
      include: {
        events: {
          orderBy: { timestamp: "desc" },
          take: 500,
        },
        health: {
          orderBy: { timestamp: "desc" },
          take: 200,
        },
      }
    });
  }

  static async listSessions() {
    return prisma.session.findMany({
      orderBy: { startTime: "desc" },
    });
  }

  static async deleteSession(sessionId: string) {
    return prisma.session.delete({
      where: { id: sessionId },
    });
  }
}