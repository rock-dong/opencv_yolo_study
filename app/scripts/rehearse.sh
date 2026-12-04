#!/bin/bash
# Board: L13 rehearsal. Runs every non-interactive demo once and collects the evidence in one folder.
#   bash scripts/rehearse.sh [results/run-01]
# Camera steps need rkaiq_3A.service running and nothing else using /dev/video0.
set -u
cd "$(dirname "$0")/.."
OUT=${1:-results/run-$(date +%Y%m%d-%H%M%S)}
mkdir -p "$OUT"
log() { echo; echo "######## $*"; }
{
log "board";        bash scripts/check_board.sh
log "photo";        python3 py/detect.py assets/bus.jpg --out "$OUT/photo"
log "NPU C API";    ./build/rknn_info models/yolov8n_cut_rk3566_i8.rknn 30 | grep -E "runtime|want_float"
log "MP4 file";     python3 py/detect.py assets/test.mp4 --size 1280x720 --workers 2 --out "$OUT/movie" \
                        --record "$OUT/movie/annotated.mp4"
log "live UDP";     python3 py/detect.py udp://:5000 --workers 2 --seconds 14 --out "$OUT/udp" &
                    rx=$!
                    sleep 3                    # receiver first; test_live.mp4 also allows a late join
                    bash scripts/loopback_stream.sh assets/test_live.mp4 5000 12
                    wait $rx
log "OV8858";       python3 py/detect.py /dev/video0 --workers 2 --seconds 10 --out "$OUT/ov8858"
log "C++ camera";   ./build/yolo_cpp /dev/video0 --workers 2 --frames 200
log "C++ MP4";      ./build/yolo_cpp assets/test.mp4 --size 1280x720 --workers 2
} 2>&1 | grep -vE "cap_gstreamer|RgaBlit|rect\[|handl-fd|f-blend|patamaters|rga_api" | tee "$OUT/rehearsal.log"
echo; echo "evidence in $OUT"
