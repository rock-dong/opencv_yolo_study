"""YOLO post-processing for the RK3566 models in app/models.

Two families:
  * YOLOv5 (anchor based): 3 outputs (1, 255, H, W); 255 = 3 anchors x (4 box + 1 object + 80 classes).
  * YOLOv8 (anchor free, cut head): 6 outputs; per scale a (1, 64, H, W) DFL box tensor
    (4 sides x 16 bins) and a (1, 80, H, W) class-logit tensor.
A decoder must match how the model was exported (for example whether sigmoid is inside the model).
"""
import cv2
import numpy as np

from common import MODELS, letterbox, unletterbox
from npu import Npu

# name -> file + decoder settings. The decoder is a pair with the export.
ZOO = {
    "yolov5s": dict(file="yolov5s_relu_rk3566_i8.rknn", kind="v5", sigmoid_in_model=True),
    "yolov5s-demo": dict(file="yolov5s_demo150_rk3566.rknn", kind="v5", sigmoid_in_model=False),
    "yolov8n": dict(file="yolov8n_cut_rk3566_i8.rknn", kind="v8"),
}

V5_ANCHORS = (((10, 13), (16, 30), (33, 23)),
              ((30, 61), (62, 45), (59, 119)),
              ((116, 90), (156, 198), (373, 326)))


def sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


def logit(p):
    return float(np.log(p / (1.0 - p)))


def decode_v5(outs, conf, sigmoid_in_model, size=640):
    boxes, scores, classes = [], [], []
    for out, anchors in zip(outs, V5_ANCHORS):
        _, _, h, w = out.shape
        stride = size // h
        p = out.reshape(3, 85, h, w)
        obj = p[:, 4]
        # Filter on the raw value first: cheaper than a sigmoid over all 3*H*W cells.
        thr = conf if sigmoid_in_model else logit(conf)
        a, y, x = np.nonzero(obj >= thr)
        if a.size == 0:
            continue
        sel = p[a, :, y, x]                      # (n, 85)
        if not sigmoid_in_model:
            sel = sigmoid(sel)
        cid = sel[:, 5:].argmax(1)
        score = sel[:, 4] * sel[np.arange(len(sel)), 5 + cid]
        keep = score >= conf
        if not keep.any():
            continue
        sel, cid, score, a, y, x = sel[keep], cid[keep], score[keep], a[keep], y[keep], x[keep]
        xy = (sel[:, 0:2] * 2 - 0.5 + np.stack([x, y], 1)) * stride
        wh = (sel[:, 2:4] * 2) ** 2 * np.asarray(anchors, np.float32)[a]
        boxes.append(np.concatenate([xy - wh / 2, xy + wh / 2], 1))
        scores.append(score)
        classes.append(cid)
    return _stack(boxes, scores, classes)


def decode_v8(outs, conf, size=640):
    boxes, scores, classes = [], [], []
    thr = logit(conf)
    bins = np.arange(16, dtype=np.float32)
    for i in range(0, len(outs), 2):
        box, cls = outs[i], outs[i + 1]
        _, nc, h, w = cls.shape
        stride = size // h
        cls = cls.reshape(nc, h * w)
        best = cls.max(0)
        idx = np.nonzero(best >= thr)[0]           # logit test == sigmoid(score) >= conf
        if idx.size == 0:
            continue
        cid = cls[:, idx].argmax(0)
        score = sigmoid(best[idx])
        d = box.reshape(4, 16, h * w)[:, :, idx]   # DFL: 16-bin distribution per side
        d = np.exp(d - d.max(1, keepdims=True))
        d = (d / d.sum(1, keepdims=True) * bins[None, :, None]).sum(1)   # (4, n) expected distance
        ax = idx % w + 0.5
        ay = idx // w + 0.5
        xyxy = np.stack([ax - d[0], ay - d[1], ax + d[2], ay + d[3]], 1) * stride
        boxes.append(xyxy)
        scores.append(score)
        classes.append(cid)
    return _stack(boxes, scores, classes)


def _stack(boxes, scores, classes):
    if not boxes:
        return np.zeros((0, 4), np.float32), np.zeros(0, np.float32), np.zeros(0, np.int64)
    return np.concatenate(boxes), np.concatenate(scores), np.concatenate(classes)


def nms(boxes, scores, iou):
    """Plain greedy non-maximum suppression; returns kept indices, best first."""
    order = scores.argsort()[::-1]
    area = (boxes[:, 2] - boxes[:, 0]) * (boxes[:, 3] - boxes[:, 1])
    keep = []
    while order.size:
        i = order[0]
        keep.append(i)
        rest = order[1:]
        xx1 = np.maximum(boxes[i, 0], boxes[rest, 0])
        yy1 = np.maximum(boxes[i, 1], boxes[rest, 1])
        xx2 = np.minimum(boxes[i, 2], boxes[rest, 2])
        yy2 = np.minimum(boxes[i, 3], boxes[rest, 3])
        inter = np.clip(xx2 - xx1, 0, None) * np.clip(yy2 - yy1, 0, None)
        overlap = inter / (area[i] + area[rest] - inter + 1e-6)
        order = rest[overlap <= iou]
    return np.asarray(keep, np.int64)


def postprocess(outs, spec, conf=0.25, iou=0.45, classes=None):
    if spec["kind"] == "v5":
        boxes, scores, cids = decode_v5(outs, conf, spec["sigmoid_in_model"])
    else:
        boxes, scores, cids = decode_v8(outs, conf)
    if classes is not None and len(cids):
        m = np.isin(cids, list(classes))
        boxes, scores, cids = boxes[m], scores[m], cids[m]
    if not len(scores):
        return np.zeros((0, 6), np.float32)
    # Class-aware NMS in one call: shift every class to its own region of the plane.
    keep = nms(boxes + (cids * 4096)[:, None], scores, iou)
    return np.concatenate([boxes[keep], scores[keep, None], cids[keep, None]], 1).astype(np.float32)


class Detector:
    """frame (BGR) -> letterbox -> RGB -> NPU -> decode -> NMS -> boxes in frame pixels."""

    def __init__(self, name="yolov8n", conf=0.25, iou=0.45, classes=None):
        if name not in ZOO:
            raise ValueError("unknown model %s, choose from %s" % (name, ", ".join(ZOO)))
        self.name, self.spec = name, ZOO[name]
        self.conf, self.iou, self.classes = conf, iou, classes
        self.npu = Npu(MODELS / self.spec["file"])

    def prepare(self, bgr):
        img, meta = letterbox(bgr, 640)
        return cv2.cvtColor(img, cv2.COLOR_BGR2RGB), meta   # the model was converted for RGB input

    def infer(self, rgb):
        return self.npu.run(rgb)

    def post(self, outs, meta, shape):
        dets = postprocess(outs, self.spec, self.conf, self.iou, self.classes)
        if len(dets):
            dets[:, :4] = unletterbox(dets[:, :4], meta, shape)
        return dets

    def __call__(self, bgr):
        rgb, meta = self.prepare(bgr)
        return self.post(self.infer(rgb), meta, bgr.shape)

    def close(self):
        self.npu.close()
