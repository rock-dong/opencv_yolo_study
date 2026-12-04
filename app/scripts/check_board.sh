#!/bin/bash
# Board: print every software fact the labs depend on (L00). Read-only.
#   bash scripts/check_board.sh
cd "$(dirname "$0")/.."
echo "## board";   tr '\0' ' ' </proc/device-tree/model; echo; uname -r; uname -v
grep PRETTY_NAME /etc/os-release
echo "## python / OpenCV / NumPy"
python3 -c 'import sys, cv2, numpy; print("python", sys.version.split()[0], "| cv2", cv2.__version__, "| numpy", numpy.__version__)'
python3 -c 'import cv2; print("\n".join(l.strip() for l in cv2.getBuildInformation().splitlines() if l.strip().startswith(("FFMPEG:", "GStreamer:", "v4l/v4l2:", "GTK+:"))))'
echo "## NPU"
strings /usr/lib/librknnrt.so | grep -m1 "librknnrt version"
sudo -n cat /sys/kernel/debug/rknpu/version 2>/dev/null || echo "(driver version: needs sudo; also printed by every NPU program)"
python3 -c 'import pkg_resources as p; print("rknn_toolkit_lite2", p.get_distribution("rknn-toolkit-lite2").version)' 2>/dev/null || echo "rknn_toolkit_lite2 missing (L00 step 3)"
echo "## video hardware plugins"
gst-inspect-1.0 2>/dev/null | grep -E "mppvideodec|mpph264enc" | sed 's/^/  /'
ffmpeg -hide_banner -nostdin -i assets/test.mp4 -frames:v 1 -f null - 2>&1 | grep -m1 -- "->" | sed 's/^ */  default H.264 decoder: /'
echo "## Qt / build tools"
dpkg-query -W -f='  ${Package} ${Version}\n' python3-pyqt5 qtbase5-dev libopencv-dev cmake 2>/dev/null
echo "## cameras"
v4l2-ctl --list-devices 2>/dev/null | grep -A1 -E "rkisp_mainpath|usb" | grep -vE "^--"
v4l2-ctl -d /dev/video0 -D 2>/dev/null | grep -A3 "Device Caps" | tr -s ' \t' ' '
systemctl is-active rkaiq_3A.service | sed 's/^/  rkaiq_3A.service: /'
echo "## display"
DISPLAY=:0 xrandr 2>/dev/null | grep -m1 " connected" | sed 's/^/  /' || echo "  no X display :0"
echo "## models"
for f in models/*.rknn; do printf '  %-40s RKNN format v%s\n' "$f" "$(od -An -tu4 -j8 -N4 "$f" | tr -d ' ')"; done
sha256sum -c --quiet models/SHA256SUMS && echo "  model checksums OK"
