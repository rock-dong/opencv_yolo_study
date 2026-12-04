#!/bin/bash
# L05 The RKNN C API: tensors, quantization and where the milliseconds go -- BOARD commands, in page order.
# Copy-paste block by block; read the lab page for what each block means.

# ---- block 1 ----
cd ~/claude-lab/app
make -C c
./build/rknn_info models/yolov8n_cut_rk3566_i8.rknn 50

# ---- block 2 ----
./build/rknn_info models/yolov5s_relu_rk3566_i8.rknn 50
./build/rknn_info models/yolov5s_demo150_rk3566.rknn 50

# ---- block 3 ----
./build/rknn_info models/resnet18_rk3566.rknn 50
