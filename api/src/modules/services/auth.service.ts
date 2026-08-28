import bcrypt from "bcryptjs";
import { JwtService } from "./jwt.service";
import prisma from "../../db/prisma";

const jwtService = new JwtService();

export class AuthService {
  async login(email: string, password: string) {
    const user = await prisma.user.findUnique({
      where: { email },
      include: {
        role: true,
      },
    });

    if (!user) {
      throw new Error("Invalid credentials");
    }

    const valid = await bcrypt.compare(password, user.password);

    if (!valid) {
      throw new Error("Invalid credentials");
    }

    if (user.role.name !== "admin") {
      throw new Error("Access denied");
    }

    return jwtService.generateToken({
      id: user.id,
      email: user.email,
      role: user.role.name,
    } as any);
  }
}