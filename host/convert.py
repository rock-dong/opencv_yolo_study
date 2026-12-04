"""Convert an ONNX model to an RK3566 .rknn file with rknn-toolkit2 1.5.0 (run in WSL).

Use toolkit 1.5.0: the board runtime librknnrt 1.5.0 only loads RKNN format v4 files; toolkit 1.5.2 and
newer write v6 ("Invalid RKNN model version 6" on the board).

Example:
  ~/claude_lab_venvs/rknn150/bin/python host/convert.py host/models/yolov5s_relu.onnx \
      --out app/models/yolov5s_relu_rk3566_i8.rknn
"""
import argparse
import os
import sys
from pathlib import Path

from rknn.api import RKNN

HERE = Path(__file__).resolve().parent


def make_dataset(folder, limit):
    images = sorted(p for p in Path(folder).glob("*.jpg"))[:limit]
    if not images:
        sys.exit("no calibration images in %s" % folder)
    listing = HERE / "build" / "dataset.txt"
    listing.parent.mkdir(exist_ok=True)
    listing.write_text("".join("%s\n" % p.resolve() for p in images))
    return str(listing), len(images)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("onnx")
    p.add_argument("--out", required=True)
    p.add_argument("--target", default="rk3566")
    p.add_argument("--quant", choices=["i8", "fp"], default="i8")
    p.add_argument("--calib", default=str(HERE / "calib"), help="folder of .jpg images for INT8 calibration")
    p.add_argument("--calib-count", type=int, default=20)
    p.add_argument("--outputs", nargs="*", help="cut the graph: ONNX tensor names to use as model outputs")
    p.add_argument("--size", type=int, default=640, help="square input size (only used with --outputs)")
    p.add_argument("--verbose", action="store_true")
    a = p.parse_args()

    rknn = RKNN(verbose=a.verbose)
    # RGB uint8 in, the NPU divides by 255 itself; the board passes raw RGB bytes.
    rknn.config(mean_values=[[0, 0, 0]], std_values=[[255, 255, 255]],
                target_platform=a.target, quantized_algorithm="normal")
    kw = {}
    if a.outputs:
        kw = dict(inputs=["images"], input_size_list=[[1, 3, a.size, a.size]], outputs=a.outputs)
    if rknn.load_onnx(model=a.onnx, **kw) != 0:
        sys.exit("load_onnx failed")
    dataset, n = (None, 0)
    if a.quant == "i8":
        dataset, n = make_dataset(a.calib, a.calib_count)
    print("--> build quant=%s calibration_images=%d" % (a.quant, n))
    if rknn.build(do_quantization=a.quant == "i8", dataset=dataset) != 0:
        sys.exit("build failed")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    if rknn.export_rknn(a.out) != 0:
        sys.exit("export failed")
    print("--> wrote", a.out, os.path.getsize(a.out), "bytes")
    rknn.release()


if __name__ == "__main__":
    main()
