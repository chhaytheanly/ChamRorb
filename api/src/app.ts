import express from "express";
import sessionRoutes from "./modules/routes/session.routes";
import authRoutes from "./modules/routes/auth.routes";
import userRoutes from "./modules/routes/user.routes";
import engineRoutes from "./modules/routes/engine.routes";
import stockRoutes from "./modules/routes/stock.routes";
import { printColors } from "./utils/color";

const app = express();

/**
 * To the next maintainer:
 * Changet this into a proper CORS middleware in the production
 * e.g. https://.... in 17 lines
 */

app.use((req, res, next) => {
  res.header("Access-Control-Allow-Origin", "*");
  res.header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS");
  res.header("Access-Control-Allow-Headers", "Content-Type, Authorization");
  if (req.method === "OPTIONS") {
    return res.sendStatus(200);
  }
  return next();
});

app.use(express.json());

const routes = [
  { path: "/auth", router: authRoutes },
  { path: "/users", router: userRoutes },
  { path: "/session", router: sessionRoutes },
  { path: "/engine", router: engineRoutes },
  { path: "/stock", router: stockRoutes },
];

for (const { path, router } of routes) {
  console.log(`${printColors.GREEN}[INFO]: ${printColors.RESET} Routes initialized: ${printColors.BLUE}${path}${printColors.RESET}`);
  app.use(path, router);
}

export default app;