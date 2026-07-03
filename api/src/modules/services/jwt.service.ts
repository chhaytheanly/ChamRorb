import jwt from "jsonwebtoken";

const JWT_SECRET = process.env.JWT_SECRET!;

export class JwtService {
  generateToken(user: {
    id: string;
    email: string;
    role: string;
  }) {
    return jwt.sign(
      {
        id: user.id,
        email: user.email,
        role: user.role,
      },
      JWT_SECRET,
      {
        expiresIn: "1d",
      }
    );
  }

  verifyToken(token: string) {
    return jwt.verify(token, JWT_SECRET);
  }
}