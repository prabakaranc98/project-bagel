#!/usr/bin/env bash
# Usage: preview.sh <deck.pdf> [out-dir]
# Renders every page and writes contact sheets (12 slides each) for visual review.
set -euo pipefail
PDF="$1"; OUT="${2:-$(dirname "$PDF")/preview}"
rm -rf "$OUT"; mkdir -p "$OUT"
pdftocairo -png -r 45 "$PDF" "$OUT/p"
# Pillow is needed for the contact sheets. Use python3 if it has it, otherwise uv.
if python3 -c "import PIL" 2>/dev/null; then PY=(python3); else PY=(uv run --no-project --with pillow python); fi
"${PY[@]}" - "$OUT" <<'PY'
import sys, glob
from PIL import Image, ImageDraw
out = sys.argv[1]
fs = sorted(glob.glob(f"{out}/p-*.png"))
ims = [Image.open(f) for f in fs]
w, h = ims[0].size
for s in range(0, len(ims), 12):
    chunk = ims[s:s+12]
    rows = (len(chunk) + 2) // 3
    g = Image.new("RGB", (w*3 + 20, rows*(h+10)), "white")
    d = ImageDraw.Draw(g)
    for k, im in enumerate(chunk):
        x, y = (k % 3)*(w+10), (k//3)*(h+10)
        g.paste(im, (x, y)); d.rectangle([x, y, x+w-1, y+h-1], outline=(190,190,190))
        d.text((x+6, y+h-16), str(s+k+1), fill=(120,120,120))
    g.save(f"{out}/sheet-{s//12+1}.png")
print(f"{len(ims)} slides -> {out}/sheet-*.png")
PY
