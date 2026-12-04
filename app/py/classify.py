"""L04: first NPU program with RKNNLite: ResNet18 image classification + timing.

  python3 py/classify.py assets/space_shuttle_224.jpg
  python3 py/classify.py assets/bus.jpg --runs 100
"""
import argparse
import time

import cv2
import numpy as np

from common import MODELS, load_labels
from npu import Npu, model_file_version


def main():
    p = argparse.ArgumentParser()
    p.add_argument("image")
    p.add_argument("--model", default=str(MODELS / "resnet18_rk3566.rknn"))
    p.add_argument("--runs", type=int, default=50)
    a = p.parse_args()
    labels = load_labels("imagenet1000.txt")

    print("model file %s, RKNN format v%d" % (a.model, model_file_version(a.model)))
    img = cv2.imread(a.image)
    if img is None:
        raise SystemExit("cannot read " + a.image)
    rgb = cv2.cvtColor(cv2.resize(img, (224, 224)), cv2.COLOR_BGR2RGB)   # model input: 224x224 RGB uint8

    with Npu(a.model) as npu:
        logits = npu.run(rgb)[0].reshape(-1)                          # (1000,) float32
        prob = np.exp(logits - logits.max())
        prob /= prob.sum()
        print("top-5 for %s:" % a.image)
        for i in prob.argsort()[::-1][:5]:
            print("  %5.1f%%  %4d  %s" % (prob[i] * 100, i, labels[i]))
        times = []
        for k in range(a.runs + 5):
            t = time.perf_counter()
            npu.run(rgb)
            if k >= 5:
                times.append((time.perf_counter() - t) * 1000)
        print("RKNNLite.inference: n=%d median %.2f ms, p95 %.2f ms" % (
            len(times), np.median(times), np.percentile(times, 95)))


if __name__ == "__main__":
    main()
