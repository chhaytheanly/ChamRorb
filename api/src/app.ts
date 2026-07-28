import express from "express";
import sessionRoutes from "./modules/routes/session.routes";
import authRoutes from "./modules/routes/auth.routes";
import userRoutes from "./modules/routes/user.routes";
import engineRoutes from "./modules/routes/engine.routes";
import { printColors } from "./utils/color";

const app = express();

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
];

for (const { path, router } of routes) {
  console.log(`${printColors.GREEN}[INFO]: ${printColors.RESET} Routes initialized: ${printColors.BLUE}${path}${printColors.RESET}`);
  app.use(path, router);
}

export default app;