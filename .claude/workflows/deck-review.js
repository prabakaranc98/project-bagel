export const meta = {
  name: 'deck-review',
  description: 'Review every slide of a house-style deck against the rubric and write a ranked fix list',
  whenToUse: 'Before presenting or sharing a deck built with the talk-deck skill; needs review/index.json and rendered pages',
  phases: [
    { title: 'Review', detail: 'one reviewer per part of the deck, scoring each slide on ten dimensions' },
    { title: 'Synthesize', detail: 'cross-slide consistency, verify truth blockers, rank fixes, write the scorecard' },
  ],
}

const A = args || {}
if (!A.root) throw new Error('pass args.root: the absolute path of this repository')
const ROOT = A.root
const TALK = A.talk || (ROOT + '/presentation')
const DESIGN = ROOT + '/.claude/skills/talk-deck/design'
const RUBRIC = A.rubric || (DESIGN + '/REVIEW-RUBRIC.md')
const REPORT = A.report || (TALK + '/review/REVIEW.md')
const GROUPS = A.groups || []
const SKIPPED = A.skipped || []

if (SKIPPED.length) log('Not reviewed (by design): ' + SKIPPED.join('; '))

const DIMS = ['truth','one_claim','form','takeaway','learnability','observability','layout','language','practical','story']
const SCORE_PROPS = {}
for (const d of DIMS) SCORE_PROPS[d] = { type: 'integer', minimum: 1, maximum: 5 }

const REVIEW_SCHEMA = {
  type: 'object',
  properties: {
    part: { type: 'string' },
    slides: { type: 'array', items: { type: 'object', properties: {
      page: { type: 'integer' },
      title: { type: 'string' },
      scores: { type: 'object', properties: SCORE_PROPS, required: DIMS },
      form_now: { type: 'string' },
      form_change: { type: 'string' },
      proposed_takeaway: { type: 'string' },
      findings: { type: 'array', items: { type: 'object', properties: {
        dimension: { type: 'string', enum: DIMS },
        severity: { type: 'string', enum: ['blocker','major','minor'] },
        evidence: { type: 'string' },
        fix: { type: 'string' },
      }, required: ['dimension','severity','evidence','fix'] } },
    }, required: ['page','title','scores','form_now','form_change','proposed_takeaway','findings'] } },
    part_notes: { type: 'string' },
  },
  required: ['part','slides','part_notes'],
}

const SYNTH_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    tonight: { type: 'array', items: { type: 'object', properties: {
      page: { type: 'integer' }, severity: { type: 'string' }, dimension: { type: 'string' },
      fix: { type: 'string' }, minutes: { type: 'integer' },
    }, required: ['page','severity','dimension','fix','minutes'] } },
    takeaways: { type: 'array', items: { type: 'object', properties: {
      page: { type: 'integer' }, line: { type: 'string' },
    }, required: ['page','line'] } },
    false_alarms: { type: 'array', items: { type: 'string' } },
    summary: { type: 'string' },
  },
  required: ['report_path','tonight','takeaways','false_alarms','summary'],
}

function reviewPrompt(g) {
  return `You are reviewing one part of a slide deck, slide by slide, against a written rubric. Do NOT edit any file. Return your findings as structured output.

Deck: ${TALK}/slides.md (Marp source). Rendered pages (1280x720 equivalent): ${TALK}/review/pages/p-NN.png (two-digit page numbers). Page index with titles, parts, figure files and source line ranges: ${TALK}/review/index.json.
Rubric (read it first, score on its ten dimensions, use its severity levels): ${RUBRIC}
House design rules: ${DESIGN}/DESIGN.md
Figure sources: ${TALK}/figures/tikz/<name>.tex for figures/svg/<name>.svg; hand-written SVGs in ${TALK}/figures/svg-src/.
Citation records (to check numbers and claims): ${TALK}/REFERENCES.md and ${ROOT}/REFERENCES.md, each with a read status per source; scout notes in ${TALK}/scout/. Our own results: ${ROOT}/workbench/README.md and ${ROOT}/EVAL.md section 6.

Your part: "${g.name}", pages ${g.pages.join(', ')}.

For EACH page: open the PNG with the Read tool and look at it; read the slide's markdown (including the speaker notes in <!-- --> comments) at the line range in index.json; open the figure .tex if the figure needs checking. Then score the ten dimensions and list findings with evidence (what is literally on the slide) and a concrete fix (the replacement text, the new form, the coordinates to move, etc.).

What the speaker asked for, apply it strictly:
- Each slide carries one clear idea, but NOT every slide must be a mental-model diagram. Form must fit content: comparisons as tables, processes as flowcharts, mechanisms as diagrams, quantities as charts, independent facts as plain bullet points. Flag monotony of form within the part.
- Captions currently all start "Read it as:". Propose for every content slide a takeaway line in the slide's own words: what it means, why it matters, or what to do. Vary the lead-in (or use none); do not repeat the header. Put it in proposed_takeaway (empty for dividers).
- Academic, practical, honest; no sales tone, no gimmicks, no hype words. Label schematic or illustrative content as such.
- Visual craft: one grid, aligned edges, equal gaps, centred and balanced, readable labels at slide scale, nothing overlapping or clipped, short citation line.
- Audience: ML and AI engineers, data engineers and analysts; intuition first, then practice, then what to build.

Be specific and brief. Prefer few, high-value findings over many trivial ones. Dividers and the title slide: score only what applies (give 5 where a dimension does not apply).`
}

phase('Review')
const reviews = await parallel(GROUPS.map(g => () =>
  agent(reviewPrompt(g), { label: 'review: ' + g.name, phase: 'Review', schema: REVIEW_SCHEMA })))
const ok = reviews.filter(Boolean)
const missing = GROUPS.filter((g, i) => !reviews[i]).map(g => g.name)
if (missing.length) log('Reviewers that returned nothing: ' + missing.join(', '))
const nSlides = ok.reduce((n, r) => n + r.slides.length, 0)
const nFind = ok.reduce((n, r) => n + r.slides.reduce((m, s) => m + s.findings.length, 0), 0)
log(`Reviewed ${nSlides} slides; ${nFind} findings`)

phase('Synthesize')
const synth = await agent(`You are the final reviewer of a slide deck. Below are per-part reviews (JSON) produced against the rubric at ${RUBRIC}. Do NOT edit slides. Your jobs:

1. Verify every finding of severity "blocker" in the "truth" dimension against the citation records (${TALK}/REFERENCES.md, ${ROOT}/REFERENCES.md, ${TALK}/scout/*.md) and the slide text in ${TALK}/slides.md. Drop false alarms (list them in false_alarms with one line each).
2. Look across parts for consistency problems the per-part reviewers could not see: the same idea named two ways, repeated points, monotony of form across the whole deck, caption style, figure text size differences, colour-role misuse.
3. Rank fixes. "tonight" (the first list to do) = at most 15 fixes on the core path (slides without an OPTIONAL marker and outside the appendix), blockers first, then majors, each doable in about 5 minutes or less, with an estimate in minutes. Everything else goes to an "after tonight" list in the report.
4. Collect the proposed takeaway lines for all core-path content slides into "takeaways" (page, line). Improve any that repeat the header, use slop words, or all start the same way. Keep each under 20 words.
5. Write the report (markdown) to ${REPORT} with: a short summary; a scorecard table (page, title, ten scores, mean, top issue); cross-slide issues; the tonight list; the after-tonight list grouped by part; false alarms; and what was not reviewed (${SKIPPED.join('; ') || 'nothing'}). Use the Write tool for the report only.

Per-part reviews:
${JSON.stringify(ok)}`, { label: 'synthesize', phase: 'Synthesize', schema: SYNTH_SCHEMA })

return { synth, missing, reviewed: nSlides, findings: nFind }
