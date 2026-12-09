# Slide review rubric

Used by the deck-review workflow (`.claude/workflows/deck-review.js`) and by anyone reviewing a deck
by hand. Copied from Project Airavatha on 2026-12-08; the audience paragraph is this project's. Every slide is scored 1–5 on ten dimensions. A finding names the slide, the dimension, the
evidence (what is on the slide) and a concrete fix (what to change it to).

The audience to review for: ML and AI engineers, data engineers and analysts. The engineers judge
the rigour of the evaluation; the data people judge whether the semantics are real. They want
intuition first, then how it is done today, then what to build. The talk is academic, practical and
honest. It is not a sales pitch.

## Sources the rubric draws on

- House rules: `.claude/skills/talk-deck/design/DESIGN.md` (palette roles, flat blocks, symmetry, at most four regions,
  talking header plus subheader, citations in the footer).
- The lab's anti-slop rules (decision-models `private/research/anti-slop.md`): every number has a
  source; no citation without reading; quote contested claims; slop words; one claim per sentence
  with its scope; no count is a target.
- Design references (background for reviewers, not slide citations; not re-verified here):
  assertion–evidence slides (a sentence headline supported by visual evidence, Alley); multimedia
  learning principles (coherence, signalling, spatial contiguity, segmenting, pre-training, Mayer);
  data-ink and the avoidance of chart decoration (Tufte).

## The ten dimensions

| # | Dimension | A 5 looks like | Typical failures |
|---|---|---|---|
| 1 | **Truth** | Every number and claim traces to a confirmed source (slide footer, speaker notes, or `REFERENCES.md`). Schematics and illustrative numbers are labelled. The scope is stated. Nothing is stronger than the source. | A number with no source; "shows" where the source "suggests"; an illustrative curve read as data; a vendor's own numbers presented as independent. |
| 2 | **One claim** | The header is a full-sentence claim. The slide supports exactly that claim. | A topic label as the header; two claims competing; the visual supports something else. |
| 3 | **Form fits content** | The form matches the job: a comparison is a table; a process is a flowchart; a mechanism is a diagram; quantities are a chart; independent facts are bullet points. Forms vary across a part. | A mental-model diagram forced onto a list; a table drawn as boxes and arrows; every slide in a part has the same form. |
| 4 | **Takeaway** | One closing line states the meaning in its own words: what to remember, why it matters, or what to do. Different slides use different lead-ins, or none. | The same "Read it as:" label on every slide; a caption that repeats the header; a caption that describes the figure instead of its meaning. |
| 5 | **Learnability** | Terms are defined before they are used. Basics come before details. Labels sit next to what they label. Only the essential is highlighted. Nothing extraneous. | An undefined symbol or acronym; a legend far from its marks; three highlight colours competing; decoration. |
| 6 | **Observability** | Every label is readable at slide scale (about 16 px or more when rendered at 1280 × 720). Contrast is sufficient. Nothing is clipped or overlapping. The citation line fits on one line. | Tiny figure text; labels crossing lines; text overflowing a block; a two-line source list. |
| 7 | **Layout and craft** | One grid; aligned edges; equal gaps; balanced and centred; at most four regions; flat blocks; palette used by role; consistent terms across slides. | Ragged block heights; uneven gaps; an off-centre figure; an outlined block; the same idea named two ways. |
| 8 | **Language** | Plain, exact words. One claim per sentence with its scope. No slop words, no hype, no sales tone, no gimmicks. | delve, crucial, pivotal, landscape, unlock, seamless, robust (unmeasured), comprehensive, state-of-the-art (unmeasured), significantly (no test), notably, importantly; superlatives; exclamation. |
| 9 | **Practical value** | A practitioner leaves the slide able to decide, build or evaluate something; or the slide sets up the next slide that does. | A fact with no use; a name-drop; a list of papers. |
| 10 | **Story** | The slide's place in the arc is clear. It builds on the previous slide and sets up the next. It does not repeat another slide. | A slide that could move anywhere; two slides making the same point. |

## Severity

- **Blocker:** a false or unsupported claim; unreadable content; a broken figure.
- **Major:** a clear failure of one dimension that an audience would notice.
- **Minor:** polish.

## What a review returns for each slide

- the ten scores;
- findings: dimension, severity, evidence, fix;
- a proposed takeaway line, in the slide's own words, with a varied lead-in or none;
- whether the form should change (and to what), with the reason.
