#!/bin/bash
# WSL: copy app/ to the board as ~/claude-lab/app (results/ and build/ on the board are kept).
#   bash host/deploy.sh [board-ip]
set -euo pipefail
cd "$(dirname "$0")/.."
BOARD=${1:-192.168.3.45}
tar czf - --exclude=app/results --exclude=app/build --exclude=__pycache__ app | \
    ssh "cat@$BOARD" 'mkdir -p ~/claude-lab && tar xzf - -C ~/claude-lab && cd ~/claude-lab/app && sha256sum -c models/SHA256SUMS'
