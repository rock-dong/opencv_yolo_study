#!/bin/bash
# L04 First NPU program: RKNNLite, a known answer, and timing -- WSL commands, in page order.
# Copy-paste block by block; read the lab page for what each block means.

# ---- block 1 ----
scp /mnt/d/RockChip/1-Doc/extendCode/AI/lubancat_ai_manual_code_20260921/dev_env/rknn_toolkit_lite2/examples/resnet18/resnet18_for_rk3566_rk3568.rknn \
    cat@192.168.3.45:/tmp/
