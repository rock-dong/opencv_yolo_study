#!/bin/bash
# L02 Video files: which decoder path works on this board -- BOARD commands, in page order.
# Copy-paste block by block; read the lab page for what each block means.

# ---- block 1 ----
cd ~/claude-lab/app
python3 py/video_bench.py assets/test.mp4 2>/dev/null | grep -E '^(file|cv-|gst-|ffmpeg-)' 

# ---- block 2 ----
ffmpeg -hide_banner -nostdin -i assets/test.mp4 -frames:v 1 -f null - 2>&1 | grep -E 'h264_rkmpp' 

# ---- block 3 ----
python3 - <<'EOF'
import cv2
pipe = ("filesrc location=assets/test.mp4 ! qtdemux ! h264parse ! video/x-h264,alignment=au ! "
        "mppvideodec width=1280 height=720 ! video/x-raw,format=NV12 ! appsink sync=false")
cap = cv2.VideoCapture(pipe, cv2.CAP_GSTREAMER)
ok, nv12 = cap.read()
bgr = cv2.cvtColor(nv12, cv2.COLOR_YUV2BGR_NV12)
print(nv12.shape, "->", bgr.shape)
EOF
