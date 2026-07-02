import express from "express";
import sessionRoutes from "./modules/routes/session.routes";


const app = express();

app.use(express.json());

app.use("/session", sessionRoutes);

export default app;