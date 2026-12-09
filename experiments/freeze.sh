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
