# Design system: Learning Hour decks (v0)

Every rule below is shown in `master.md`, which builds to `build/master.pdf`.

## Principles

- **Built for absorption.** Each slide makes one claim, has at most four regions, and gives
  each region one job.
- **Order of explanation.** First the intuition (a picture), then the formal statement (an
  equation or definition), then the practice (what it changes).
- **Language.** Plain technical English. No ornament: no decorative numbering, no hype words,
  no icons standing in for ideas.

## Slide anatomy (1280 × 720)

```
 SECTION LABEL                                   (small caps, fern, top left)
 Talking header: the slide's claim as one sentence
 Subheader: scope, mechanism or source
 ────────────────────────────────────────────────  (hairline)
 ┌──────────────┬──────────────┐
 │  region      │  region      │   body grid: 1–4 regions
 ├──────────────┼──────────────┤
 │  region      │  region      │
 └──────────────┴──────────────┘
 Source line: Author Year, Venue · Author Year, Venue
 Prabakaran Chandran   Pracha's Learning Hour · Talk title   pracha.me · 12
```

## Headers

- **Talking header.** States the claim of the slide as a sentence. At most 14 words, sentence
  case, no final full stop.
  - Good: "Sequential training overwrites what earlier tasks relied on"
  - Bad: "Catastrophic forgetting" (a topic, not a claim), "1. The problem", "I.2 Hebb",
    "Answer 2: Protect what matters", "Unlocking memory"
- **Subheader.** Names the scope, the mechanism or the source. At most 12 words. It is not a
  second claim.
- **Banned in headers:** numbering (1., I.2, Part 3, 2x), emoji, and rhetorical questions.
  A rhetorical question is allowed only on an interactive prompt slide.
- **Banned words:** unlock, leverage, journey, deep dive, delve, game-changing,
  revolutionary, powerful, magic, cutting-edge, seamless, simply.

## Regions: the four parts of a slide

Each region does one job and carries a small kicker label that names that job.

| Role | Typical kicker | Holds |
|---|---|---|
| Picture | Mechanism · Diagram · Evidence | a figure or chart |
| Formal | Definition · Equation · Algorithm | one equation or definition, annotated |
| Explain | Read it as · How it works | 2–4 sentences, or up to 4 bullets |
| Implication | In practice · Limitation · What it changes | 1–3 lines |

**Budgets:**
- At most 70 words of body text per slide. Figure labels and the source line don't count.
  Reference layouts (map, paper card, flashcards, reading list, question log) may use up to 120.
- At most 4 bullets per region, and at most 12 words per bullet.
- One equation per slide, except on equation slides.

**Text-only grids** (no figure) take the extra class `text`: they size to their content, sit centred in the body, and use 21.5 px type. Cells beside a figure centre vertically.

**Grids:** `g2` (two columns) · `g3` · `g2x2` · `gL3` (large left plus three stacked
right) · `gT3` (wide top plus three below) · `gW` (wide plus narrow).

## Layouts

| Layout | Use |
|---|---|
| title | opening slide |
| about | speaker page, on demand |
| map | the sections of the deck and the question each one answers |
| divider | the start of a section: its question, its outcome, and where it sits among the sections |
| concept (`gL3`) | a figure with equation, reading and implication |
| taxonomy (`g2x2`) | four families or cases side by side |
| equation | an annotated equation, then its reading, practice and limitation |
| compare | brain against machine, or before against after |
| evidence | a chart plus how to read it and its caveat |
| paper card | question, method, result, what it changes |
| mental model | a map that organises a whole area |
| flashcards | two cards per slide (question and answer) |
| reading list | tiered: foundations, methods, frontier |
| question log | questions, why they matter, where they were answered |
| prompt | an interactive question for the room or the chat |
| references | the full citations |
| closing | the ideas to keep, and contact |

## Colour

The house palette, set by the user on 2026-12-01:

| Token | Hex | Role |
|---|---|---|
| Forest | `#1f3b2d` | headings, the footer band, section dividers, the title-slide bar |
| Fern | `#2f6b2e` | links, the current item, the key term (`*em*`), the focal series in charts |
| Olive | `#666c3a` | labels: kickers, the section label, table headers |
| Moss | `#55704b` | marks: bullets, rules, panel and box edges |
| Sage | `#8fa588` | text and links on dark (Forest) surfaces |
| Bark | `#6b4f36` | second accent: Limitation, Caveat and Cost regions (`cell caveat`); used sparingly |
| Charcoal | `#23261f` | body text, the comparison series in charts |
| Tint | `#f1f4ec` | quiet panels, prompt slides |
| *muted* (derived) | `#5d6157` | secondary text: subheaders, sources, notes, axis titles |
| *rule* (derived) | `#dfe3d8` | hairlines |

- **No other hues.** Emphasis comes from Fern, from weight and from position.
- **Charts.** The focal series is Fern; the comparison series is Charcoal; every series gets
  a direct label; at most one focal and two context series, otherwise small multiples.
- **Never pair Fern and Bark as data series.** The palette validator gives them ΔE 2.2 for
  deuteranopia: colour-blind readers cannot tell them apart. Fern against Charcoal is
  clearly separable (ΔE 21.7). Moss against Bark also fails (ΔE 6.0).
- **Dark surfaces.** On Forest, body text is white, secondary text Tint, labels and links
  Sage. Sage on Forest passes contrast.

## Typography

**Typeface:** Avenir Next in both slides and figures. Fallbacks: Avenir, Nunito Sans,
Helvetica Neue.

| Element | Size | Weight / colour |
|---|---|---|
| Talking header | 34 px | Demi Bold, Forest |
| Subheader | 21 px | Regular, muted |
| Kicker | 13 px, capitals, letter spacing .14em | Demi Bold, Olive |
| Body | 21–23 px | Regular, charcoal |
| Source line | 12.5 px | Regular, muted |
| Footer | 12.5 px | white name in Demi Bold on the Forest band; the rest in Sage |

**Inline emphasis:**
- `**strong**` sets the text in Demi Bold charcoal.
- `*em*` sets the text in Fern. Use it for the one term the slide is about.

**Maths:** KaTeX on slides and LaTeX in figures. Both use Computer Modern for maths.

## Blocks

- **A block is flat:** one fill colour, no border, rounded corners of 2–4 px.
- **Quiet block:** Tint, with Forest or Charcoal text.
- **Strong block:** Forest or Fern, with white text. On a strong block, secondary text is Sage.
- **Neutral block:** the derived rule colour, for "the other" in a comparison.
- **Never:** an outline with a different inner fill; a stroke around a filled shape; two colours in one block.
- **Symmetry:** blocks in one row have the same size and spacing. Drop connector lines when a block can carry its own label (for example, the symbol it refers to).
- **Pictures of real things** (the brain, cells, places) start from a real, openly licensed image, rendered as a vector halftone in Sage, with annotations on top. Record each source and licence in `figures/sources/SOURCES.md`, and credit it in the slide's source line.

## Symmetry

Symmetry is the difference between a figure that reads as designed and one that reads as
"mid". Before drawing, choose the axis and the grid.
- **One axis.** A figure has a centre axis (vertical or horizontal), and paired elements mirror across it (the two memories in the CMM figure, for example).
- **One column grid.** Blocks sit on shared columns with equal widths and equal gaps. Rows that compare two things use the same columns (retrieval against memory, brain against model).
- **Equal sizes.** Blocks in a row share a width and a height; text fits the block, the block never fits the text.
- **Mirrored arrows.** Paired operations (store above, retrieve below) use the same offsets on both sides.
- **One canvas.** A multi-part figure (a diagram plus a result) is drawn as one picture so its parts share top and bottom edges. Do not place two separate images side by side.
- **Aligned text regions.** Regions under a figure align their kickers on one line; the theme enforces this.
- **Check:** render, then look for anything off-axis, off-grid or unequal before calling it done.

## Figures

There are two paths to a figure, and both should look the same.

- **TikZ / pgfplots.** Use it for plots, equations annotated with arrows, and precise
  geometry. Files live in `figures/tikz/*.tex`. They are compiled with XeLaTeX, use Avenir
  Next through `figures/style.tex`, and are converted from PDF to SVG.
- **Hand-written SVG.** Use it for diagrams you may want to edit by hand. Files live in
  `figures/svg-src/*.svg`. They use the same colour tokens and set text in Avenir Next.

**Rules for both:**
- Strokes 1.2–2 px; arrowheads small and filled; corners 2–4 px.
- No shadows, gradients or 3D.
- Labels sit on the figure itself, not in a legend.
- Mark schematic figures as schematic.
- Every figure must be readable at half size.

**Annotated equations:** colour only the one to three terms the slide is about, in Fern.
Label each term with an arrow or an underbrace, and put a plain-English reading next to the
equation.

## Sources

- Every slide that states a finding has a source line in the form "Author Year, Venue".
- The reference slides collect the full citations.
- Each citation's verification status lives in `REFERENCES.md`. Unverified sources don't
  appear on slides.

## Footer

- **Bottom strip:** "Prabakaran Chandran" at the left, the series and talk title in the
  centre, "pracha.me" and the page number at the right.
- **Title slide:** no strip; the name and pracha.me sit in the meta block instead.
- **Divider slides:** the strip appears in white on fern.

## Deck types

| Deck | Size | Mix |
|---|---|---|
| Talk | about 1 hour, 30–40 slides | mostly concept, compare and evidence slides; at most one equation per section; prompt slides for interaction |
| Comprehensive | 4–5 hours, sections of 15–30 slides | adds paper cards and equation slides; each section ends with flashcards and a reading list |
