#!/bin/bash
# L12 The C++ track: OpenCV C++, RKNN C API, Qt Widgets, CMake on the board -- BOARD commands, in page order.
# Copy-paste block by block; read the lab page for what each block means.

# ---- block 1 ----
cd ~/claude-lab/app
rm -rf build/cpp && cmake -S cpp -B build/cpp | grep -E 'OpenCV|Configuring done'
cmake --build build/cpp -j4 | grep -E 'Built target' 

# ---- block 2 ----
./build/yolo_cpp assets/bus.jpg --model yolov8n
./build/yolo_cpp assets/bus.jpg --model yolov5s

# ---- block 3 ----
for w in 1 2 3; do ./build/yolo_cpp assets/test.mp4 --size 1280x720 --workers $w; done

# ---- block 4 ----
./build/yolo_cpp /dev/video0 --workers 2 --frames 300

# ---- block 5 ----
./build/yolo_cpp /dev/video0 --workers 2 --show
./build/qt_yolo_cpp                        # choose source/model, Start; slider = confidence

# ---- block 6 ----
QT_QPA_PLATFORM=offscreen ./build/qt_yolo_cpp --source assets/test.mp4 --autostart --seconds 9 --screenshot results/l12/qt.png
