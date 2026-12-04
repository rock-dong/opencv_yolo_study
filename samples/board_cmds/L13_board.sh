#!/bin/bash
# L13 Final demo, review and interview -- BOARD commands, in page order.
# Copy-paste block by block; read the lab page for what each block means.

# ---- block 1 ----
cd ~/claude-lab/app
bash scripts/rehearse.sh results/run-01 > /dev/null 2>&1; grep -E '^(########|source|frames|throughput|latency|  want|objects|median)' results/run-01/rehearsal.log
