"""Small helpers shared by every lab script (board: Python 3.8, OpenCV 4.2, NumPy 1.17)."""
import argparse
import time
from pathlib import Path

import cv2
import numpy as np

APP = Path(__file__).resolve().parent.parent
ASSETS = APP / "assets"
MODELS = APP / "models"


def load_labels(name="coco80.txt"):
    return [line.strip() for line in (ASSETS / name).read_text().splitlines() if line.strip()]


def probability(text):
    """argparse type for --conf: strictly between 0 and 1 (the decoders use log(p / (1 - p)))."""
    value = float(text)
    if not 0.0 < value < 1.0:
        raise argparse.ArgumentTypeError("%s is not between 0 and 1" % text)
    return value


def letterbox(bgr, size=640, pad=114):
    """Scale the long side to `size`, keep the aspect ratio, pad the rest with gray.
    Returns the padded image plus (scale, pad_x, pad_y) to map boxes back."""
    h, w = bgr.shape[:2]
    scale = min(size / w, size / h)
    nw, nh = int(round(w * scale)), int(round(h * scale))
    px, py = (size - nw) // 2, (size - nh) // 2
    img = bgr if (nw, nh) == (w, h) else cv2.resize(bgr, (nw, nh), interpolation=cv2.INTER_LINEAR)
    out = cv2.copyMakeBorder(img, py, size - nh - py, px, size - nw - px, cv2.BORDER_CONSTANT, value=(pad, pad, pad))
    return out, (scale, px, py)


def unletterbox(boxes, meta, shape):
    """Map Nx4 x1,y1,x2,y2 boxes from the 640x640 model input back to the original frame."""
    scale, px, py = meta
    out = boxes.copy()
    out[:, [0, 2]] = (out[:, [0, 2]] - px) / scale
    out[:, [1, 3]] = (out[:, [1, 3]] - py) / scale
    out[:, [0, 2]] = out[:, [0, 2]].clip(0, shape[1] - 1)
    out[:, [1, 3]] = out[:, [1, 3]].clip(0, shape[0] - 1)
    return out


def color_for(class_id):
    rng = np.random.RandomState(class_id * 7 + 3)
    return tuple(int(c) for c in rng.randint(60, 255, 3))


def draw_detections(bgr, dets, labels):
    for x1, y1, x2, y2, score, cid in dets:
        c = color_for(int(cid))
        p1, p2 = (int(x1), int(y1)), (int(x2), int(y2))
        cv2.rectangle(bgr, p1, p2, c, 2)
        text = "%s %.2f" % (labels[int(cid)], score)
        (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 1)
        ty = max(th + 4, p1[1])
        cv2.rectangle(bgr, (p1[0], ty - th - 4), (p1[0] + tw + 4, ty), c, -1)
        cv2.putText(bgr, text, (p1[0] + 2, ty - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 1, cv2.LINE_AA)
    return bgr


def draw_hud(bgr, lines, origin=(10, 28)):
    x, y = origin
    for line in lines:
        cv2.putText(bgr, line, (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 4, cv2.LINE_AA)
        cv2.putText(bgr, line, (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2, cv2.LINE_AA)
        y += 30
    return bgr


class Stats:
    """Collect per-stage times in milliseconds and print median / P95."""

    def __init__(self):
        self.data = {}

    def add(self, name, ms):
        self.data.setdefault(name, []).append(ms)

    def summary(self, skip=0):
        rows = []
        for name, values in self.data.items():
            v = np.asarray(values[skip:] or values)
            rows.append("%-12s n=%-4d median=%7.2f ms  p95=%7.2f ms" % (name, len(v), np.median(v), np.percentile(v, 95)))
        return "\n".join(rows)


class Clock:
    """t = Clock(); ...; ms = t.lap()  -> milliseconds since the previous lap."""

    def __init__(self):
        self.t = time.perf_counter()

    def lap(self):
        now = time.perf_counter()
        ms = (now - self.t) * 1000.0
        self.t = now
        return ms


class FpsMeter:
    def __init__(self, window=30):
        self.times = []
        self.window = window

    def tick(self):
        self.times.append(time.perf_counter())
        self.times = self.times[-self.window:]
        if len(self.times) < 2:
            return 0.0
        return (len(self.times) - 1) / (self.times[-1] - self.times[0])
