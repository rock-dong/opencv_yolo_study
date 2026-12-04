#!/bin/bash
# L03 Cameras: OV8858 through the ISP, and a USB camera -- BOARD commands, in page order.
# Copy-paste block by block; read the lab page for what each block means.

# ---- block 1 ----
cd ~/claude-lab/app
python3 py/camera_check.py

# ---- block 2 ----
strace -f -e trace=ioctl -o /tmp/gst.strace timeout 10 gst-launch-1.0 -q v4l2src device=/dev/video0 num-buffers=10 ! \
    video/x-raw,format=NV12,width=1280,height=960 ! fakesink
grep -E 'REQBUFS.*count=[1-9]' /tmp/gst.strace
strace -f -e trace=ioctl -o /tmp/ctl.strace v4l2-ctl -d /dev/video0 --set-fmt-video=width=1280,height=960,pixelformat=NV12 \
    --stream-mmap=4 --stream-count=10 --stream-to=/dev/null
grep -E 'REQBUFS.*count=[1-9]' /tmp/ctl.strace

# ---- block 3 ----
python3 py/camera_check.py --dev /dev/video0 --backend v4l2ctl --size 1280x960 --frames 90 --snap results/l03/ov8858.jpg
python3 py/camera_check.py --dev /dev/video0 --backend v4l2ctl --size 640x480 --frames 1 --snap results/l03/first.jpg

# ---- block 4 ----
v4l2-ctl -d /dev/video9 --list-formats-ext | grep -E "\[|Size" | head -12
