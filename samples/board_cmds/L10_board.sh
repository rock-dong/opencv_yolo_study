#!/bin/bash
# L10 Live camera detection: threads, throughput and latency -- BOARD commands, in page order.
# Copy-paste block by block; read the lab page for what each block means.

# ---- block 1 ----
cd ~/claude-lab/app
for w in 1 2 3; do python3 py/detect.py /dev/video0 --workers $w --seconds 8 | grep -E '^(frames|throughput|npu_ms|latency)'; done

# ---- block 2 ----
python3 py/detect.py /dev/video9 --workers 2 --seconds 8 | grep -E '^(source|frames|throughput|npu_ms|latency)' 

# ---- block 3 ----
cd ~/claude-lab/app
python3 py/detect.py /dev/video0 --workers 2 --show            # q or Esc quits, space pauses
python3 py/detect.py /dev/video0 --workers 2 --show --fullscreen --classes person

# ---- block 4 ----
python3 py/detect.py /dev/video0 --workers 2 --seconds 8 --record results/l10/camera.mp4 --out results/l10/camera | grep -E '^(frames|throughput)'
ffprobe -v error -show_entries stream=nb_frames,avg_frame_rate,width,height -of compact results/l10/camera.mp4
