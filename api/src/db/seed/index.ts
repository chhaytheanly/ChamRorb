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

const PRODUCTS = [
  {
    sku: "FAS-001",
    name: "Hex Bolt M8x25",
    unit: "pcs",
    minStock: 500,
    currentStock: 2000,
  },
  {
    sku: "FAS-002",
    name: "Hex Nut M8",
    unit: "pcs",
    minStock: 1000,
    currentStock: 5000,
  },
  {
    sku: "FAS-003",
    name: "Flat Washer M8",
    unit: "pcs",
    minStock: 1000,
    currentStock: 10000,
  },
  {
    sku: "FAS-004",
    name: "Socket Head Cap Screw M6x20",
    unit: "pcs",
    minStock: 300,
    currentStock: 1200,
  },
  {
    sku: "FAS-005",
    name: "Spring Washer M6",
    unit: "pcs",
    minStock: 500,
    currentStock: 2500,
  },
  {
    sku: "FAS-006",
    name: "Nylon Insert Lock Nut M10",
    unit: "pcs",
    minStock: 200,
    currentStock: 800,
  },
  {
    sku: "FAS-007",
    name: "Threaded Rod M12x1000",
    unit: "pcs",
    minStock: 50,
    currentStock: 150,
  },
  {
    sku: "FAS-008",
    name: "Carriage Bolt M10x50",
    unit: "pcs",
    minStock: 200,
    currentStock: 600,
  },
  {
    sku: "FAS-009",
    name: "Wood Screw 5x40",
    unit: "pcs",
    minStock: 1000,
    currentStock: 3000,
  },
  {
    sku: "FAS-010",
    name: "Self-Tapping Screw 4.2x16",
    unit: "pcs",
    minStock: 1000,
    currentStock: 5000,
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

  for (const product of PRODUCTS) {
    await prisma.product.upsert({
      where: { sku: product.sku },
      update: {
        name: product.name,
        unit: product.unit,
        minStock: product.minStock,
        currentStock: product.currentStock,
      },
      create: {
        sku: product.sku,
        name: product.name,
        unit: product.unit,
        minStock: product.minStock,
        currentStock: product.currentStock,
      },
    });
    console.log(`  Product "${product.name}" (${product.sku}) ready`);
  }

  console.log("Seed complete.");
}

seed()
  .catch((e) => {
    console.error("Seed failed:", e);
    process.exit(1);
  })
  .finally(() => prisma.$disconnect());
