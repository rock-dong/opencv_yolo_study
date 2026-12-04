#!/bin/bash
# L11 Qt basics with PyQt5, then a YOLO monitor -- BOARD commands, in page order.
# Copy-paste block by block; read the lab page for what each block means.

# ---- block 1 ----
cd ~/claude-lab/app
python3 py/qt_hello.py

# ---- block 2 ----
QT_QPA_PLATFORM=offscreen python3 py/qt_hello.py --screenshot results/l11/hello.png --quit-after 2.5

# ---- block 3 ----
python3 py/qt_yolo.py                                   # choose a source and model, press Start
python3 py/qt_yolo.py --source /dev/video0 --autostart --fullscreen

# ---- block 4 ----
QT_QPA_PLATFORM=offscreen python3 py/qt_yolo.py --source assets/test.mp4 --size 1280x720 --autostart --seconds 9 --screenshot results/l11/gui.png
