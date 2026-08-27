import type { Request, Response, NextFunction } from "express";
import { JwtService } from "../services/jwt.service";
import type { User } from "../../types/user";

const jwtService = new JwtService();

/**
 * DO NOT PARSE type any in it
 */

export interface AuthenticatedRequest extends Request {
  user?: User;
}

export const authenticate = (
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
    req.user = jwtService.verifyToken(token) as User;
    next();
  } catch (error) {
    res.status(401).json({ message: "Invalid or expired token" });
    return;
  }
};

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
    const decoded = jwtService.verifyToken(token) as User;

    if (typeof decoded.role === "string") {
      if (decoded.role !== "admin") {
        res.status(403).json({ message: "Access denied. Admin role required." });
        return;
      }
    } else if (decoded.role.name !== "admin") {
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
