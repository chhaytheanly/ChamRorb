import ast
import ctypes
import os
import platform
import site
import sys
from typing import List, Optional

import numpy as np
import onnxruntime as ort
import cv2

from .base import BaseEngine


class ONNXEngine(BaseEngine):

    @classmethod
    def _nvidia_lib_dirs(cls) -> List[str]:
        dirs = []
        seen = set()
        candidates = list(sys.path)
        cuda_home = os.environ.get("CUDA_HOME") or os.environ.get("CUDA_PATH")
        if cuda_home:
            candidates.append(os.path.join(cuda_home, "lib64"))
        candidates.append("/usr/local/cuda/lib64")
        candidates.append("/usr/lib/x86_64-linux-gnu")
        for entry in candidates:
            base = os.path.join(entry, "nvidia") if os.path.basename(entry) != "nvidia" else entry
            if not os.path.isdir(base):
                if os.path.isdir(entry):
                    base = entry
                else:
                    continue
            try:
                pkgs = os.listdir(base)
            except OSError:
                continue
            for pkg in pkgs:
                libdir = os.path.join(base, pkg, "lib")
                if os.path.isdir(libdir) and libdir not in seen:
                    seen.add(libdir)
                    dirs.append(libdir)
        return dirs

    @classmethod
    def _preload_nvidia_libs(cls) -> bool:

        loaded_any = False
        for d in cls._nvidia_lib_dirs():
            try:
                files = sorted(os.listdir(d))
            except OSError:
                continue
            for fname in files:
                if not (fname.endswith(".so") or ".so." in fname):
                    continue
                try:
                    ctypes.CDLL(os.path.join(d, fname))
                    loaded_any = True
                except OSError:
                    pass
        return loaded_any

    @classmethod
    def _lib_loadable(cls, name: str) -> bool:
        try:
            ctypes.CDLL(name)
            return True
        except OSError:
            pass
        for d in cls._nvidia_lib_dirs():
            cand = os.path.join(d, name)
            if os.path.exists(cand):
                try:
                    ctypes.CDLL(cand)
                    return True
                except OSError:
                    return False
        return False

    @classmethod
    def _build_providers(cls, device: str) -> List:
        if "cpu" in device:
            return ["CPUExecutionProvider"]

        machine = platform.machine()
        candidates = []
        if machine == "aarch64":
            candidates.append("TensorrtExecutionProvider")
        candidates.append("CUDAExecutionProvider")

        key_lib = {
            "CUDAExecutionProvider": "libcublasLt.so.12",
            "TensorrtExecutionProvider": "libnvinfer.so.8",
        }

        usable = [
            ep for ep in candidates if cls._lib_loadable(key_lib[ep])
        ]

        if not usable:
            return ["CPUExecutionProvider"]
        return usable + ["CPUExecutionProvider"]

    def __init__(self, model_path, **kwargs):
        requested_device = kwargs.get("device", "cpu")
        self.device = requested_device

        self.conf = kwargs.get("confidence", 0.6)
        self.iou = kwargs.get("iou_threshold", 0.45)
        self.img_size = kwargs.get("img_size", 640)
        self.max_det = kwargs.get("max_det", 300)

        self._preload_nvidia_libs()
        providers = self._build_providers(requested_device)

        device_id = 0
        if ":" in requested_device:
            try:
                device_id = int(requested_device.split(":")[-1])
            except ValueError:
                device_id = 0
        providers = [
            (ep, {"device_id": device_id}) if isinstance(ep, str) and ep != "CPUExecutionProvider" else ep
            for ep in providers
        ]

        so = ort.SessionOptions()
        so.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL

        try:
            self.session = ort.InferenceSession(
                model_path, sess_options=so, providers=providers
            )
        except Exception:
            self.session = ort.InferenceSession(
                model_path, sess_options=so, providers=["CPUExecutionProvider"]
            )
            active = self.session.get_providers()
            print(
                f"[ONNXEngine] WARNING: requested device '{requested_device}' "
                f"unavailable, falling back to CPU. Active providers: {active}"
            )

        self.input_name = self.session.get_inputs()[0].name
        self.output_names = [o.name for o in self.session.get_outputs()]

        self._infer_input_shape()

        names = kwargs.get("names", None)
        if names is None:
            names = self._load_names_from_metadata()
        if names is None:
            self._names = {}
        elif isinstance(names, dict):
            self._names = {int(k): str(v) for k, v in names.items()}
        elif isinstance(names, (list, tuple)):
            self._names = {i: str(n) for i, n in enumerate(names)}
        else:
            self._names = {}

    def _load_names_from_metadata(self) -> Optional[dict]:
        """Read class names from the ONNX model metadata (Ultralytics exports)."""
        try:
            meta = self.session.get_modelmeta().custom_metadata_map
            raw = meta.get("names")
            if raw:
                parsed = ast.literal_eval(raw)
                if isinstance(parsed, dict):
                    return {int(k): str(v) for k, v in parsed.items()}
        except Exception:
            pass
        return None

        print(f"[ONNXEngine] Using providers: {self.session.get_providers()}")

    def _infer_input_shape(self):
        shape = self.session.get_inputs()[0].shape
        if len(shape) >= 4 and isinstance(shape[2], int) and isinstance(shape[3], int):
            self.input_h, self.input_w = shape[2], shape[3]
            self.dynamic_size = False
        else:
            self.input_h = self.input_w = self.img_size
            self.dynamic_size = True

    @property
    def names(self) -> dict:
        if self._names:
            return dict(self._names)
        return {}

    def _preprocess(self, frame: np.ndarray) -> np.ndarray:
        if frame.dtype != np.float32:
            frame = frame.astype(np.float32)
            
        if frame.ndim == 3 and frame.shape[2] == 3:
            rgb = frame[:, :, ::-1]
        else:
            rgb = frame

        h, w = rgb.shape[:2]
        if self.dynamic_size or (h != self.input_h or w != self.input_w):
            rgb = cv2.resize(
                rgb, (self.input_w, self.input_h), interpolation=cv2.INTER_LINEAR
            )

        rgb = rgb / 255.0
        blob = rgb.transpose(2, 0, 1)[np.newaxis, ...].astype(np.float32)
        return blob

    @staticmethod
    def _sigmoid(x: np.ndarray) -> np.ndarray:
        return 1.0 / (1.0 + np.exp(-x))

    def _decode(self, output: np.ndarray) -> tuple:
        pred = output[0]
        if pred.shape[0] < pred.shape[1]:
            pred = pred.T
        boxes_xywh = pred[:, :4]
        cls = pred[:, 4:]
        scores = self._sigmoid(cls)
        labels = np.argmax(scores, axis=1)
        confs = scores[np.arange(scores.shape[0]), labels]

        mask = confs >= self.conf
        boxes_xywh = boxes_xywh[mask]
        confs = confs[mask]
        labels = labels[mask]

        if boxes_xywh.shape[0] == 0:
            return (
                np.zeros((0, 4), dtype=np.float32),
                np.zeros((0,), dtype=np.float32),
                np.zeros((0,), dtype=np.int64),
            )

        cx, cy, w, h = boxes_xywh[:, 0], boxes_xywh[:, 1], boxes_xywh[:, 2], boxes_xywh[:, 3]
        x1 = cx - w / 2
        y1 = cy - h / 2
        x2 = cx + w / 2
        y2 = cy + h / 2
        xyxy = np.stack([x1, y1, x2, y2], axis=1).astype(np.float32)

        keep = cv2.dnn.NMSBoxes(
            bboxes=xyxy.tolist(),
            scores=confs.tolist(),
            score_threshold=float(self.conf),
            nms_threshold=float(self.iou),
        )
        if len(keep) > 0:
            keep = np.array(keep).reshape(-1)
            xyxy = xyxy[keep]
            confs = confs[keep]
            labels = labels[keep]

        if xyxy.shape[0] > self.max_det:
            order = np.argsort(-confs)[: self.max_det]
            xyxy = xyxy[order]
            confs = confs[order]
            labels = labels[order]

        return xyxy, confs.astype(np.float32), labels.astype(np.int64)

    def infer(self, frame: np.ndarray):
        if frame.ndim == 4:
            all_boxes, all_conf, all_cls = [], [], []
            for tile in frame:
                blob = self._preprocess(tile)
                out = self.session.run(self.output_names, {self.input_name: blob})
                xyxy, confs, labels = self._decode(out[0])
                all_boxes.append(xyxy)
                all_conf.append(confs)
                all_cls.append(labels)
                
            if len(all_boxes) == 0:
                return np.zeros((0, 4), dtype=np.float32), np.zeros((0,), dtype=np.float32), np.zeros((0,), dtype=np.int64)
            return np.concatenate(all_boxes), np.concatenate(all_conf), np.concatenate(all_cls)

        blob = self._preprocess(frame)
        out = self.session.run(self.output_names, {self.input_name: blob})
        return self._decode(out[0])

    def set_conf(self, value: float):
        self.conf = float(value)

    def set_iou(self, value: float):
        self.iou = float(value)

    def set_img_size(self, value: int):
        self.img_size = int(value)
        if self.dynamic_size:
            self.input_h = self.input_w = int(value)
