#!/bin/bash
# L04 First NPU program: RKNNLite, a known answer, and timing -- BOARD commands, in page order.
# Copy-paste block by block; read the lab page for what each block means.

# ---- block 1 ----
cd ~/claude-lab/app
python3 py/classify.py assets/space_shuttle_224.jpg

# ---- block 2 ----
python3 py/classify.py assets/bus.jpg --runs 20

# ---- block 3 ----
od -An -tu4 -j8 -N4 /tmp/resnet18_for_rk3566_rk3568.rknn       # format version field
python3 -c "from rknnlite.api import RKNNLite; r=RKNNLite(); r.load_rknn('/tmp/resnet18_for_rk3566_rk3568.rknn'); print(r.init_runtime())"
