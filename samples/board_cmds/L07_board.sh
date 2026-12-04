#!/bin/bash
# L07 YOLOv5 on a photo: anchors, sigmoid, thresholds and NMS -- BOARD commands, in page order.
# Copy-paste block by block; read the lab page for what each block means.

# ---- block 1 ----
cd ~/claude-lab/app
for m in yolov5s yolov5s-demo yolov8n; do python3 py/detect.py assets/bus.jpg --model $m --out results/l07/$m | grep -E '^(objects|npu_ms)'; done

# ---- block 2 ----
cat results/l07/yolov8n/boxes.csv

# ---- block 3 ----
for c in 0.25 0.5 0.75; do python3 py/detect.py assets/bus.jpg --model yolov5s --conf $c --out results/l07/conf$c | grep '^objects'; done
python3 py/detect.py assets/bus.jpg --model yolov8n --classes person --out results/l07/person | grep '^objects' 
