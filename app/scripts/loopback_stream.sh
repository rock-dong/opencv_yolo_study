#!/bin/bash
# Board: send an MP4 as a live UDP MPEG-TS stream to this board itself (127.0.0.1), for testing the
# live-stream labs without the PC. Same packets as host/push_stream.sh would send.
#   bash scripts/loopback_stream.sh [video.mp4] [port] [seconds]
cd "$(dirname "$0")/.."
VIDEO=${1:-assets/test_live.mp4}
PORT=${2:-5000}
SECS=${3:-60}
echo "sending $VIDEO to udp://127.0.0.1:$PORT for $SECS s"
exec timeout "$SECS" ffmpeg -nostdin -hide_banner -loglevel error -re -stream_loop -1 -i "$VIDEO" -map 0:v:0 -c copy \
    -f mpegts "udp://127.0.0.1:$PORT?pkt_size=1316"
