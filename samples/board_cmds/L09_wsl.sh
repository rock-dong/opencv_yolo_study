#!/bin/bash
# L09 MP4 files and live streams: decode, detect, record, re-stream -- WSL commands, in page order.
# Copy-paste block by block; read the lab page for what each block means.

# ---- block 1 ----
cd /mnt/d/RockChip/opencv_study/claude_lab
timeout 10 bash host/push_stream.sh            # app/assets/test_live.mp4 -> udp://192.168.3.45:5000
