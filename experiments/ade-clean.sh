#!/bin/bash
# E5, ADE-bench under the clean protocol (runs/ade-v2): three arms side by side from one frozen copy.
# Arms: none, documented (code + project files), org (the one-time Sol layer filtered to each container).
# Usage: experiments/ade-clean.sh FIRST LAST [TASK_FILE]   e.g. 1 4 tasks/ade-48.txt   (needs Docker; costs money)
set -u
P="$(cd "$(dirname "$0")/.." && pwd)"; source "$P/experiments/freeze.sh"; export VIRTUAL_ENV=
FIRST=${1:-1}; LAST=${2:-4}; TASKS=${3:-$P/tasks/ade-48.txt}
F=$(freeze ade-v2) || exit 1; cd "$F" || exit 1
INC=(); while IFS= read -r t || [ -n "$t" ]; do [ -n "$t" ] && INC+=(-i "$t"); done < "$TASKS"
arm() {
  uv run --with harbor harbor run -p external/harbor/ade-bench "${INC[@]}" -a brainharness.harness.harbor_agent:BrainEngineer \
    -m gpt-6-luna --ak layer=$1 --ak budget=55 --ak max_usd=0.15 --ak max_seconds=540 --ak max_model_calls=40 \
    --ak max_tool_calls=60 -o runs/ade-v2/harbor --job-name $1-c$2 -n 2 -y -q
}
for k in $(seq "$FIRST" "$LAST"); do
  arm none $k & arm documented $k & arm org $k & wait
  for a in none documented org; do check ade-v2 $a-c$k 48; done
  (cd "$P" && uv run bh harbor-collect ade-v2)
done
