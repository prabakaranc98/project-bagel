"""Prepare a deck for the deck-review workflow: render every page and write review/index.json.

Usage (from the deck folder, after `make`):
    python3 ../.claude/skills/talk-deck/scripts/prepare_review.py <deck.pdf> [slides.md]
Writes review/pages/p-NN.png (110 dpi) and review/index.json (page, title, part, kind, optional,
figures, png, source line range). Then run the workflow `deck-review` with args
{groups: [{name, pages}], skipped: [...], report: "<path>/review/REVIEW-<date>.md"}.
"""
import json, re, subprocess, sys, pathlib

pdf = sys.argv[1]
src = sys.argv[2] if len(sys.argv) > 2 else "slides.md"
out = pathlib.Path("review/pages"); out.mkdir(parents=True, exist_ok=True)
for f in out.glob("p-*.png"): f.unlink()
subprocess.run(["pdftoppm", "-png", "-r", "110", pdf, str(out / "p")], check=True)

s = open(src).read(); fm = s.index("\n---\n", 4); slides = s[fm + 5:].split("\n---\n")
off = s[:fm + 5].count("\n"); part = "Title"; index = []
for i, x in enumerate(slides):
    t = re.search(r"^# (.+)$", x, re.M); t = t.group(1) if t else ""
    h = re.search(r"<!-- header: (.*?) -->", x)
    if h: part = h.group(1)
    kind = "divider" if "_class: divider" in x else "refs" if "_class: refs" in x else "title" if "_class: title" in x else "content"
    start = off + 1; off += x.count("\n") + 2
    index.append(dict(page=i + 1, title=t, part="References" if kind == "refs" else part, kind=kind,
                      optional="OPTIONAL" in x, figures=re.findall(r"figures/(?:svg|svg-src|sources)/([\w\-.]+)", x),
                      png=f"review/pages/p-{i + 1:02d}.png", lines=[start, off]))
pathlib.Path("review/index.json").write_text(json.dumps(index, indent=1))
groups = {}
for o in index: groups.setdefault(o["part"], []).append(o["page"])
print(json.dumps([{"name": k, "pages": v} for k, v in groups.items()], indent=1))
