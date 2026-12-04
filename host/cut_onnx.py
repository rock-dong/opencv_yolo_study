"""Cut an ONNX graph at chosen tensors (WSL). rknn-toolkit2 1.5.x segfaults when it cuts
yolov8n itself (load_onnx(outputs=...)), so cut the file first and convert the result.

Example (YOLOv8 head: per scale a 64-ch DFL box tensor and an 80-ch class-logit tensor):
  python host/cut_onnx.py host/models/yolov8n.onnx host/models/yolov8n_cut.onnx --yolov8-head
"""
import argparse

import onnx
from onnx.utils import extract_model


def yolov8_head(model):
    names = {n.output[0] for n in onnx.load(model).graph.node}
    head = [n for n in ("model.22", "model.23") if "/%s/cv2.0/cv2.0.2/Conv_output_0" % n in names]
    if not head:
        raise SystemExit("no YOLOv8-style Detect head (cv2.i.2 / cv3.i.2) found")
    h = head[0]
    return ["/%s/%s.%d/%s.%d.2/Conv_output_0" % (h, cv, i, cv, i) for i in range(3) for cv in ("cv2", "cv3")]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("src")
    p.add_argument("dst")
    p.add_argument("--outputs", nargs="*")
    p.add_argument("--yolov8-head", action="store_true")
    a = p.parse_args()
    outputs = yolov8_head(a.src) if a.yolov8_head else a.outputs
    if not outputs:
        p.error("give --outputs or --yolov8-head")
    extract_model(a.src, a.dst, ["images"], outputs)
    m = onnx.load(a.dst)
    for o in m.graph.output:
        print(o.name, [d.dim_value for d in o.type.tensor_type.shape.dim])


if __name__ == "__main__":
    main()
