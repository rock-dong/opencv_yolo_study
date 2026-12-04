"""Cross-check the course YOLO decoders (app/py/yolo.py) against Ultralytics, in float, on WSL.

  ~/claude_lab_venvs/yolo_export/bin/python host/check_decoders.py

1. YOLOv8 DFL + anchor decode: decode_v8() on the cut ONNX head vs the full ONNX model's own
   Detect output, for every one of the 8400 anchors.
2. YOLOv8 end to end (letterbox, RGB, decode, NMS, unletterbox) vs Ultralytics on the same ONNX file.
3. YOLOv5 toolkit export: outputs already in [0, 1] (sigmoid inside) and the decoded boxes.
The board's int8 results (L07, L12) should agree with these within quantization error.
"""
import sys
import types
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app/py"))
sys.modules["npu"] = types.SimpleNamespace(Npu=None)     # rknnlite exists only on the board
import yolo                                              # noqa: E402
from common import letterbox, unletterbox                # noqa: E402

IMAGE = ROOT / "app/assets/bus.jpg"
bgr = cv2.imread(str(IMAGE))
img, meta = letterbox(bgr, 640)
x = cv2.cvtColor(img, cv2.COLOR_BGR2RGB).astype(np.float32).transpose(2, 0, 1)[None] / 255.0


def run(name):
    s = ort.InferenceSession(str(ROOT / "host/models" / name), providers=["CPUExecutionProvider"])
    return s.run(None, {s.get_inputs()[0].name: x})


def show(tag, dets):
    for x1, y1, x2, y2, score, cid in dets:
        print("  %-5s %4.0f %4.0f %4.0f %4.0f  %.3f  class %d" % (tag, x1, y1, x2, y2, score, cid))


ok = True
full = run("yolov8n.onnx")[0][0]                         # (84, 8400): xywh + 80 class scores
cut = run("yolov8n_cut.onnx")
boxes, scores, cids = yolo.decode_v8(cut, conf=1e-35)    # keep every anchor
xywh = full[:4].T
ref = np.concatenate([xywh[:, :2] - xywh[:, 2:] / 2, xywh[:, :2] + xywh[:, 2:] / 2], 1)
dbox, dscore = np.abs(boxes - ref).max(), np.abs(scores - full[4:].max(0)).max()
# Where all 80 sigmoid scores underflow to the same float32 value, argmax differs only by ties.
diff = cids != full[4:].argmax(0)
low = scores[diff].max() if diff.any() else 0.0
print("1. v8 decode, %d anchors: max box diff %.4f px, max score diff %.1e, class diffs %d (all at score <= %.1e)"
      % (len(boxes), dbox, dscore, diff.sum(), low))
ok &= len(boxes) == full.shape[1] and dbox < 0.01 and dscore < 1e-5 and low < 1e-4

ours = yolo.postprocess(cut, yolo.ZOO["yolov8n"], 0.25, 0.45)
ours[:, :4] = unletterbox(ours[:, :4], meta, bgr.shape)
from ultralytics import YOLO                             # noqa: E402
r = YOLO(str(ROOT / "host/models/yolov8n.onnx"), task="detect")(str(IMAGE), conf=0.25, iou=0.45, imgsz=640,
                                                                 verbose=False)[0]
ultra = np.concatenate([r.boxes.xyxy.numpy(), r.boxes.conf.numpy()[:, None], r.boxes.cls.numpy()[:, None]], 1)
print("2. v8 end to end: ours %d boxes, ultralytics %d boxes" % (len(ours), len(ultra)))
show("ours", ours)
show("ultr", ultra)
if len(ours) == len(ultra):
    a = ours[np.lexsort((ours[:, 0], ours[:, 5]))]
    b = ultra[np.lexsort((ultra[:, 0], ultra[:, 5]))]
    err = np.abs(a - b).max(0)
    print("   max diff: box %.2f px, score %.4f, class %.0f" % (err[:4].max(), err[4], err[5]))
    ok &= err[:4].max() < 1.0 and err[4] < 0.005 and err[5] == 0
else:
    ok = False

v5 = run("yolov5s_relu.onnx")
lo, hi = min(o.min() for o in v5), max(o.max() for o in v5)
d5 = yolo.postprocess(v5, yolo.ZOO["yolov5s"], 0.25, 0.45)
d5[:, :4] = unletterbox(d5[:, :4], meta, bgr.shape)
print("3. v5 outputs %s, value range %.3f .. %.3f (sigmoid inside the model)" % ([o.shape for o in v5], lo, hi))
show("v5", d5)
ok &= lo >= 0 and hi <= 1 and len(d5) > 0

print("RESULT:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
