import express from "express";
import { EngineService } from "../services/engine.service";
import { authenticateAdmin } from "../middlewares/auth.middleware";
const router = express.Router();

router.get("/config", async (req, res) => {
  try {
    res.json(EngineService.getConfig());
  } catch (error) {
    res.status(500).json({ error: "Failed to read engine config" });
  }
});

router.get("/schema", async (req, res) => {
  try {
    res.json(EngineService.getSchema());
  } catch (error) {
    res.status(500).json({ error: "Failed to read engine schema" });
  }
});

router.put("/config", authenticateAdmin, async (req, res) => {
  try {
    const { section, patch } = req.body;

    if (!section || !patch) {
      return res.status(400).json({ error: "section and patch are required" });
    }

    const updated = EngineService.updateConfig(section, patch);
    res.json({ section, config: updated });
  } catch (error: any) {
    const status = /Unknown|must be/.test(error.message) ? 400 : 500;
    res.status(status).json({ error: error.message });
  }
});

router.get("/models", authenticateAdmin, async (req, res) => {
  try {
    res.json(EngineService.getAvailableModels());
  } catch (error) {
    res.status(500).json({ error: "Failed to list models" });
  }
});
export default router;
