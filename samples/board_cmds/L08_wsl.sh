#!/bin/bash
# L08 YOLOv8: export, cut the tail, decode DFL boxes -- WSL commands, in page order.
# Copy-paste block by block; read the lab page for what each block means.

# ---- block 1 ----
cd /mnt/d/RockChip/opencv_study/claude_lab/host/models
~/claude_lab_venvs/yolo_export/bin/yolo export model=yolov8n.pt format=onnx opset=12 imgsz=640 simplify=True

# ---- block 2 ----
cd /mnt/d/RockChip/opencv_study/claude_lab
~/claude_lab_venvs/rknn150/bin/python host/cut_onnx.py host/models/yolov8n.onnx host/models/yolov8n_cut.onnx --yolov8-head
~/claude_lab_venvs/rknn150/bin/python host/convert.py host/models/yolov8n_cut.onnx --out app/models/yolov8n_cut_rk3566_i8.rknn
