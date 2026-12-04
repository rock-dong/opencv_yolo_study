#!/bin/bash
# L00 Setup: what runs where, and which versions must match -- BOARD commands, in page order.
# Copy-paste block by block; read the lab page for what each block means.

# ---- block 1 ----
sudo apt-get install -y python3-pyqt5 cmake qtbase5-dev libopencv-dev
pip3 install --user pkgs/rknn_toolkit_lite2-1.5.2-cp38-cp38-linux_aarch64.whl
python3 -c "import numpy, cv2; from rknnlite.api import RKNNLite; print(numpy.__version__, cv2.__version__, 'RKNNLite OK')"

# ---- block 2 ----
cd ~/claude-lab/app
bash scripts/check_board.sh

# ---- block 3 ----
cd ~/claude-lab/app
make -C c                                   # -> build/rknn_info      (L05)
cmake -S cpp -B build/cpp && cmake --build build/cpp -j4   # -> build/yolo_cpp, build/qt_yolo_cpp (L12)
ls build
