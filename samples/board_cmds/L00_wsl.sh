#!/bin/bash
# L00 Setup: what runs where, and which versions must match -- WSL commands, in page order.
# Copy-paste block by block; read the lab page for what each block means.

# ---- block 1 ----
cd /mnt/d/RockChip/opencv_study/claude_lab
bash host/setup_venvs.sh

# ---- block 2 ----
cd /mnt/d/RockChip/opencv_study/claude_lab
bash host/deploy.sh            # tar over ssh to ~/claude-lab/app, then checks the model checksums
