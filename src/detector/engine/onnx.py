import numpy as np
import onnxruntime as ort

from .base import BaseEngine
from src.detector.preprocess.preprocess import OnnxPreprocessor
from src.detector.preprocess.postprocess import OnnxPostprocessor

class OnnxEngine(BaseEngine):

    @classmethod
    def _build_providers(cls, device: str):
        if "cpu" in device:
            return ["CPUExecutionProvider"]

        device_id = 0
        if ":" in device:
            try:
                device_id = int(device.split(":")[-1])
            except ValueError:
                device_id = 0

        available = set(ort.get_available_providers())
        if "CUDAExecutionProvider" not in available:
            raise RuntimeError(
                "onnxruntime was not built with CUDAExecutionProvider; "
                "cannot use device '%s'. Install onnxruntime-gpu." % device
            )

        providers = [
            ("CUDAExecutionProvider", {"device_id": device_id}),
            "CPUExecutionProvider",
        ]
        
        if "TensorrtExecutionProvider" in available:
            providers.insert(
                0,
                (
                    "TensorrtExecutionProvider",
                    {
                        "device_id": device_id,
                        "trt_fp16_enable": True, 
                    },
                ),
            )
        return providers

    def __init__(self, model_path, **kwargs):
        requested_device = kwargs.get("device", "cuda:0")
        self.device = requested_device

        self.conf = kwargs.get("confidence", 0.6)
        self.iou = kwargs.get("iou_threshold", 0.45)
        self.img_size = kwargs.get("img_size", 640)
        self.model_type = kwargs.get("model_type", "auto")
        self.max_det = kwargs.get("max_det", 300)
        self.use_grayscale = kwargs.get("use_grayscale", False)

        providers = self._build_providers(requested_device)

        so = ort.SessionOptions()
        so.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL

        try:
            self.session = ort.InferenceSession(
                model_path, sess_options=so, providers=providers
            )
        except Exception as e:
            err_msg = str(e).lower()
            if "provider" in err_msg or "cuda" in err_msg or "tensorrt" in err_msg or "fail" in err_msg:
                self.session = ort.InferenceSession(
                    model_path, sess_options=so, providers=["CPUExecutionProvider"]
                )
                print(
                    "[OnnxEngine] WARNING: requested device '%s' unavailable, "
                    "falling back to CPU. Active providers: %s"
                    % (requested_device, self.session.get_providers())
                )
            else:
                raise e

        self.input_name = self.session.get_inputs()[0].name
        self._infer_input_shape()
        
        self.preprocessor = OnnxPreprocessor(self.input_h, self.input_w, self.dynamic_size, use_grayscale=self.use_grayscale)
        self.postprocessor = OnnxPostprocessor(self.conf, self.iou, self.max_det)
        
        self._names = self._load_names_from_metadata()
        self.model_type = self._detect_model_type()
        self.preprocessor.model_type = self.model_type
        self._is_e2e = self._check_end2end()

    def _detect_model_type(self) -> str:
        if self.model_type != "auto":
            return self.model_type
        try:
            metadata = self.session.get_modelmeta().custom_metadata_map
            head = metadata.get("head", "").lower()
            description = metadata.get("description", "").lower()
            if "rtdetr" in head or "rtdetr" in description or "rt-detr" in description:
                return "rtdetr"
        except Exception:
            pass
        return "yolo"

    def _load_names_from_metadata(self) -> dict:
        try:
            meta = self.session.get_modelmeta().custom_metadata_map
            raw = meta.get("names")
            if raw:
                import ast
                parsed = ast.literal_eval(raw)
                if isinstance(parsed, dict):
                    return {int(k): str(v) for k, v in parsed.items()}
        except Exception:
            pass
        return {}

    def _infer_input_shape(self):
        shape = self.session.get_inputs()[0].shape
        if len(shape) >= 4 and isinstance(shape[2], int) and isinstance(shape[3], int):
            self.input_h, self.input_w = shape[2], shape[3]
            self.dynamic_size = False
        else:
            self.input_h = self.input_w = self.img_size
            self.dynamic_size = True

    def _check_end2end(self) -> bool:
        try:
            metadata = self.session.get_modelmeta().custom_metadata_map
            if metadata.get("end2end", "").lower() == "true":
                return True

            output_shape = self.session.get_outputs()[0].shape
            return len(output_shape) == 3 and output_shape[-1] == 6
        except Exception:
            return False

    @property
    def names(self) -> dict:
        return dict(self._names) if self._names else {}

    def infer(self, frame: np.ndarray):
        if self.model_type == "rtdetr":
            decode_func = lambda output: self.postprocessor.decode_rtdetr(
                output, self.input_w, self.input_h
            )
        else:
            decode_func = self.postprocessor.decode_end2end if self._is_e2e else self.postprocessor.decode
        
        input_shape = self.session.get_inputs()[0].shape
        supports_batching = (len(input_shape) == 4 and not isinstance(input_shape[0], int))

        if frame.ndim == 4:
            if supports_batching and frame.shape[0] > 1:
                blobs, transform_params = [], []
                for tile in frame:
                    blob, scale, pad_x, pad_y = self.preprocessor(tile)
                    blobs.append(blob)
                    transform_params.append((scale, pad_x, pad_y))
                
                batch_blob = np.concatenate(blobs, axis=0)
                out = self.session.run(None, {self.input_name: batch_blob})
                
                all_boxes, all_conf, all_cls = [], [], []
                batch_out = out[0]
                for i in range(batch_out.shape[0]):
                    xyxy, confs, labels = decode_func([batch_out[i]])
                    scale, pad_x, pad_y = transform_params[i]
                    xyxy = self.preprocessor.unletterbox(xyxy, scale, pad_x, pad_y)
                    all_boxes.append(xyxy)
                    all_conf.append(confs)
                    all_cls.append(labels)
            else:
                all_boxes, all_conf, all_cls = [], [], []
                for tile in frame:
                    blob, scale, pad_x, pad_y = self.preprocessor(tile)
                    out = self.session.run(None, {self.input_name: blob})
                    xyxy, confs, labels = decode_func(out)
                    xyxy = self.preprocessor.unletterbox(xyxy, scale, pad_x, pad_y)
                    all_boxes.append(xyxy)
                    all_conf.append(confs)
                    all_cls.append(labels)

            if not all_boxes:
                return (
                    np.zeros((0, 4), dtype=np.float32),
                    np.zeros((0,), dtype=np.float32),
                    np.zeros((0,), dtype=np.int64),
                )
            return (
                np.concatenate(all_boxes),
                np.concatenate(all_conf),
                np.concatenate(all_cls),
            )

        blob, scale, pad_x, pad_y = self.preprocessor(frame)
        out = self.session.run(None, {self.input_name: blob})
        xyxy, confs, labels = decode_func(out)
        xyxy = self.preprocessor.unletterbox(xyxy, scale, pad_x, pad_y)
        return xyxy, confs, labels

    def set_conf(self, value: float):
        self.conf = float(value)
        self.postprocessor.conf = self.conf

    def set_iou(self, value: float):
        self.iou = float(value)
        self.postprocessor.iou = self.iou

    def set_img_size(self, value: int):
        self.img_size = int(value)
        if self.dynamic_size:
            self.input_h = self.input_w = int(value)
            self.preprocessor.update_size(self.input_h, self.input_w)
