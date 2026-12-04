#!/bin/bash
# WSL: play an MP4 as a live stream and push it to the board (L09).
#   bash host/push_stream.sh [video.mp4] [board-ip] [port]
# -re          send at the file's own frame rate (like a camera, not as fast as possible)
# -stream_loop -1   loop forever (Ctrl+C to stop)
# -c copy      no re-encoding: the H.264 inside the MP4 is re-packed into MPEG-TS
# pkt_size=1316     7 x 188-byte TS packets per UDP datagram
# test_live.mp4 has an IDR frame (with SPS/PPS) every 24 frames, so a receiver can join at any time.
# The original test.mp4 has only 3 IDR frames: a receiver that starts late decodes nothing (L09).
# The board must already be listening (py/detect.py udp://:5000 ...). WSL can send to the board through
# Windows' NAT, but the board cannot connect back to WSL; a VPN on Windows may change the route.
set -euo pipefail
cd "$(dirname "$0")/.."
VIDEO=${1:-app/assets/test_live.mp4}
BOARD=${2:-192.168.3.45}
PORT=${3:-5000}
FFMPEG=~/claude_lab_venvs/tools/bin/ffmpeg
echo "pushing $VIDEO to udp://$BOARD:$PORT (Ctrl+C to stop)"
exec "$FFMPEG" -hide_banner -loglevel warning -re -stream_loop -1 -i "$VIDEO" -map 0:v:0 -c copy \
    -f mpegts "udp://$BOARD:$PORT?pkt_size=1316"
