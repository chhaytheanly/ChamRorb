import express from "express";
import sessionRoutes from "./modules/routes/session.routes";
import authRoutes from "./modules/routes/auth.routes";
import userRoutes from "./modules/routes/user.routes";
import engineRoutes from "./modules/routes/engine.routes";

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

app.use("/auth", authRoutes);
app.use("/users", userRoutes);
app.use("/session", sessionRoutes);
app.use("/engine", engineRoutes);

export default app;