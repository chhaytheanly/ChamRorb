import prisma from "../prisma";
import bcrypt from "bcryptjs";

/**
 * TODO: Improve this seeding script by separating the constants into json files and adding more data for testing purposes.
 */

const ROLES = [
  { id: "1", name: "admin", description: "Full access to all features" },
  { id: "2", name: "operator", description: "Can view and manage sessions" },
  { id: "3", name: "viewer", description: "Read-only access" },
] as const;

const USERS = [
  {
    username: "chhaytheanly",
    email: "chhaythean@aifarm.io",
    password: "admin123",
    role: "admin",
  },
  {
    username: "tech",
    email: "tech@aifarm.io",
    password: "tech123",
    role: "operator",
  },
  {
    username: "guest",
    email: "guest@aifarm.io",
    password: "guest123",
    role: "viewer",
  },
] as const;

async function seed() {
  console.log("Seeding database...");

  const roleMap: Record<string, string> = {};

  for (const role of ROLES) {
    const created = await prisma.role.upsert({
      where: { name: role.name },
      update: { description: role.description },
      create: { name: role.name, description: role.description },
    });
    roleMap[role.name] = created.id;
    console.log(`  Role "${role.name}" ready (id: ${created.id})`);
  }

  for (const user of USERS) {
    const roleId = roleMap[user.role];
    if (!roleId) {
      console.warn(
        `  Skipping user "${user.username}": role "${user.role}" not found`,
      );
      continue;
    }

    const hashed = await bcrypt.hash(user.password, 10);

    await prisma.user.upsert({
      where: { email: user.email },
      update: { username: user.username, password: hashed, roleId },
      create: {
        username: user.username,
        email: user.email,
        password: hashed,
        roleId,
      },
    });
    console.log(`  User "${user.username}" (${user.email}) ready`);
  }

  console.log("Seed complete.");
}

seed()
  .catch((e) => {
    console.error("Seed failed:", e);
    process.exit(1);
  })
  .finally(() => prisma.$disconnect());
