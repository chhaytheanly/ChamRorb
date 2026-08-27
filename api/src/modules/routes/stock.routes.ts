import express from "express";
import { StockService } from "../services/stock.service";
import { WebSocketService } from "../websocket";
import { authenticate } from "../middlewares/auth.middleware";
import type { AuthenticatedRequest } from "../middlewares/auth.middleware";

const router = express.Router();

router.get("/products", async (_req, res) => {
  try {
    const products = await StockService.listProducts();
    res.json(products);
  } catch (error) {
    res.status(500).json({ error: "Failed to list products" });
  }
});

router.get("/products/:id", async (req, res) => {
  try {
    const product = await StockService.getProduct(req.params.id as string);
    if (!product) {
      return res.status(404).json({ error: "Product not found" });
    }
    return res.json(product);
  } catch (error) {
    return res.status(500).json({ error: "Failed to get product" });
  }
});

router.post("/products", authenticate, async (req, res) => {
  try {
    const { sku, name, unit, minStock } = req.body;
    if (!sku || !name) {
      return res.status(400).json({ error: "sku and name are required" });
    }
    const product = await StockService.createProduct({
      sku,
      name,
      unit,
      minStock,
    });
    WebSocketService.broadcast({
      type: "stock_updated",
      productId: product.id,
    });
    res.json(product);
  } catch (error: any) {
    if (error?.code === "P2002") {
      return res.status(409).json({ error: "SKU already exists" });
    }
    return res.status(500).json({ error: "Failed to create product" });
  }
});

router.put("/products/:id", authenticate, async (req, res) => {
  try {
    const { sku, name, unit, minStock } = req.body;
    const product = await StockService.updateProduct(req.params.id as string, {
      sku,
      name,
      unit,
      minStock,
    });
    WebSocketService.broadcast({
      type: "stock_updated",
      productId: product.id,
    });
    res.json(product);
  } catch (error: any) {
    if (error?.code === "P2002") {
      return res.status(409).json({ error: "SKU already exists" });
    }
    if (error?.code === "P2025") {
      return res.status(404).json({ error: "Product not found" });
    }
    return res.status(500).json({ error: "Failed to update product" });
  }
});

router.delete("/products/:id", authenticate, async (req, res) => {
  try {
    await StockService.deleteProduct(req.params.id as string);
    WebSocketService.broadcast({ type: "stock_updated" });
    res.json({ success: true });
  } catch (error) {
    res.status(500).json({ error: "Failed to delete product" });
  }
});

router.post("/in", authenticate, async (req: AuthenticatedRequest, res) => {
  try {
    const { productId, quantity, reason } = req.body;
    if (!productId || !quantity) {
      return res
        .status(400)
        .json({ error: "productId and quantity are required" });
    }
    const move = await StockService.recordMove({
      productId,
      type: "IN",
      quantity: Number(quantity),
      reason,
      operatorId: req.user?.id,
    });
    WebSocketService.broadcast({
      type: "stock_updated",
      productId,
      moveType: "IN",
      quantity: move.quantity,
    });
    res.json(move);
  } catch (error: any) {
    res
      .status(400)
      .json({ error: error.message ?? "Failed to record stock in" });
  }
});

router.post("/out", authenticate, async (req: AuthenticatedRequest, res) => {
  try {
    const { productId, quantity, reason } = req.body;
    if (!productId || !quantity) {
      return res
        .status(400)
        .json({ error: "productId and quantity are required" });
    }
    const move = await StockService.recordMove({
      productId,
      type: "OUT",
      quantity: Number(quantity),
      reason,
      operatorId: req.user?.id,
    });
    WebSocketService.broadcast({
      type: "stock_updated",
      productId,
      moveType: "OUT",
      quantity: move.quantity,
    });
    res.json(move);
  } catch (error: any) {
    res
      .status(400)
      .json({ error: error.message ?? "Failed to record stock out" });
  }
});

router.get("/moves", async (req, res) => {
  try {
    const { productId, type, from, to, take } = req.query;
    const moves = await StockService.listMoves({
      productId: productId as string | undefined,
      type: type as string | undefined,
      from: from ? new Date(String(from)) : undefined,
      to: to ? new Date(String(to)) : undefined,
      take: take ? Number(take) : undefined,
    });
    res.json(moves);
  } catch (error) {
    res.status(500).json({ error: "Failed to list stock moves" });
  }
});

export default router;
