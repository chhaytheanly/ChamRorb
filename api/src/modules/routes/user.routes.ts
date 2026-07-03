import { Router } from "express";
import { UserController } from "../controllers/user.controller";
import { authenticateAdmin } from "../middlewares/auth.middleware";

const router = Router();
const userController = new UserController();

// Protect all user routes with authenticateAdmin
router.use(authenticateAdmin);

router.get("/", userController.getAllUsers);
router.get("/:id", userController.getUser);
router.delete("/:id", userController.deleteUser);

export default router;
