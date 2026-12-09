#!/usr/bin/env bash
# Usage: new-deck.sh <target-dir> "<Talk title>" [talk|comprehensive] ["<Series or event name>"]
# Copies the house design system into <target-dir> and writes a slides.md skeleton.
set -euo pipefail
[ $# -ge 2 ] || { echo "usage: $0 <target-dir> \"<Talk title>\" [talk|comprehensive] [\"<Series or event>\"]"; exit 2; }
DEFAULT_SERIES="Pracha's Learning Hour"
DIR="$1"; TITLE="$2"; KIND="${3:-talk}"; SERIES="${4:-$DEFAULT_SERIES}"
HERE="$(cd "$(dirname "$0")" && pwd)"
DESIGN="$(cd "$HERE/../design" && pwd)"
[ -f "$DESIGN/theme/learning-hour.css" ] || { echo "design system not found at $DESIGN"; exit 1; }
[ -e "$DIR/slides.md" ] && { echo "$DIR/slides.md already exists; not overwriting"; exit 1; }
mkdir -p "$DIR/theme" "$DIR/figures/tikz" "$DIR/figures/svg-src" "$DIR/figures/svg" "$DIR/build"
cp "$DESIGN/theme/learning-hour.css" "$DIR/theme/"
cp "$DESIGN/figures/style.tex" "$DIR/figures/"
cp "$DESIGN/Makefile" "$DESIGN/marp.config.cjs" "$DESIGN/package.json" "$DESIGN/package-lock.json" "$DESIGN/.gitignore" "$DIR/"
sed -i '' 's/^DECK ?= master.md/DECK ?= slides.md/' "$DIR/Makefile"
EDITION="Talk"; [ "$KIND" = "comprehensive" ] && EDITION="Comprehensive edition"
cat > "$DIR/slides.md" <<MD
---
marp: true
theme: learning-hour
paginate: true
size: 16:9
math: katex
footer: "${SERIES} · ${TITLE}"
---

<!-- _class: title -->
<!-- _paginate: false -->

<div class="series">${SERIES}</div>

# ${TITLE}

## One-line subtitle: what the audience will understand

<div class="meta">
<div><b>Prabakaran Chandran</b>pracha.me</div>
<div><b>${EDITION}</b>Venue</div>
<div><b>Date</b>${SERIES}</div>
</div>

---

<!-- header: Overview -->

# The talk moves from the question to what is still open

## Sections and the question each one answers

<div class="rows">
<div class="hd">Section</div><div class="hd">Question it answers</div><div class="hd t">Time</div>
<div class="n">Section name</div><div>The question this section answers</div><div class="t">10 min</div>
</div>

---

<!-- _class: divider -->
<!-- header: Section name -->

# Section name

## The question this section answers

<div class="outcome"><b>After this section</b>What the audience can do or explain.</div>

<div class="map"><span class="on">Section name</span><span>Next section</span></div>

---

# Talking header: the claim of this slide as one sentence

## Subheader: scope, mechanism or source

<div class="grid gL3">
<div class="cell fig"><!-- <img src="figures/svg/name.svg"> --></div>
<div class="cell">

### Equation

\$x\$

</div>
<div class="cell">

### Read it as

Two to four sentences.

</div>
<div class="cell line">

### What it changes

One to three lines.

</div>
</div>

<p class="src">Author Year, Venue</p>

---

<!-- _class: refs -->
<!-- header: References -->

# References

## Sources cited in this deck

<ul>
<li>Author, A. (Year). Title. <i>Venue</i>.</li>
</ul>

---

<!-- _class: closing -->
<!-- header: Closing -->

# Three ideas to keep

## ${TITLE}

<div class="grid g3">
<div>First idea<span>One supporting line.</span></div>
<div>Second idea<span>One supporting line.</span></div>
<div>Third idea<span>One supporting line.</span></div>
</div>
MD
echo "created $DIR (${KIND}). Next: cd \"$DIR\" && npm ci && make"
