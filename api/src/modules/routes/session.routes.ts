import express from "express";
import { SessionService } from "../services/session.service";
import { RedisService } from "../services/redis.service";

const router = express.Router();

router.post("/start", async (req, res) => {
  try {
    const { name, operator } = req.body;
    const session = await SessionService.createSession(name, operator);
    
    // Alert the Python engine that a session started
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
    
    // Alert the Python engine that a session stopped
    await RedisService.publishSessionStopped(sessionId);
    
    res.json(session);
  } catch (error) {
    res.status(500).json({ error: "Failed to stop session" });
  }
});

router.get("/:id", async (req, res) => {
  const session = await SessionService.getSession(req.params.id);
  res.json(session);
});

export default router;