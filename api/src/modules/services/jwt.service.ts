import jwt from "jsonwebtoken";
import type { User } from "../../types/user";

const JWT_SECRET = process.env.JWT_SECRET!;

export class JwtService {
  generateToken(user: User) {
    return jwt.sign(
      {
        id: user.id,
        email: user.email,
        role: user.role,
      },
      JWT_SECRET,
      {
        expiresIn: "1d",
      },
    );
  }

  verifyToken(token: string) {
    return jwt.verify(token, JWT_SECRET);
  }
}
