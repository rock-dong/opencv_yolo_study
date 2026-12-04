#!/bin/bash
# WSL: rebuild every course model from its source (L06, L08). Run from claude_lab/:
#   bash host/build_models.sh
# Output goes to app/models/. Needs host/setup_venvs.sh first.
set -euo pipefail
cd "$(dirname "$0")/.."
V=~/claude_lab_venvs
TK=/mnt/d/RockChip/1-Doc/extendCode/AI/npu/rknn-toolkit2/rknn-toolkit2-1.5.2.tar.gz
AI=/mnt/d/RockChip/1-Doc/extendCode/AI/lubancat_ai_manual_code_20260921
mkdir -p host/models host/calib app/models

# calibration images for INT8: the 20 COCO photos from the LubanCat AI archive
[ -n "$(ls host/calib/*.jpg 2>/dev/null)" ] || cp "$AI"/example/datasets/COCO/subset/*.jpg host/calib/

# 1 YOLOv5s (Rockchip's export: ReLU activations, sigmoid inside the model) from the local toolkit tarball
[ -f host/models/yolov5s_relu.onnx ] || tar xzf "$TK" -O rknn-toolkit2-1.5.2/examples/onnx/yolov5/yolov5s_relu.onnx > host/models/yolov5s_relu.onnx
$V/rknn150/bin/python host/convert.py host/models/yolov5s_relu.onnx --out app/models/yolov5s_relu_rk3566_i8.rknn

# 2 YOLOv8n: official ultralytics export -> cut the Detect head -> convert
if [ ! -f host/models/yolov8n.onnx ]; then
    (cd host/models && $V/yolo_export/bin/yolo export model=yolov8n.pt format=onnx opset=12 imgsz=640 simplify=True)
fi
$V/rknn150/bin/python host/cut_onnx.py host/models/yolov8n.onnx host/models/yolov8n_cut.onnx --yolov8-head
$V/rknn150/bin/python host/convert.py host/models/yolov8n_cut.onnx --out app/models/yolov8n_cut_rk3566_i8.rknn

# 3 the vendor's rknpu2 1.5.0 YOLOv5s demo model (sigmoid NOT in the model) and ResNet18 for L04
cp "$AI"/dev_env/rknpu2/rknn_yolov5_demo/model/RK3566_RK3568/yolov5s-640-640.rknn app/models/yolov5s_demo150_rk3566.rknn
[ -f app/models/resnet18_rk3566.rknn ] || curl -sSL -o app/models/resnet18_rk3566.rknn \
    https://github.com/rockchip-linux/rknn-toolkit2/raw/v1.5.0/rknn_toolkit_lite2/examples/inference_with_lite/resnet18_for_rk3566_rk3568.rknn

for f in app/models/*.rknn; do
    printf '%-45s RKNN format v%d\n' "$f" "$(od -An -tu4 -j8 -N4 "$f")"
done
