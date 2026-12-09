#!/usr/bin/env python3
"""Lint a house-style Marp deck against the talk-deck skill's design/DESIGN.md.

Usage: lint_deck.py slides.md [--strict]
Errors: missing talking header or subheader, numbering or emoji in headers, banned words,
more than four regions. Warnings: header length, body word budget (70; 120 for reference layouts:
map, paper card, flashcards, reading list, question log), findings without a source line.
Per-slide opt-outs in speaker notes: <!-- lint-ok: budget --> and <!-- lint-ok: source -->.
Exit code 1 if any error (or any warning with --strict).
"""
import re, sys, pathlib

BANNED = ["unlock", "leverage", "journey", "deep dive", "delve", "game-changing", "game changing",
          "revolutionary", "powerful", "magic", "cutting-edge", "cutting edge", "seamless", "simply"]
NUMBERING = re.compile(r"^\s*(\d+[\.\):]|[IVX]+\.\d|[IVX]+\s*[\.\):]\s|part\s+\d|step\s+\d|answer\s+\d|\d+x\b|#\d)", re.I)
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿\U0001F000-\U0001F2FF]")
NO_HEADER_CLASSES = {"prompt"}
NO_BUDGET_CLASSES = {"title", "refs", "divider", "about", "prompt"}

def slides(text):
    parts = re.split(r"\n---\n", text)
    if parts and parts[0].startswith("---"):
        parts = parts[1:]          # front matter
    return parts

def body_words(s):
    s = re.sub(r"<!--.*?-->", " ", s, flags=re.S)
    s = re.sub(r'<p class="src">.*?</p>', " ", s, flags=re.S)
    s = re.sub(r"\$\$.*?\$\$|\$[^$\n]+\$", " ", s, flags=re.S)
    s = re.sub(r"^#{1,3} .*$", " ", s, flags=re.M)
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"[|*_`>\-]", " ", s)
    return len(re.findall(r"[A-Za-z][A-Za-z'’]+", s))

def main():
    path = pathlib.Path(sys.argv[1]); strict = "--strict" in sys.argv
    errs = warns = 0
    for i, s in enumerate(slides(path.read_text()), start=1):
        m = re.search(r"<!--\s*_class:\s*([\w-]+)", s); cls = m.group(1) if m else ""
        notes_free = re.sub(r"<!--.*?-->", "", s, flags=re.S)
        h1 = re.search(r"^# (.+)$", notes_free, re.M); h2 = re.search(r"^## (.+)$", notes_free, re.M)
        issues = []
        if cls not in NO_HEADER_CLASSES:
            if not h1: issues.append(("E", "missing talking header (# ...)"))
            if not h2: issues.append(("E", "missing subheader (## ...)"))
        for tag, h, limit in (("header", h1, 14), ("subheader", h2, 12)):
            if not h: continue
            t = h.group(1)
            if NUMBERING.search(t): issues.append(("E", f"numbering in {tag}: '{t}'"))
            if EMOJI.search(t): issues.append(("E", f"emoji in {tag}"))
            if tag == "header" and t.rstrip().endswith("."): issues.append(("W", "talking header ends with a full stop"))
            n = len(t.split())
            if cls not in {"title", "divider"} and n > limit: issues.append(("W", f"{tag} has {n} words (max {limit})"))
        low = notes_free.lower()
        for w in BANNED:
            if re.search(r"\b" + re.escape(w) + r"\b", low): issues.append(("E", f"banned word: '{w}'"))
        g = re.search(r'<div class="grid([^"]*)"', notes_free)
        if g and 'class="cell fig"' not in notes_free and ' text' not in g.group(1) and cls not in {"about"}:
            issues.append(("W", "text-only grid without class 'text' (it will stretch)"))
        cells = len(re.findall(r'class="cell[ "]', notes_free))
        if cls != "about" and cells > 4: issues.append(("E", f"{cells} regions (max 4)"))
        reference = any(k in notes_free for k in ('class="rows"', 'class="card"', '| Question |')) \
            or re.search(r'class="grid[^"]*\bread\b', notes_free) is not None \
            or ("### Question" in notes_free and "### Method" in notes_free)
        if cls not in NO_BUDGET_CLASSES and "lint-ok: budget" not in s:
            budget = 120 if reference else 70
            n = body_words(s)
            if n > budget: issues.append(("W", f"{n} body words (budget {budget})"))
        if cls not in NO_BUDGET_CLASSES | {"closing"} and not reference and "lint-ok: source" not in s:
            finding = re.search(r"\d+(\.\d+)?\s?%|\b(19|20)\d\d\b", re.sub(r"^#.*$", "", notes_free, flags=re.M))
            if finding and 'class="src"' not in s:
                issues.append(("W", "states a number or year but has no source line"))
        title = (h1.group(1) if h1 else cls or "(no header)")[:60]
        for lvl, msg in issues:
            print(f"slide {i:>3} [{lvl}] {msg}    · {title}")
            errs += lvl == "E"; warns += lvl == "W"
    print(f"\n{errs} error(s), {warns} warning(s) in {path}")
    sys.exit(1 if errs or (strict and warns) else 0)

if __name__ == "__main__":
    main()
