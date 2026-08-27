import prisma from "../../db/prisma";
import type {
  CreateProductInput,
  RecordMoveInput,
  UpdateProductInput,
} from "../../types/user";

export class StockService {
  static async listProducts() {
    return prisma.product.findMany({
      orderBy: { name: "asc" },
    });
  }

  static async getProduct(productId: string) {
    return prisma.product.findUnique({
      where: { id: productId },
    });
  }

  static async createProduct(input: CreateProductInput) {
    return prisma.product.create({
      data: {
        sku: input.sku,
        name: input.name,
        unit: input.unit ?? "pcs",
        minStock: input.minStock ?? 0,
      },
    });
  }

  static async updateProduct(productId: string, input: UpdateProductInput) {
    return prisma.product.update({
      where: { id: productId },
      data: input,
    });
  }

  static async deleteProduct(productId: string) {
    return prisma.product.delete({
      where: { id: productId },
    });
  }

  static async recordMove(input: RecordMoveInput) {
    if (!Number.isInteger(input.quantity) || input.quantity <= 0) {
      throw new Error("Quantity must be a positive integer");
    }

    return prisma.$transaction(async (tx) => {
      const product = await tx.product.findUnique({
        where: { id: input.productId },
      });

      if (!product) {
        throw new Error("Product not found");
      }

      if (input.type === "OUT" && product.currentStock < input.quantity) {
        throw new Error(
          `Insufficient stock: available ${product.currentStock}, requested ${input.quantity}`,
        );
      }

      const move = await tx.stockMove.create({
        data: {
          productId: input.productId,
          type: input.type,
          quantity: input.quantity,
          source: input.source ?? "manual",
          reason: input.reason,
          operatorId: input.operatorId,
          sessionId: input.sessionId,
        },
      });

      const updated = await tx.product.update({
        where: { id: input.productId },
        data: {
          currentStock:
            input.type === "IN"
              ? { increment: input.quantity }
              : { decrement: input.quantity },
        },
      });

      return { ...move, product: updated };
    });
  }

  static async listMoves(filters: {
    productId?: string;
    type?: string;
    from?: Date;
    to?: Date;
    take?: number;
  }) {
    return prisma.stockMove.findMany({
      where: {
        ...(filters.productId ? { productId: filters.productId } : {}),
        ...(filters.type ? { type: filters.type } : {}),
        ...(filters.from || filters.to
          ? {
              timestamp: {
                ...(filters.from ? { gte: filters.from } : {}),
                ...(filters.to ? { lte: filters.to } : {}),
              },
            }
          : {}),
      },
      include: {
        product: { select: { id: true, sku: true, name: true, unit: true } },
      },
      orderBy: { timestamp: "desc" },
      take: filters.take ?? 500,
    });
  }
}
