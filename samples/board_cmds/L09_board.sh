#!/bin/bash
# L09 MP4 files and live streams: decode, detect, record, re-stream -- BOARD commands, in page order.
# Copy-paste block by block; read the lab page for what each block means.

# ---- block 1 ----
cd ~/claude-lab/app
python3 py/detect.py assets/test.mp4 --size 1280x720 --workers 2 --record results/l09/movie.mp4 --out results/l09/movie
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,avg_frame_rate -of compact results/l09/movie.mp4

# ---- block 2 ----
python3 py/detect.py udp://:5000 --workers 2 --seconds 40

# ---- block 3 ----
bash scripts/loopback_stream.sh assets/test.mp4 5000 14 >/dev/null 2>&1 </dev/null & sleep 4
python3 py/detect.py udp://:5000 --seconds 8 | grep -E '^(waiting|frames|first)'; wait
echo ---
bash scripts/loopback_stream.sh assets/test_live.mp4 5000 14 >/dev/null 2>&1 </dev/null & sleep 4
python3 py/detect.py udp://:5000 --workers 2 --seconds 8 | grep -E '^(frames|first|throughput|latency)'; wait

# ---- block 4 ----
for f in assets/test.mp4 assets/test_live.mp4; do
  echo "$f: $(ffmpeg -v error -i $f -c copy -bsf:v h264_mp4toannexb -f h264 - | python3 -c "import sys,re; d=sys.stdin.buffer.read(); print(sum(1 for m in re.finditer(b'\x00\x00\x01', d) if d[m.end()] & 31 == 5), 'IDR')")"
done

# ---- block 5 ----
python3 py/detect.py udp://:5000 --workers 2 --udp-out 127.0.0.1:5600 --seconds 20

# ---- block 6 ----
python3 py/detect.py assets/test.mp4 --size 1280x720 --realtime --workers 2 --show      # on the HDMI desktop
