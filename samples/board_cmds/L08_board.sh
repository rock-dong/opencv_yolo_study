#!/bin/bash
# L08 YOLOv8: export, cut the tail, decode DFL boxes -- BOARD commands, in page order.
# Copy-paste block by block; read the lab page for what each block means.

# ---- block 1 ----
cd ~/claude-lab/app
python3 py/detect.py assets/bus.jpg --model yolov8n --out results/l08/bus | grep -E '^objects'
./build/rknn_info models/yolov8n_cut_rk3566_i8.rknn 50 | grep want_float
./build/rknn_info models/yolov5s_relu_rk3566_i8.rknn 50 | grep want_float
