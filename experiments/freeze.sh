#!/bin/bash
# freeze N: a frozen copy of the working tree for one experiment, so every arm runs the same code.
# A git worktree of HEAD plus the uncommitted src/, brains/ and docs; runs/, data/, external/ and .env are linked
# back, so results land in the real runs/. Copies live in $BH_WORK (default runs/_work, ignored by git).
P="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORK="${BH_WORK:-$P/runs/_work}"
freeze() {
  local F="$WORK/frozen-$1"
  if [ ! -d "$F" ]; then
    mkdir -p "$WORK"
    git -C "$P" worktree add --detach "$F" >/dev/null 2>&1 || { echo "worktree failed" >&2; return 1; }
    rsync -a --exclude .git --exclude .venv --exclude runs --exclude data --exclude external --exclude presentation \
      --exclude results --exclude node_modules "$P/" "$F/"
    for l in runs data external .env; do rm -rf "$F/$l"; ln -s "$P/$l" "$F/$l"; done
  fi
  echo "$F"
}

# check RUN JOB EXPECTED: report a job that produced fewer trials than it should have. A launcher that only waits
# on its arms reports "done" even when an arm failed to start (found 2026-12-09: a network outage stopped Harbor
# from installing, and the attempt was logged as done with no trials).
check() {
  local n
  n=$(ls -d "$P/runs/$1/harbor/$2"/*/ 2>/dev/null | wc -l | tr -d ' ')
  if [ "$n" -lt "$3" ]; then echo "WARNING: $2 has $n of $3 trials; run it again" >&2; return 1; fi
  echo "$2: $n trials"
}
