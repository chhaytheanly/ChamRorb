import type { Request, Response, NextFunction } from "express";
import { JwtService } from "../services/jwt.service";

const jwtService = new JwtService();

export interface AuthenticatedRequest extends Request {
  user?: any;
}

export const authenticateAdmin = (
  req: AuthenticatedRequest,
  res: Response,
  next: NextFunction
): void => {
  const authHeader = req.headers.authorization as string | undefined;

  if (!authHeader || !authHeader.startsWith("Bearer ")) {
    res.status(401).json({ message: "Authentication required" });
    return;
  }

  const token = authHeader.split(" ")[1];
  if (!token) {
    res.status(401).json({ message: "Token missing" });
    return;
  }

  try {
    const decoded = jwtService.verifyToken(token) as any;

    if (decoded.role !== "admin") {
      res.status(403).json({ message: "Access denied. Admin role required." });
      return;
    }

    req.user = decoded;
    next();
  } catch (error) {
    res.status(401).json({ message: "Invalid or expired token" });
    return;
  }
};
