"""
Offline ONNX export helper.

Requires the optional ``export`` extra (torch, torchvision, ultralytics).
Run this once to produce a fixed-shape, NMS-enabled ONNX that the runtime
OnnxEngine loads with onnxruntime-gpu. It is NOT a runtime dependency.

Examples:
    uv run --extra export python scripts/export_onnx.py --weights models/yolo11s.pt \\
        --imgsz 640 --output models/sota-yolo.onnx
"""
import argparse
import os

from ultralytics import YOLO


def export(weights: str, imgsz: int, output: str, half: bool = True,
           nms: bool = True, dynamic: bool = False, opset: int = 17):
    model = YOLO(weights)

    path = model.export(
        format="onnx",
        imgsz=imgsz,
        dynamic=dynamic,
        half=half,
        nms=nms,
        simplify=True,
        opset=opset,
    )

    if output and path != output:
        os.replace(path, output)
        path = output

    print(f"[export] wrote {path}")
    return path


def main():
    p = argparse.ArgumentParser(description="Export a YOLO model to ONNX for OnnxEngine.")
    p.add_argument("--weights", required=True, help="source .pt weights")
    p.add_argument("--imgsz", type=int, default=640)
    p.add_argument("--output", default="models/sota-yolo.onnx")
    p.add_argument("--no-half", action="store_true", help="keep FP32")
    p.add_argument("--no-nms", action="store_true", help="raw-head export (needs in-engine NMS)")
    p.add_argument("--dynamic", action="store_true", help="dynamic input size")
    p.add_argument("--opset", type=int, default=17)
    args = p.parse_args()

    export(
        weights=args.weights,
        imgsz=args.imgsz,
        output=args.output,
        half=not args.no_half,
        nms=not args.no_nms,
        dynamic=args.dynamic,
        opset=args.opset,
    )


if __name__ == "__main__":
    main()