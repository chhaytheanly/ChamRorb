import fs from "fs";
import path from "path";
import { parse, stringify } from "yaml";
import { RedisService } from "./redis.service";

const CONFIG_DIR =
  process.env.CONFIG_DIR || path.resolve(process.cwd(), "..", "src/configs");
const MODELS_DIR = path.resolve(process.cwd(), "..", "models");

type FieldRule = {
  type: "number" | "int" | "string" | "bool" | "object";
  min?: number;
  max?: number;
  enum?: string[];
};

const CONFIG_SCHEMA: Record<string, Record<string, FieldRule>> = {
  detector: {
    model: { type: "string" },
    engine: {
      type: "string",
      enum: ["onnx", "tensorrt", "ultralytics", "fasterrcnn"],
    },
    device: { type: "string" },
    model_type: { type: "string", enum: ["auto", "yolo", "rtdetr"] },
    task: { type: "string", enum: ["detect", "obb"] },
    confidence: { type: "number", min: 0, max: 1 },
    iou_threshold: { type: "number", min: 0, max: 1 },
    img_size: { type: "int", min: 1 },
    max_det: { type: "int", min: 1 },
    min_area: { type: "number", min: 0 },
    max_aspect: { type: "number", min: 0 },
    infer_width: { type: "int", min: 0 },
    infer_every: { type: "int", min: 1 },
    use_grayscale: { type: "bool" },
    use_downscale: { type: "bool" },
    enable_tiling: { type: "bool" },
    tile_overlap_ratio: { type: "number", min: 0, max: 1 },
    tta_enabled: { type: "bool" },
    multi_scale: { type: "bool" },
  },
  tracker: {
    track_activation: { type: "number", min: 0, max: 1 },
    lost_track_buffer: { type: "int", min: 0 },
    minimum_matching_threshold: { type: "number", min: 0, max: 1 },
    frame_rate: { type: "int", min: 1 },
  },
  counter: {
    mode: { type: "string", enum: ["line", "polygon", "zone"] },
    min_track_frames: { type: "int", min: 1 },
    line: { type: "object" },
    polygon: { type: "object" },
  },
  camera: {
    width: { type: "int", min: 1 },
    height: { type: "int", min: 1 },
    fps: { type: "int", min: 1 },
    auto_exposure: { type: "bool" },
    auto_white_balance: { type: "bool" },
    exposure: { type: "number" },
    gain: { type: "number" },
    warmup_frames: { type: "int", min: 0 },
  },
};

const SECTION_FILES: Record<string, string> = {
  detector: "detector.yaml",
  tracker: "tracker.yaml",
  counter: "counter.yaml",
  camera: "camera.yaml",
};

export class EngineService {
  static getConfig() {
    const config: Record<string, any> = {};
    for (const [section, file] of Object.entries(SECTION_FILES)) {
      const filePath = path.join(CONFIG_DIR, file);
      if (fs.existsSync(filePath)) {
        config[section] = parse(fs.readFileSync(filePath, "utf8"));
      }
    }
    return config;
  }

  static getSchema() {
    const schema = { ...CONFIG_SCHEMA };
    if (fs.existsSync(MODELS_DIR)) {
      const files = fs.readdirSync(MODELS_DIR);
      const extensions = [".pt", ".onnx", ".pth", ".bin", ".h5", ".pb"];
      const modelFiles = files.filter((file) =>
        extensions.some((ext) => file.toLowerCase().endsWith(ext)),
      );

      if (modelFiles.length > 0 && schema.detector?.model) {
        schema.detector.model.enum = modelFiles.sort();
      }
    }
    return schema;
  }

  static getAvailableModels() {
    if (!fs.existsSync(MODELS_DIR)) return [];

    const files = fs.readdirSync(MODELS_DIR);
    const extensions = [".pt", ".onnx", ".pth", ".bin", ".h5", ".pb"];
    const modelFiles = files.filter((file) =>
      extensions.some((ext) => file.toLowerCase().endsWith(ext)),
    );

    return modelFiles.sort();
  }

  static updateConfig(section: string, patch: Record<string, any>) {
    if (!section || !SECTION_FILES[section]) {
      throw new Error(`Unknown config section: ${section}`);
    }
    if (!patch || typeof patch !== "object") {
      throw new Error("Patch must be an object");
    }

    EngineService.validatePatch(section, patch);

    const filePath = path.join(CONFIG_DIR, SECTION_FILES[section]);
    const current = parse(fs.readFileSync(filePath, "utf8"));
    const merged = EngineService.deepMerge(current, patch);

    fs.writeFileSync(filePath, stringify(merged), "utf8");

    RedisService.publishEngineTuned(section, patch).catch((err) =>
      console.error("Failed to publish engine tune:", err),
    );

    return merged;
  }

  private static validatePatch(section: string, patch: Record<string, any>) {
    const rules = CONFIG_SCHEMA[section]!;
    for (const [key, value] of Object.entries(patch)) {
      const rule = rules[key];
      if (!rule) {
        throw new Error(`Unknown field '${key}' in section '${section}'`);
      }
      if (rule.type === "object") continue;

      if (value === null || value === undefined) continue;

      if (rule.type === "number" || rule.type === "int") {
        if (typeof value !== "number" || Number.isNaN(value)) {
          throw new Error(`Field '${key}' must be a number`);
        }
        if (rule.type === "int" && !Number.isInteger(value)) {
          throw new Error(`Field '${key}' must be an integer`);
        }
        if (rule.min !== undefined && value < rule.min) {
          throw new Error(`Field '${key}' must be >= ${rule.min}`);
        }
        if (rule.max !== undefined && value > rule.max) {
          throw new Error(`Field '${key}' must be <= ${rule.max}`);
        }
      } else if (rule.type === "string") {
        if (typeof value !== "string") {
          throw new Error(`Field '${key}' must be a string`);
        }
        if (rule.enum && !rule.enum.includes(value)) {
          throw new Error(
            `Field '${key}' must be one of: ${rule.enum.join(", ")}`,
          );
        }
      } else if (rule.type === "bool") {
        if (typeof value !== "boolean") {
          throw new Error(`Field '${key}' must be a boolean`);
        }
      }
    }
  }

  private static deepMerge(target: any, source: any): any {
    for (const [key, value] of Object.entries(source)) {
      if (
        value &&
        typeof value === "object" &&
        !Array.isArray(value) &&
        target[key] &&
        typeof target[key] === "object" &&
        !Array.isArray(target[key])
      ) {
        target[key] = EngineService.deepMerge(target[key], value);
      } else {
        target[key] = value;
      }
    }
    return target;
  }
}
