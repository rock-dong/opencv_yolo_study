#!/bin/bash
# L06 Model conversion on WSL: ONNX → quantized RKNN for this runtime -- BOARD commands, in page order.
# Copy-paste block by block; read the lab page for what each block means.

# ---- block 1 ----
cd ~/claude-lab/app
./build/rknn_info models/yolov5s_relu_rk3566_i8.rknn 10 | head -4
