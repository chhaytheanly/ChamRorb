import torch
import torchvision
from torchvision.transforms import v2 as T
from torchvision.models.detection import fasterrcnn_resnet50_fpn_v2

import numpy as np

from .base import BaseEngine

class FasterRCNNEngine(BaseEngine):

    def __init__(self, model_path, **kwargs):
        requested_device = kwargs.get("device", "cuda:0")
        if "cuda" in requested_device and not torch.cuda.is_available():
            self.device = "cpu"
        else:
            self.device = requested_device
            
        self.conf = kwargs.get("confidence", 0.6)
        self.iou = kwargs.get("iou_threshold", 0.45)
        
        self.model = fasterrcnn_resnet50_fpn_v2(weights=None, num_classes=2)
        
        checkpoint = torch.load(model_path, map_location=self.device)

        if isinstance(checkpoint, dict) and 'model_state_dict' in checkpoint:
            self.model.load_state_dict(checkpoint['model_state_dict'])
        elif isinstance(checkpoint, dict) and 'state_dict' in checkpoint:
            self.model.load_state_dict(checkpoint['state_dict'])
        else:
            self.model.load_state_dict(checkpoint)
            
        self.model.to(self.device)
        self.model.eval()
        
        self.transforms = T.Compose([
            T.ToImage(),
            T.ToDtype(torch.float32, scale=True),
            T.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])

    @torch.no_grad()
    def infer(self, frame: np.ndarray):
        if isinstance(frame, np.ndarray):
            frame_rgb = frame[:, :, ::-1].copy()
            x = self.transforms(frame_rgb).to(self.device)
        else:
            x = self.transforms(frame).to(self.device)
            
        x = x.unsqueeze(0)

        predictions = self.model(x)[0]
        
        boxes = predictions["boxes"]
        scores = predictions["scores"]
        labels = predictions["labels"]
        
        mask = scores >= self.conf
        boxes = boxes[mask]
        scores = scores[mask]
        labels = labels[mask]
     
        keep = torchvision.ops.nms(boxes, scores, self.iou)
        boxes = boxes[keep]
        scores = scores[keep]
        labels = labels[keep]
        
        boxes_np = boxes.cpu().numpy()
        scores_np = scores.cpu().numpy()
        labels_np = labels.cpu().numpy() - 1
        
        return boxes_np, scores_np, labels_np

    def set_conf(self, value: float):
        self.conf = float(value)

    def set_iou(self, value: float):
        self.iou = float(value)
        
    def set_img_size(self, value: int):
        pass
