#!/bin/bash
# E9, KramaBench legal under a realistic harness (runs/krama-v4): our no-shortlist variant (same questions, data and
# grader; the instruction's list of files removed), the analyst prompt in every arm, and the same layer-first
# paragraph in both layered arms. Arms side by side: none, the code layer, the MADS-built layer.
# Usage: experiments/krama-realistic.sh FIRST LAST   (needs Docker, the variant in external/harbor/kramabench-nohint,
# and both layers from `bh lake-build data/kramabench/legal brains/kramabench/legal --agents`; costs money)
set -u
P="$(cd "$(dirname "$0")/.." && pwd)"; source "$P/experiments/freeze.sh"; export VIRTUAL_ENV=
FIRST=${1:-1}; LAST=${2:-2}
F=$(freeze krama-v4) || exit 1; cd "$F" || exit 1
arm() {  # arm LAYER ATTEMPT LAKE_LAYER
  uv run --with harbor harbor run -p external/harbor/kramabench-nohint -a brainharness.harness.harbor_agent:BrainEngineer \
    -m gpt-6-luna --ak layer=$1 --ak org_layer=$3 --ak prompt=analyst --ak layer_first=true --ak budget=55 \
    --ak max_usd=0.15 --ak max_seconds=540 --ak max_model_calls=40 --ak max_tool_calls=60 --env-file .env \
    -o runs/krama-v4/harbor --job-name $1-$3-k$2 -n 1 -y -q
}
for k in $(seq "$FIRST" "$LAST"); do
  arm none $k code & arm lake $k code & arm lake $k built & wait
  for j in none-code lake-code lake-built; do check krama-v4 $j-k$k 30; done
  (cd "$P" && uv run bh harbor-collect krama-v4)
done
