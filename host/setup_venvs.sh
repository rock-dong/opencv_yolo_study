#!/bin/bash
# WSL (Ubuntu 20.04, Python 3.8): create the three Python environments used by the course.
# No sudo: virtualenv comes from pip --user. Re-running is safe (existing venvs are kept).
#
#   bash host/setup_venvs.sh
#
#   rknn150      rknn-toolkit2 1.5.0 + its pinned deps -> models for the board's librknnrt 1.5.0 (format v4)
#   yolo_export  torch 2.4.1 CPU + ultralytics + onnx  -> export YOLOv8 .pt to ONNX
#   tools        imageio-ffmpeg (static ffmpeg 4.2)    -> push a live stream to the board (L09)
set -euo pipefail
V=~/claude_lab_venvs
WORK=~/claude_lab_work
mkdir -p "$V" "$WORK/tk150"
pip3 install --user -q virtualenv
VE=~/.local/bin/virtualenv

if [ ! -x "$V/rknn150/bin/python" ]; then
    B=https://github.com/rockchip-linux/rknn-toolkit2/raw/v1.5.0
    W=rknn_toolkit2-1.5.0+1fa95b5c-cp38-cp38-linux_x86_64.whl
    [ -f "$WORK/tk150/$W" ] || curl -sSL -o "$WORK/tk150/$W" "$B/packages/$W"
    echo "f4af6ff0b4bf703dc7585c6f2f9a47db27b6ef6ab1ddc277e03a1ebf764651c4  $WORK/tk150/$W" | sha256sum -c -
    "$VE" -q -p python3.8 "$V/rknn150"
    # pins from rknn-toolkit2 v1.5.0 doc/requirements_cp38-1.5.0.txt (torch/tensorflow are only needed
    # for PyTorch/TF models; this course converts ONNX only)
    "$V/rknn150/bin/pip" install -q numpy==1.19.5 protobuf==3.12.2 flatbuffers==1.12 requests==2.27.1 \
        psutil==5.9.0 ruamel.yaml==0.17.4 scipy==1.5.4 tqdm==4.64.0 opencv-python==4.5.5.64 \
        fast-histogram==0.11 onnx==1.10.0 onnxoptimizer==0.2.7 onnxruntime==1.10.0
    "$V/rknn150/bin/pip" install -q --no-deps "$WORK/tk150/$W"
fi
"$V/rknn150/bin/python" -c "from rknn.api import RKNN; RKNN()" 2>&1 | head -1

if [ ! -x "$V/yolo_export/bin/python" ]; then
    "$VE" -q -p python3.8 "$V/yolo_export"
    "$V/yolo_export/bin/pip" install -q torch==2.4.1 torchvision==0.19.1 --index-url https://download.pytorch.org/whl/cpu
    "$V/yolo_export/bin/pip" install -q ultralytics onnx==1.14.0
fi
"$V/yolo_export/bin/python" -c "import torch, ultralytics; print('torch', torch.__version__, 'ultralytics', ultralytics.__version__)"

if [ ! -x "$V/tools/bin/ffmpeg" ]; then
    "$VE" -q -p python3.8 "$V/tools"
    "$V/tools/bin/pip" install -q imageio-ffmpeg
    ln -sf "$("$V/tools/bin/python" -c 'import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())')" "$V/tools/bin/ffmpeg"
fi
"$V/tools/bin/ffmpeg" -hide_banner -version | head -1
