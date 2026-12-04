"""L01: OpenCV image basics, ending with the exact preprocessing YOLO needs (letterbox).

  python3 py/image_basics.py assets/bus.jpg --out results/l01
Writes: resized.jpg, stretched.jpg, letterbox.jpg, gray.png, edges.png, roi.jpg, drawn.jpg
"""
import argparse
from pathlib import Path

import cv2
import numpy as np

from common import letterbox, unletterbox


def main():
    p = argparse.ArgumentParser()
    p.add_argument("image")
    p.add_argument("--out", default="results/l01")
    a = p.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    save = lambda name, img: cv2.imwrite(str(out / name), img) or print("could not write", name)

    img = cv2.imread(a.image)                       # BGR, uint8, shape (height, width, 3)
    if img is None:
        raise SystemExit("cannot read " + a.image)
    h, w = img.shape[:2]
    print("1 read      shape=%s dtype=%s  (rows=height, cols=width, channels)" % (img.shape, img.dtype))
    print("            pixel at row 100, col 200 (B,G,R) =", img[100, 200].tolist())
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    print("            same pixel after BGR->RGB        =", rgb[100, 200].tolist())

    small = cv2.resize(img, (320, int(round(h * 320 / w))))          # dsize is (width, height)!
    save("resized.jpg", small)
    print("2 resize    keep ratio -> %s" % (small.shape,))

    stretched = cv2.resize(img, (640, 360))
    save("stretched.jpg", stretched)
    boxed, (scale, px, py) = letterbox(stretched, 640)
    save("letterbox.jpg", boxed)
    print("3 letterbox 640x360 -> %s, scale=%.3f pad_x=%d pad_y=%d (gray 114 bars top and bottom)" % (
        boxed.shape, scale, px, py))
    pt = np.array([[100.0, 100.0, 300.0, 200.0]])           # a box found on the 640x640 model input
    print("            model box %s -> original image box %s" % (
        pt[0].tolist(), unletterbox(pt, (scale, px, py), stretched.shape)[0].round(1).tolist()))

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(cv2.GaussianBlur(gray, (5, 5), 0), 60, 140)
    save("gray.png", gray)
    save("edges.png", edges)
    print("4 gray      shape=%s  edges: %d edge pixels" % (gray.shape, cv2.countNonZero(edges)))

    roi = img[h // 4: 3 * h // 4, w // 4: 3 * w // 4]       # numpy slice: rows first, then columns
    save("roi.jpg", roi)
    print("5 roi       img[h/4:3h/4, w/4:3w/4] -> %s (a view: writing to it changes img)" % (roi.shape,))

    drawn = img.copy()
    cv2.rectangle(drawn, (100, 130), (550, 460), (0, 255, 0), 2)        # (x, y) points, BGR colour
    cv2.putText(drawn, "bus?", (100, 120), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 2, cv2.LINE_AA)
    save("drawn.jpg", drawn)
    print("6 draw      rectangle + text on a copy -> drawn.jpg")
    print("saved to", out)


if __name__ == "__main__":
    main()
