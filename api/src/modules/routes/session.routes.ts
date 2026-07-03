import express from "express";
import { SessionService } from "../services/session.service";
import { RedisService } from "../services/redis.service";

const router = express.Router();

router.get("/", async (req, res) => {
  try {
    const sessions = await SessionService.listSessions();
    res.json(sessions);
  } catch (error) {
    res.status(500).json({ error: "Failed to list sessions" });
  }
});

router.post("/start", async (req, res) => {
  try {
    const { name, operator } = req.body;
    const session = await SessionService.createSession(name, operator);
    
    await RedisService.publishSessionStarted(session.id, session.name);
    
    res.json(session);
  } catch (error) {
    res.status(500).json({ error: "Failed to start session" });
  }
});

router.post("/stop", async (req, res) => {
  try {
    const { sessionId } = req.body;
    const session = await SessionService.stopSession(sessionId);

    await RedisService.publishSessionStopped(sessionId);
    
    res.json(session);
  } catch (error) {
    res.status(500).json({ error: "Failed to stop session" });
  }
});

router.get("/:id", async (req, res) => {
  try {
    const session = await SessionService.getSession(req.params.id);
    if (!session) {
      return res.status(404).json({ error: "Session not found" });
    }
    return res.json(session);
  } catch (error) {
    return res.status(500).json({ error: "Failed to get session" });
  }
});

router.delete("/:id", async (req, res) => {
  try {
    await SessionService.deleteSession(req.params.id);
    res.json({ success: true });
  } catch (error) {
    res.status(500).json({ error: "Failed to delete session" });
  }
});

export default router;