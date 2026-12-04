#!/bin/bash
# L06 Model conversion on WSL: ONNX → quantized RKNN for this runtime -- WSL commands, in page order.
# Copy-paste block by block; read the lab page for what each block means.

# ---- block 1 ----
cd /mnt/d/RockChip/opencv_study/claude_lab
bash host/build_models.sh

# ---- block 2 ----
~/claude_lab_venvs/rknn150/bin/python host/convert.py host/models/yolov5s_relu.onnx --out app/models/yolov5s_relu_rk3566_i8.rknn

# ---- block 3 ----
for f in app/models/*.rknn; do echo "$f v$(od -An -tu4 -j8 -N4 $f)"; done

# ---- block 4 ----
bash host/deploy.sh
