"""Generate the schematic figures used in FRAMING.md.

Run:  python3 figures/make_figures.py
Writes one SVG per figure next to this file. Standard library only.

Palette: white background, charcoal text, off-white panels, and greens
(dark green, fern, olive, moss). Change the constants below to restyle every figure.
"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).parent
FONT = "Helvetica, Arial, sans-serif"

# --- palette ---------------------------------------------------------------
WHITE_BG = "#FFFFFF"
CHARCOAL = "#2B2B28"
MUTE = "#5C6157"          # secondary text
RULE = "#D9DBD2"          # hairlines
OFFWHITE = "#F5F4EE"
DARK_GREEN = "#1E4D2B"
FERN = "#4F7942"
OLIVE = "#6B7A2A"
MOSS = "#8A9A5B"
DARK_TINT = "#DCE9DF"
FERN_TINT = "#E3EEDD"
OLIVE_TINT = "#EEF0D8"
MOSS_TINT = "#ECEFDF"

# style = (fill, stroke, text colour)
BRAIN = (DARK_GREEN, DARK_GREEN, "#FFFFFF")     # the brain: solid dark green
BRAIN_SOFT = (DARK_TINT, DARK_GREEN, CHARCOAL)  # things that fill the brain
DISC = (FERN_TINT, FERN, CHARCOAL)              # discovery
ENG = (OLIVE_TINT, OLIVE, CHARCOAL)             # engineering
ENV = (OFFWHITE, "#7E8378", CHARCOAL)           # the organization, neutral panels
RUN = (MOSS_TINT, MOSS, CHARCOAL)               # run records
PLAIN = (WHITE_BG, CHARCOAL, CHARCOAL)

ARROWS = [CHARCOAL, DARK_GREEN, FERN, OLIVE, MUTE]
WARNINGS = []


class Fig:
    def __init__(self, name, w, h, title, desc):
        self.name, self.w, self.h = name, w, h
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-labelledby="t d" font-family="{FONT}">',
            f'<title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>',
            "<defs>"
            + "".join(
                f'<marker id="a{i}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
                f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
                for i, c in enumerate(ARROWS)
            )
            + "</defs>",
            f'<rect width="{w}" height="{h}" fill="{WHITE_BG}"/>',
        ]
        self.text(40, 44, title, 22, bold=True, anchor="start")
        self.hline(40, w - 40, 58, DARK_GREEN, 2)

    # --- primitives -------------------------------------------------------
    def text(self, x, y, s, size=14, bold=False, fill=CHARCOAL, anchor="middle"):
        w = ' font-weight="700"' if bold else ""
        self.parts.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"{w}>{escape(s)}</text>'
        )

    def lines(self, x, y, rows, size=14, fill=CHARCOAL, anchor="middle", gap=1.32, bold_first=False, bold=False):
        """Draw several lines; y is the baseline of the first."""
        for k, s in enumerate(rows):
            self.text(x, y + k * size * gap, s, size, bold=(bold or (bold_first and k == 0)), fill=fill, anchor=anchor)

    def box(self, x, y, w, h, rows, style=PLAIN, size=14.5, bold_first=True, r=10, pad=14, sw=1.8):
        fill, stroke, ink = style
        self.rect(x, y, w, h, fill, stroke, r, sw)
        gap = 1.32
        y0 = y + h / 2 - size * gap * (len(rows) - 1) / 2 + size * 0.35
        for s in rows:
            est = len(s) * size * (0.60 if bold_first and s == rows[0] else 0.54)
            if est > w - 2 * pad + 6:
                WARNINGS.append(f"{self.name}: text may overflow box ({w}px): {s!r} ~{est:.0f}px")
        self.lines(x + w / 2, y0, rows, size, fill=ink, bold_first=bold_first, gap=gap)

    def rect(self, x, y, w, h, fill, stroke="none", r=0, sw=1.0, dash=False):
        d = ' stroke-dasharray="6 5"' if dash else ""
        self.parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'
        )

    def arrow(self, x1, y1, x2, y2, color=0, width=1.8):
        self.parts.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{ARROWS[color]}" stroke-width="{width}" '
            f'marker-end="url(#a{color})"/>'
        )

    def path(self, d, color=0, dash=False, width=1.8, arrow=True):
        ds = ' stroke-dasharray="6 5"' if dash else ""
        m = f' marker-end="url(#a{color})"' if arrow else ""
        self.parts.append(f'<path d="{d}" fill="none" stroke="{ARROWS[color]}" stroke-width="{width}"{ds}{m}/>')

    def circle(self, x, y, r, fill, stroke, sw=1.6):
        self.parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def hline(self, x1, x2, y, color=RULE, sw=1.0):
        self.parts.append(f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{color}" stroke-width="{sw}"/>')

    def save(self):
        self.parts.append("</svg>")
        (OUT / f"{self.name}.svg").write_text("\n".join(self.parts) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
def fig1():
    f = Fig("fig1-one-model-five-names", 1100, 660, "One model of the organization, five names",
            "A matrix. Rows are kinds of statement. Columns are semantic layer, ontology, data brain, "
            "company brain and factory brain. Each brain column covers more rows than the one before.")
    f.text(40, 84, "Each name is the same kind of model with a wider scope. "
                   "A filled dot means the name usually includes that kind of statement.", 14, fill=MUTE, anchor="start")
    cols = ["Semantic layer", "Ontology", "Data brain", "Company brain", "Factory brain"]
    cx = [475, 605, 735, 865, 995]
    f.rect(410, 106, 260, 512, OFFWHITE, "#7E8378", r=10, sw=1.2)
    f.rect(670, 106, 390, 512, FERN_TINT, DARK_GREEN, r=10, sw=1.6)
    f.text(540, 130, "existing kinds of artifact", 13.5, fill=MUTE)
    f.text(865, 130, "the brain, by scope (our terms)", 13.5, fill=DARK_GREEN, bold=True)
    for x, c in zip(cx, cols):
        f.text(x, 160, c, 15.5, bold=True)
    rows = [
        ("Things and how they relate", "11111"),
        ("What a field, code or unit means", "11111"),
        ("Metrics and join logic that run as queries", "10111"),
        ("Rules and constraints", "01111"),
        ("Which source is the one to trust", "00111"),
        ("Evidence and a test for each statement", "00111"),
        ("How work is done: procedures, process steps", "00011"),
        ("Machines, material flow, sensor signals", "00001"),
    ]
    y = 204
    for label, mask in rows:
        f.hline(40, 1060, y - 24)
        f.text(40, y + 5, label, 15, anchor="start")
        for x, m, k in zip(cx, mask, range(5)):
            col = DARK_GREEN if k >= 2 else CHARCOAL
            if m == "1":
                f.circle(x, y, 9.5, col, col)
            else:
                f.circle(x, y, 9.5, WHITE_BG, "#A9AEA2", 1.5)
        y += 46
    f.hline(40, 1060, y - 24)
    f.text(40, y + 8, "Built from", 15, bold=True, anchor="start")
    built = [["written", "by hand"], ["written", "by hand"], ["data", "and code"],
             ["+ documents,", "people"], ["+ machines,", "sensors"]]
    for x, b in zip(cx, built):
        f.lines(x, y + 2, b, 13.5)
    f.save()


def fig2():
    f = Fig("fig2-generic-loop", 1100, 600, "The generic problem: keep a tested model of the organization, and use it",
            "A loop. Evidence from the organization goes through discovery into the brain. The brain serves "
            "engineering and inquiry. Their results flow back to discovery and to the organization.")
    f.box(40, 190, 220, 250, ["The organization", "", "systems and data", "code and logs", "documents", "people",
                              "machines (in a factory)"], ENV)
    f.box(345, 260, 170, 110, ["Discover", "fill and repair", "the model"], DISC)
    f.box(590, 235, 200, 160, ["The brain", "tested statements", "about the", "organization"], BRAIN, size=15.5)
    f.box(860, 150, 205, 115, ["Engineer", "known work:", "build, fix, automate"], ENG)
    f.box(860, 365, 205, 115, ["Inquire", "open questions:", "explain, explore, decide"], DISC, pad=6)
    f.arrow(260, 315, 343, 315)
    f.text(302, 305, "evidence", 13, fill=MUTE)
    f.arrow(515, 315, 588, 315)
    f.text(551, 305, "writes", 13, fill=MUTE)
    f.arrow(790, 285, 858, 220, 1)
    f.arrow(790, 345, 858, 412, 1)
    f.text(962, 286, "result: a built thing, pass or fail", 13, fill=MUTE)
    f.text(962, 501, "result: a finding, and how sure", 13, fill=MUTE)
    f.path("M 962 512 L 962 540 L 430 540 L 430 372", 2, dash=True)
    f.text(696, 532, "failures and findings propose new statements", 13, fill=FERN, bold=True)
    f.path("M 962 150 L 962 116 L 150 116 L 150 188", 3, dash=True)
    f.text(556, 108, "engineering changes the systems", 13, fill=OLIVE, bold=True)
    f.text(550, 578, "Goal: more work done right, and more unknowns reduced, per unit of cost.", 15, bold=True)
    f.save()


def fig3():
    f = Fig("fig3-engineering-vs-discovery", 1100, 650, "Two uses of the brain: engineering and discovery",
            "Two lanes. Engineering goes from a specification to a build to a check to pass or fail. Discovery goes "
            "from an unknown to a question or hypothesis to a test to a finding, and loops. The brain sits between "
            "and serves both.")
    xs = [225, 440, 655, 870]
    f.text(40, 145, "ENGINEERING", 16, bold=True, fill=OLIVE, anchor="start")
    f.lines(40, 168, ["we know", "what we want"], 13.5, fill=MUTE, anchor="start")
    e = [["A specification", "exists"], ["Build or", "change it"], ["Check against", "the specification"], ["Pass or fail"]]
    for x, r in zip(xs, e):
        f.box(x, 115, 190, 80, r, ENG, bold_first=False)
    for a, b in zip(xs, xs[1:]):
        f.arrow(a + 190, 155, b - 2, 155, 3)
    f.text(225, 222, "Fixed in advance: the goal and the test.", 13.5, anchor="start")
    f.text(225, 242, "Judged by: share of tasks done right, and cost.", 13.5, anchor="start")
    f.text(225, 262, "Examples: build a reporting table, fix a pipeline, compute a defined metric.", 13.5, fill=MUTE, anchor="start")
    f.box(225, 300, 835, 64, ["The brain serves both"], BRAIN, size=16.5)
    f.arrow(410, 300, 410, 272, 1)
    f.text(424, 291, "the right tables, joins and rules", 13, fill=DARK_GREEN, anchor="start", bold=True)
    f.arrow(410, 364, 410, 394, 1)
    f.text(424, 384, "a vocabulary, valid joins, and a record of what is already believed", 13, fill=DARK_GREEN,
           anchor="start", bold=True)
    f.text(40, 435, "DISCOVERY", 16, bold=True, fill=FERN, anchor="start")
    f.lines(40, 458, ["we do not", "know yet"], 13.5, fill=MUTE, anchor="start")
    d = [["Something is", "not known"], ["Form a question", "or a hypothesis"], ["Test it against", "evidence"],
         ["A finding, and", "how sure we are"]]
    for x, r in zip(xs, d):
        f.box(x, 405, 190, 80, r, DISC, bold_first=False)
    for a, b in zip(xs, xs[1:]):
        f.arrow(a + 190, 445, b - 2, 445, 2)
    f.path("M 965 487 L 965 516 L 320 516 L 320 489", 2, dash=True)
    f.text(642, 509, "a finding raises the next question", 13, fill=FERN, bold=True)
    f.text(225, 550, "Fixed in advance: neither the question nor the test.", 13.5, anchor="start")
    f.text(225, 570, "Judged by: findings that hold up when checked again, and cost.", 13.5, anchor="start")
    f.text(225, 590, "Examples: which tables matter, why output fell, what is not being measured.", 13.5, fill=MUTE, anchor="start")
    f.save()


def fig4():
    f = Fig("fig4-kinds-of-not-knowing", 1100, 650, "Kinds of not-knowing, from none to the most open",
            "Six steps of rising height. Step zero is engineering, where nothing is unknown. Steps one and two, "
            "where is it and what does it mean, fill the brain. Steps three to five, why did it happen, what if we "
            "act, and what are we not asking, use the brain.")
    steps = [
        (["We know what", "to build"], ["Engineering"], ENG),
        (["Where is it?"], ["Find:", "catalog, search"], BRAIN_SOFT),
        (["What does", "it mean?"], ["Define:", "meaning, identity,", "which source to trust"], BRAIN_SOFT),
        (["Why did it", "happen?"], ["Explain:", "hypotheses", "and tests"], DISC),
        (["What if", "we act?"], ["Predict:", "experiments,", "forecasts"], DISC),
        (["What are we", "not asking?"], ["Explore:", "surprise against", "what is believed"], DISC),
    ]
    base, w, x0, step = 510, 160, 80, 168
    for i, (q, how, style) in enumerate(steps):
        h = 150 + i * 50
        x, y = x0 + i * step, base - h
        f.rect(x, y, w, h, style[0], style[1], r=8, sw=1.8)
        f.lines(x + w / 2, y + 30, q, 15.5, bold=True)
        f.lines(x + w / 2, base - 18 - (len(how) - 1) * 17, how, 13, gap=1.3)
        f.text(x + w / 2, y - 10, str(i), 14, bold=True, fill=style[1])
    f.arrow(52, base, 52, 130, 4)
    f.parts.append(f'<text x="38" y="340" font-size="13" fill="{MUTE}" text-anchor="middle" '
                   f'transform="rotate(-90 38 340)">more is unknown</text>')

    def bracket(xa, xb, label, sub, col):
        f.path(f"M {xa} {base + 14} L {xa} {base + 24} L {xb} {base + 24} L {xb} {base + 14}", 4, arrow=False)
        f.text((xa + xb) / 2, base + 46, label, 14.5, bold=True, fill=col)
        f.text((xa + xb) / 2, base + 66, sub, 13, fill=MUTE)
    bracket(80, 240, "engineering", "nothing is unknown", OLIVE)
    bracket(248, 576, "about the organization", "these fill the brain", DARK_GREEN)
    bracket(584, 1080, "in the data and the operations", "these use the brain", FERN)
    f.text(550, 622, "The first two kinds of discovery build the model. The last three need the model to work at all.",
           14.5, bold=True)
    f.save()


def fig5():
    f = Fig("fig5-with-and-without-the-brain", 1100, 580, "With and without the brain",
            "Three stages. With no brain the agent explores the raw warehouse on every task. Discovery then builds "
            "the brain from data, code and documents. With the brain, engineering and open discovery start from "
            "tested statements, and their results return as new statements.")
    panels = [
        (40, "1. No brain", ENV, ["The agent explores the raw", "warehouse on every task.", "",
                                   "It pays the same search", "cost each time.", "",
                                   "A wrong join gives a", "confident wrong answer."]),
        (390, "2. Building the brain", BRAIN_SOFT, ["Discovery reads the data,", "the code and the documents.", "",
                                                     "It writes statements,", "each with a test.", "",
                                                     "Only statements that pass", "their test are kept."]),
        (740, "3. With the brain", DISC, ["Engineering starts from the", "right tables and rules.", "",
                                           "Open discovery has a vocabulary", "and a record of beliefs.", "",
                                           "Results come back as", "new statements."]),
    ]
    for x, title, style, rows in panels:
        f.rect(x, 120, 320, 300, style[0], style[1], r=12, sw=1.8)
        f.text(x + 160, 156, title, 17, bold=True)
        f.hline(x + 24, x + 296, 172, style[1], 1.4)
        f.lines(x + 160, 206, rows, 14.5, gap=1.42)
    f.arrow(362, 270, 388, 270)
    f.arrow(712, 270, 738, 270)
    f.path("M 900 422 L 900 460 L 550 460 L 550 424", 2, dash=True)
    f.text(725, 452, "failures and findings propose statements", 13, fill=FERN, bold=True)
    f.box(40, 492, 1020, 58,
          ["What the experiments compare: stage 1 against stage 3, with the brain written by hand or by discovery."],
          PLAIN, 15, bold_first=False, sw=1.4)
    f.save()


def fig6():
    f = Fig("fig6-representation", 1100, 680, "Representing the brain: our own thin envelope, payloads in existing formats",
            "A three column table. Left, eight things a representation must do. Middle, the field of the entry "
            "envelope that covers each. Right, existing tool families that already cover it.")
    f.text(40, 84, "Start from what a representation must do, then reuse a format wherever one already does it.",
           14, fill=MUTE, anchor="start")
    f.text(185, 122, "It must", 15.5, bold=True)
    f.text(480, 122, "Envelope field (ours)", 15.5, bold=True, fill=DARK_GREEN)
    f.text(845, 122, "Existing formats and tools", 15.5, bold=True)
    rows = [
        ("Refer", "point at a real table, column or machine", "anchors", ["catalogs and lineage standards:", "OpenMetadata, DataHub, OpenLineage"]),
        ("Assert", "state something of a known type", "type, statement", ["ontology and schema languages:", "OWL, SHACL, LinkML"]),
        ("Execute", "turn metrics and joins into queries", "payload", ["semantic layers: MetricFlow, Cube, Malloy,", "Apache Ossie. Graph over SQL: Ontop"]),
        ("Test", "carry a check that can be run", "check", ["data tests: dbt tests,", "Great Expectations, Soda"]),
        ("Justify", "carry evidence and where it came from", "evidence, found_by", ["no ready format found", "in this search"]),
        ("Evolve", "versions, status, when it is valid", "status, valid_for", ["git; agent memory stores", "that track time"]),
        ("Deliver", "reach a model within a budget", "built from entries", ["files, or one search tool"]),
        ("Govern", "who may see or change it", "left for later", ["catalog permissions"]),
    ]
    y = 142
    for need, what, field, tools in rows:
        f.rect(40, y, 290, 54, OFFWHITE, "#7E8378", r=8, sw=1.3)
        f.text(56, y + 23, need, 15, bold=True, anchor="start")
        f.text(56, y + 43, what, 12.5, fill=MUTE, anchor="start")
        later = field == "left for later"
        if later:
            f.rect(385, y + 8, 190, 38, WHITE_BG, MUTE, r=19, sw=1.4, dash=True)
            f.text(480, y + 32, field, 13.5, fill=MUTE)
        else:
            f.rect(385, y + 8, 190, 38, DARK_GREEN, DARK_GREEN, r=19, sw=1.4)
            f.text(480, y + 32, field, 13.5, bold=True, fill="#FFFFFF")
        missing = tools[0].startswith("no ready")
        if missing:
            f.rect(630, y, 430, 54, DARK_TINT, DARK_GREEN, r=8, sw=1.8, dash=True)
            f.lines(645, y + 23, tools, 13.5, anchor="start", gap=1.4, bold=True, fill=DARK_GREEN)
        else:
            f.rect(630, y, 430, 54, WHITE_BG, CHARCOAL, r=8, sw=1.2)
            f.lines(645, y + (23 if len(tools) == 2 else 32), tools, 13.5, anchor="start", gap=1.4)
        f.arrow(330, y + 27, 383, y + 27, 4, width=1.3)
        f.arrow(575, y + 27, 628, y + 27, 4, width=1.3)
        y += 62
    f.text(550, 660, "The envelope is the only new piece. Read status for every tool named here is in FRAMING.md, section 7.",
           13.5, fill=MUTE)
    f.save()


def fig7():
    f = Fig("fig7-layers-and-run-modes", 1100, 640, "Six data layers and three run modes",
            "A stack of six layers from source data up to run records, beside a grid showing which layers the "
            "build, task and improve modes read and write.")
    layers = [
        ("L5 Runs", "traces, verdicts, cost, failure labels", RUN),
        ("L4 Context", "index, cards and briefs built for one run", DISC),
        ("L3 Brain", "statements, each with evidence and a test", BRAIN),
        ("L2 Evidence", "profiles, lineage, value overlaps (regenerable)", PLAIN),
        ("L1 Transformation code", "the shipped dbt project; one copy per trial", ENV),
        ("L0 Source data", "the warehouse file, read-only", ENV),
    ]
    grid = {
        "L5 Runs": ["", "writes", "reads*"],
        "L4 Context": ["", "reads", ""],
        "L3 Brain": ["writes", "reads", "writes"],
        "L2 Evidence": ["writes", "", "reads"],
        "L1 Transformation code": ["reads", "writes", ""],
        "L0 Source data": ["reads", "reads", "reads"],
    }
    mx = [735, 865, 995]
    for x, m, s in zip(mx, ["Build", "Task", "Improve"], ["before any ticket", "one ticket, sealed", "after the runs"]):
        f.text(x, 108, m, 16, bold=True)
        f.text(x, 127, s, 12.5, fill=MUTE)
    y = 146
    for name, what, style in layers:
        f.rect(40, y, 610, 62, style[0], style[1], r=8, sw=1.6)
        sub = "#DDE8DF" if style is BRAIN else MUTE
        f.text(58, y + 27, name, 15.5, bold=True, anchor="start", fill=style[2])
        f.text(58, y + 47, what, 13, fill=sub, anchor="start")
        for x, cell in zip(mx, grid[name]):
            if cell.startswith("writes"):
                f.rect(x - 50, y + 14, 100, 34, DARK_GREEN, DARK_GREEN, r=17)
                f.text(x, y + 36, cell, 13.5, bold=True, fill="#FFFFFF")
            elif cell.startswith("reads"):
                f.rect(x - 50, y + 14, 100, 34, WHITE_BG, CHARCOAL, r=17, sw=1.4)
                f.text(x, y + 36, cell, 13.5)
            else:
                f.hline(x - 12, x + 12, y + 31, "#A9AEA2", 1.4)
        y += 70
    f.text(40, 590, "* development tasks only. Held-out results never reach the improve mode.", 13.5, anchor="start")
    f.text(40, 612, "Sealed off from the build and improve modes: every task's reference solution and its tests.",
           13.5, bold=True, anchor="start")
    f.save()


def fig8():
    f = Fig("fig8-brain-levels", 1100, 640, "What a brain holds: five levels",
            "Five stacked levels. From the bottom: descriptive, relational, normative, dynamic, predictive. Each "
            "row gives what the level states, an example, who reaches it today and the question it answers.")
    f.text(40, 84, "Each level needs the ones below it. The first version covers levels 1 to 3.", 14, fill=MUTE, anchor="start")
    f.text(140, 116, "Level", 14.5, bold=True)
    f.text(270, 116, "It states, with an example", 14.5, bold=True, anchor="start")
    f.text(760, 116, "Reached today by", 14.5, bold=True)
    f.text(970, 116, "Question it answers", 14.5, bold=True)
    rows = [
        ("5", "Predictive", "What would happen if we act", '"a 5% price rise cuts orders by 3%"',
         ["business world models,", "digital twins"], "What if we act?", False),
        ("4", "Dynamic", "How things change: processes, states, events", '"an order ships within two days of payment"',
         ["process models,", "operational ontologies"], "Why did it happen?", False),
        ("3", "Normative", "Rules, constraints and policies", '"revenue excludes test accounts"',
         ["ontologies, data tests"], "What must hold?", True),
        ("2", "Relational", "How things connect, and which source to trust", '"order lines join products on product_id"',
         ["semantic layers,", "ontologies"], "What does it mean?", True),
        ("1", "Descriptive", "What exists and what it means", '"status 7 means cancelled"',
         ["catalogs, semantic layers"], "Where is it?", True),
    ]
    y = 132
    for num, name, states, example, reach, question, first in rows:
        tint, edge = (DARK_TINT, DARK_GREEN) if first else (FERN_TINT, FERN)
        f.rect(40, y, 1020, 78, tint, edge, r=10, sw=1.6)
        f.rect(40, y, 200, 78, edge, edge, r=10)
        f.text(72, y + 47, num, 26, bold=True, fill="#FFFFFF")
        f.text(100, y + 45, name, 17, bold=True, fill="#FFFFFF", anchor="start")
        f.text(270, y + 33, states, 15, bold=True, anchor="start")
        f.text(270, y + 57, example, 13.5, fill=MUTE, anchor="start")
        f.lines(760, y + (45 if len(reach) == 1 else 36), reach, 13.5)
        f.text(970, y + 45, question, 14.5, bold=True, fill=edge)
        y += 88
    f.text(40, 596, "Levels 1 to 3 can be built from data and code. Levels 4 and 5 need event data and experiments.",
           14, bold=True, anchor="start")
    f.text(40, 618, "Examples are illustrative.", 12.5, fill=MUTE, anchor="start")
    f.save()


def fig9():
    f = Fig("fig9-modules", 1100, 660, "Two components: the brain and the harness",
            "Three zones. Left, the organization or benchmark environment. Middle, the harness with its three "
            "agents and supporting modules. Right, the brain with its layers. Environment connectors join the "
            "first two, brain connectors join the last two.")
    # zone frames
    f.rect(40, 96, 250, 484, OFFWHITE, "#7E8378", r=12, sw=1.4)
    f.rect(370, 96, 330, 484, WHITE_BG, CHARCOAL, r=12, sw=1.8)
    f.rect(780, 96, 280, 484, DARK_TINT, DARK_GREEN, r=12, sw=1.8)
    f.text(165, 126, "THE ORGANIZATION", 14, bold=True)
    f.text(165, 145, "or a benchmark environment", 12.5, fill=MUTE)
    f.text(535, 126, "THE HARNESS", 14, bold=True)
    f.text(535, 145, "does the work; built on LangGraph", 12.5, fill=MUTE)
    f.text(920, 126, "THE BRAIN", 14, bold=True, fill=DARK_GREEN)
    f.text(920, 145, "one portable folder", 12.5, fill=MUTE)
    # organization contents
    for k, s in enumerate(["warehouse and databases", "transformation code", "documents", "logs and events",
                           "tasks and their hidden checks"]):
        f.box(58, 170 + k * 78, 214, 60, [s], PLAIN, size=14, bold_first=False, sw=1.2)
    # harness contents
    f.box(388, 164, 294, 56, ["Discover", "fills and repairs the brain"], DISC, size=14)
    f.box(388, 228, 294, 56, ["Engineer", "does known work"], ENG, size=14)
    f.box(388, 292, 294, 56, ["Inquire", "answers open questions"], DISC, size=14)
    f.box(388, 372, 294, 56, ["Probe and evidence tools", "learn and read the environment"], PLAIN, size=14, sw=1.3)
    f.box(388, 436, 294, 56, ["Task sets and runner", "experiments, traces, cost"], RUN, size=14)
    f.box(388, 500, 294, 56, ["Evaluation and loops", "scores, comparisons, improvement"], RUN, size=14)
    # brain contents
    f.box(796, 164, 248, 62, ["Interface", "read, propose, check, export"], BRAIN, size=14)
    f.box(796, 238, 248, 62, ["Pages and search index", "derived"], PLAIN, size=14, sw=1.3)
    f.box(796, 312, 248, 62, ["Graph view", "derived"], PLAIN, size=14, sw=1.3)
    f.box(796, 386, 248, 62, ["Typed statements", "the source of truth"], BRAIN, size=14)
    f.box(796, 460, 248, 62, ["Evidence", "what each statement rests on"], PLAIN, size=14, sw=1.3)
    # connectors
    f.arrow(292, 316, 368, 316, 0)
    f.arrow(368, 346, 292, 346, 0)
    f.lines(330, 284, ["environment", "connectors"], 12.5, fill=CHARCOAL, bold=True, gap=1.2)
    f.arrow(702, 316, 778, 316, 1)
    f.arrow(778, 346, 702, 346, 1)
    f.lines(740, 284, ["brain", "connectors"], 12.5, fill=DARK_GREEN, bold=True, gap=1.2)
    f.text(550, 618, "The brain never touches the organization directly. Everything passes through the harness.",
           14.5, bold=True)
    f.text(550, 640, "That is what lets one brain work with any harness, and one harness with any environment.",
           13.5, fill=MUTE)
    f.save()


def fig10():
    f = Fig("fig10-experiment-slots", 1100, 600, "One project, many experiments",
            "Five slots: environment, task set, brain, agent and evaluation. An experiment picks one item from "
            "each slot, states a question and a budget, and produces runs, traces and one notebook.")
    f.text(40, 84, "An experiment picks one item from each slot and states the question it answers.", 14,
           fill=MUTE, anchor="start")
    slots = [
        ("Environment", ["data-eng-bench", "ADE-bench", "KramaBench", "our own, later"]),
        ("Task set", ["development", "test", "held-out", "vague-ticket variants"]),
        ("Brain", ["none", "profile cards", "hand-written", "discovered"]),
        ("Agent", ["Engineer", "Inquire", "model tier", "reference agent"]),
        ("Evaluation", ["tasks resolved", "cost", "brain quality", "transfer"]),
    ]
    for i, (name, opts) in enumerate(slots):
        x = 40 + i * 208
        f.rect(x, 110, 188, 236, WHITE_BG, DARK_GREEN, r=10, sw=1.6)
        f.rect(x, 110, 188, 46, DARK_GREEN, DARK_GREEN, r=10)
        f.rect(x, 134, 188, 22, DARK_GREEN, DARK_GREEN)
        f.text(x + 94, 140, name, 16, bold=True, fill="#FFFFFF")
        for k, o in enumerate(opts):
            yy = 190 + k * 40
            f.circle(x + 22, yy - 5, 4, MOSS, MOSS)
            f.text(x + 36, yy, o, 14, anchor="start")
        f.arrow(x + 94, 348, x + 94, 388, 4, width=1.4)
    f.box(40, 392, 1020, 64, ["Experiment file", "one choice per slot, the question it answers, and the budget"],
          BRAIN_SOFT, size=15)
    f.arrow(550, 458, 550, 492, 0)
    f.box(40, 496, 1020, 64, ["Runs, then traces, then one notebook with the result"], RUN, size=15, bold_first=False)
    f.save()


def fig11():
    f = Fig("fig11-evaluation-map", 1100, 640, "What we evaluate",
            "Eight cards: probe, builder, brain itself, effect on work, agent, transfer, loops and inquiry. Each "
            "gives the question, the measure and who judges. The first four are in the first proof of concept.")
    f.text(40, 84, "Eight things, each with its own measure. A filled badge means it is in the first proof of concept.",
           14, fill=MUTE, anchor="start")
    cards = [
        ("1", "Probe", ["Does the harness learn a new", "environment by itself?"],
         ["manual steps needed"], "a person", True),
        ("2", "Builder", ["How well does Discover", "fill the brain?"],
         ["statements kept per dollar;", "same result on a rerun"], "checks and reruns", True),
        ("3", "Brain itself", ["Is the brain right", "and complete?"],
         ["checks passing; known joins", "recovered; conflicts"], "queries on the data", True),
        ("4", "Effect on work", ["Does a brain change", "task results?"],
         ["tasks resolved; cost;", "exploratory queries"], "the hidden check", True),
        ("5", "Agent", ["Does it hold with", "other models?"],
         ["same brain, smaller model,", "a second agent"], "the hidden check", False),
        ("6", "Transfer", ["Does the procedure work", "elsewhere, unchanged?"],
         ["gain on a new environment", "over gain at home"], "the hidden check", False),
        ("7", "Loops", ["Do improvements", "survive?"],
         ["edits that still help", "on held-out tasks"], "the hidden check", False),
        ("8", "Inquiry", ["Are findings true", "and new?"],
         ["match with planted findings;", "a panel of judges"], "gold, then judges", False),
    ]
    for i, (num, title, q, measure, judge, first) in enumerate(cards):
        x, y = 40 + (i % 4) * 258, 110 + (i // 4) * 246
        f.rect(x, y, 245, 222, WHITE_BG if not first else DARK_TINT, DARK_GREEN if first else "#7E8378", r=10,
               sw=1.8 if first else 1.3)
        if first:
            f.circle(x + 28, y + 32, 15, DARK_GREEN, DARK_GREEN)
            f.text(x + 28, y + 37, num, 15, bold=True, fill="#FFFFFF")
        else:
            f.circle(x + 28, y + 32, 15, WHITE_BG, MUTE)
            f.text(x + 28, y + 37, num, 15, bold=True, fill=MUTE)
        f.text(x + 54, y + 38, title, 16, bold=True, anchor="start")
        f.lines(x + 16, y + 76, q, 13.5, anchor="start", gap=1.35)
        f.hline(x + 16, x + 229, y + 112, "#A9AEA2")
        f.text(x + 16, y + 134, "Measure", 12.5, bold=True, anchor="start", fill=DARK_GREEN)
        f.lines(x + 16, y + 153, measure, 12.5, anchor="start", gap=1.4)
        f.text(x + 16, y + 204, "Judged by: " + judge, 12.5, anchor="start", fill=MUTE)
    f.save()


def fig12():
    f = Fig("fig12-inside-the-brain", 1100, 720, "Inside the brain: six layers, one source of truth",
            "A stack. From the top: interface, search index, pages, graph view, typed statements, evidence. "
            "Below them, outside the brain, the organization. Typed statements are the source of truth; the "
            "index, pages and graph are derived from them.")
    f.text(40, 84, "Only the typed statements and their evidence are written. Everything above them can be rebuilt.",
           14, fill=MUTE, anchor="start")
    f.text(150, 116, "Layer", 14.5, bold=True)
    f.text(290, 116, "Holds", 14.5, bold=True, anchor="start")
    f.text(900, 116, "Form on disk", 14.5, bold=True)
    rows = [
        ("6", "Interface", "read, propose, check, export", "Python calls, agent tools, plain files", "iface"),
        ("5", "Search index", "finds statements by words; by meaning, later", "derived, rebuildable", "derived"),
        ("4", "Pages", "one readable page per entity, table and system", "markdown, generated", "derived"),
        ("3", "Graph view", "things, joins, identity links, lineage", "derived from statements", "derived"),
        ("2", "Typed statements", "each with evidence, a test, a status, a validity", "one YAML file each, in git", "truth"),
        ("1", "Evidence", "profiles, lineage, samples, extracts, traces", "JSON files, regenerable", "base"),
    ]
    y = 132
    for num, name, holds, form, kind in rows:
        if kind == "truth":
            fill, edge, ink, sub = DARK_GREEN, DARK_GREEN, "#FFFFFF", "#DDE8DF"
        elif kind == "derived":
            fill, edge, ink, sub = FERN_TINT, FERN, CHARCOAL, MUTE
        elif kind == "iface":
            fill, edge, ink, sub = OLIVE_TINT, OLIVE, CHARCOAL, MUTE
        else:
            fill, edge, ink, sub = WHITE_BG, CHARCOAL, CHARCOAL, MUTE
        f.rect(40, y, 1020, 66, fill, edge, r=10, sw=1.6)
        f.text(70, y + 42, num, 22, bold=True, fill=ink)
        f.text(96, y + 40, name, 16, bold=True, fill=ink, anchor="start")
        f.text(290, y + 40, holds, 14.5, fill=ink, anchor="start")
        f.text(900, y + 40, form, 13.5, fill=sub)
        y += 74
    # outside the brain
    f.rect(40, y + 14, 1020, 60, OFFWHITE, "#7E8378", r=10, sw=1.4, dash=True)
    f.text(96, y + 50, "The organization", 16, bold=True, anchor="start")
    f.text(290, y + 50, "data, code, documents, logs", 14.5, anchor="start")
    f.text(900, y + 50, "outside: pointed at, never copied", 13.5, fill=MUTE)
    f.text(40, 690, "A brain is one folder: statements, evidence, generated pages and a manifest. Copy the folder and the brain moves.",
           14, bold=True, anchor="start")
    f.save()


def fig13():
    f = Fig("fig13-using-the-brain", 1100, 600, "Five ways the harness uses the brain",
            "Five cards along the timeline of one task. Before the model acts: push. While it acts: pull, "
            "compile and constrain. After it acts: verify. Push, constrain and verify are decided by the "
            "harness; pull by the model; in compile the model picks and the brain computes.")
    f.text(40, 84, "Dark cards are decided by the harness. Light cards leave the choice to the model.", 14,
           fill=MUTE, anchor="start")
    # timeline
    f.arrow(40, 150, 1060, 150, 4, width=1.6)
    for x1, x2, label in [(40, 236, "Before the model acts"), (246, 854, "While it acts"), (864, 1060, "After it acts")]:
        f.text((x1 + x2) / 2, 132, label, 14.5, bold=True)
        f.path(f"M {x1} 162 L {x1} 170 L {x2} 170 L {x2} 162", 4, arrow=False, width=1.2)
    cards = [
        ("Push", "the harness decides", ["A node picks the", "statements this ticket", "needs and shows them", "to the model."],
         "the brief node", "dark"),
        ("Pull", "the model decides", ["The agent calls a", "brain tool when it", "thinks it needs one."],
         "tools", "light"),
        ("Compile", "model picks, brain computes", ["The agent names a", "metric or a join path.", "Code writes the query", "from tested statements."],
         "a compile tool", "mid"),
        ("Constrain", "the harness decides", ["Each query is checked", "against the brain", "before it runs."],
         "a guard on the query tool", "dark"),
        ("Verify", "the harness decides", ["The brain's rules run", "as tests on the", "agent's output."],
         "the self-check node", "dark"),
    ]
    for i, (name, who, body, lives, kind) in enumerate(cards):
        x, y, w, h = 40 + i * 206, 190, 196, 300
        if kind == "dark":
            fill, edge, ink, sub = DARK_GREEN, DARK_GREEN, "#FFFFFF", "#DDE8DF"
        elif kind == "mid":
            fill, edge, ink, sub = DARK_TINT, DARK_GREEN, CHARCOAL, MUTE
        else:
            fill, edge, ink, sub = WHITE_BG, CHARCOAL, CHARCOAL, MUTE
        f.rect(x, y, w, h, fill, edge, r=12, sw=1.8)
        f.text(x + w / 2, y + 40, name, 19, bold=True, fill=ink)
        f.text(x + w / 2, y + 64, who, 12.5, fill=sub)
        f.hline(x + 18, x + w - 18, y + 82, sub, 1.0)
        f.lines(x + w / 2, y + 116, body, 14, fill=ink, gap=1.45)
        f.text(x + w / 2, y + 252, "Lives in", 12, bold=True, fill=sub)
        f.text(x + w / 2, y + 272, lives, 13, fill=ink)
    f.text(550, 530, "The model reads, chooses and writes. The brain's graph, compiler and checks do what can be computed.",
           14.5, bold=True)
    f.text(550, 556, "A tool server is for other people's agents. Inside our harness these are direct calls.", 13.5,
           fill=MUTE)
    f.save()


def fig14():
    f = Fig("fig14-statement-life", 1100, 620, "How a statement lives, and the loops that move it",
            "A state diagram. Three loops produce candidates: discover, refresh and learn. A candidate becomes "
            "tested when its check passes, and endorsed when a person approves it. A tested or endorsed statement "
            "becomes stale when its check fails or what it points at changes. A stale statement is repaired back "
            "to tested, or retired with an end date.")
    f.text(40, 84, "Three loops propose. Only a passing check admits. Nothing is deleted.", 14, fill=MUTE, anchor="start")
    # sources of candidates
    srcs = [("Discover", "the first build", DISC), ("Refresh loop", "after something changed", ENG),
            ("Learning loop", "after failed tasks", DISC)]
    for k, (name, sub, style) in enumerate(srcs):
        f.box(40, 130 + k * 96, 200, 76, [name, sub], style, size=14)
        f.arrow(240, 168 + k * 96, 298, 250, 4, width=1.4)
    f.text(140, 436, "each proposes one small edit,", 12.5, fill=MUTE)
    f.text(140, 454, "never a rewrite of the brain", 12.5, fill=MUTE)
    # states
    f.box(300, 212, 170, 78, ["Candidate", "proposed"], PLAIN, size=15)
    f.box(560, 212, 170, 78, ["Tested", "delivered to agents"], BRAIN_SOFT, size=15)
    f.box(850, 212, 170, 78, ["Endorsed", "approved by a person"], BRAIN, size=15)
    f.box(560, 420, 170, 78, ["Stale", "held back"], ENG, size=15)
    f.box(850, 420, 170, 78, ["Retired", "kept, with an end date"], ENV, size=15)
    # transitions
    f.arrow(470, 251, 558, 251, 1)
    f.lines(514, 222, ["its check", "passes"], 12.5, fill=DARK_GREEN, bold=True, gap=1.2)
    f.arrow(730, 251, 848, 251, 1)
    f.lines(790, 222, ["a person", "endorses it"], 12.5, fill=DARK_GREEN, bold=True, gap=1.2)
    f.arrow(620, 290, 620, 418, 3)
    f.path("M 935 290 L 935 350 L 690 350 L 690 418", 3)
    f.lines(925, 318, ["its check fails, or what it points at changed"], 12.5, fill=OLIVE, bold=True, anchor="end")
    f.path("M 560 459 L 510 459 L 510 300 L 558 276", 1, dash=True)
    f.lines(446, 372, ["repaired and", "checked again"], 12.5, fill=DARK_GREEN, bold=True, gap=1.2)
    f.arrow(730, 459, 848, 459, 4)
    f.lines(790, 430, ["cannot be", "repaired"], 12.5, fill=MUTE, bold=True, gap=1.2)
    f.path("M 385 290 L 385 540 L 935 540 L 935 500", 4, dash=True)
    f.text(660, 532, "a candidate whose check fails is retired too", 12.5, fill=MUTE)
    f.text(550, 590, "A retired statement keeps the dates it was true and the dates we believed it.", 14.5, bold=True)
    f.save()


def fig15():
    f = Fig("fig15-trace-to-change", 1100, 660, "From a trace to a kept change",
            "A loop of five steps: run one task in one setting; keep the trace and the record; detect trouble "
            "with rules and blame one part; make one change to one part only; rerun the same tasks and compare. "
            "A change is kept only if the gain is larger than the run-to-run spread. One change means a "
            "statement in the brain, or one of nine parts of the harness: prompt, graph, tool definitions, "
            "tool set, context handling, brain use, model per role, sandbox, budget. Four guards apply.")
    f.text(40, 84, "A run leaves a trace. Rules read it first. One part changes at a time. The environment's own check decides.",
           14, fill=MUTE, anchor="start")
    steps = [
        (["Run", "one task, one setting"], RUN),
        (["Trace and record", "steps, cost, verdict"], RUN),
        (["Detect and blame", "rules, then a diff"], PLAIN),
        (["One change", "to one part only"], ENG),
        (["Rerun and compare", "same tasks, paired"], DISC),
    ]
    for k, (rows, style) in enumerate(steps):
        x = 40 + k * 210
        f.box(x, 120, 176, 84, rows, style, size=13.5)
        if k:
            f.arrow(x - 34, 162, x - 2, 162, 1)
    f.path("M 968 204 L 968 244 L 128 244 L 128 208", 1, dash=True)
    f.rect(246, 232, 608, 24, WHITE_BG)
    f.text(550, 249, "kept only if the gain is larger than the run-to-run spread; otherwise discarded",
           13, bold=True, fill=DARK_GREEN)

    f.text(40, 296, "One change means one of these", 15, bold=True, anchor="start")
    f.rect(40, 310, 330, 170, DARK_TINT, DARK_GREEN, 10, 1.8)
    f.text(205, 338, "The brain", 15, bold=True)
    f.lines(205, 368, ["one statement added,", "repaired or retired"], 13.5, gap=1.3)
    f.lines(205, 420, ["proposed by the learning or refresh loop,", "admitted only by its own check"],
            12.5, fill=MUTE, gap=1.3)

    f.rect(400, 310, 660, 170, OLIVE_TINT, OLIVE, 10, 1.8)
    f.text(730, 338, "The harness", 15, bold=True)
    parts = ["prompt", "graph", "tool definitions", "tool set", "context handling", "brain use",
             "model per role", "sandbox", "budget"]
    for k, name in enumerate(parts):
        f.box(420 + (k % 3) * 210, 352 + (k // 3) * 40, 196, 30, [name], PLAIN, size=13, bold_first=False, r=6, sw=1.2)

    f.rect(40, 508, 1020, 84, OFFWHITE, "#7E8378", 10, 1.4)
    f.text(60, 536, "Guards", 14, bold=True, anchor="start")
    f.lines(150, 536, ["Development tasks only", "Test set every few rounds, held-out set once"],
            13, anchor="start", gap=1.75)
    f.lines(560, 536, ["The part that proposes a change never grades it",
                       "Every kept change is a commit with its records"], 13, anchor="start", gap=1.75)
    f.text(550, 632, "A trace says where to look. Only a rerun says whether the change helped.", 14.5, bold=True)
    f.save()


def fig16():
    f = Fig("fig16-the-whole-idea", 1100, 760, "The whole idea: from sources to clean execution",
            "A stack read from the bottom. Sources: tables and data lakes, ERP and other application systems, "
            "code, documents, logs and traces. Discover extracts four kinds of statement from them: structure, "
            "meaning, logic and policy, actions and dynamics. The engine has three parts: a representation, "
            "which is the brain; a runtime with no model inside that checks, compiles, guards, acts and "
            "refreshes; and serving. Agents, pipelines, and workflows and apps use the engine through three "
            "contracts: read what things mean, compute from tested logic, act through a guard.")
    f.text(40, 84, "Four kinds of statement are extracted. One engine holds and runs them. Everything else works through it.",
           14, fill=MUTE, anchor="start")

    f.text(40, 118, "Who uses it", 14.5, bold=True, anchor="start")
    users = [["Agents", "ours, and other people's"], ["Pipelines", "scheduled jobs and their tests"],
             ["Workflows and apps", "with people in the loop"]]
    for k, rows in enumerate(users):
        x = 40 + k * 350
        f.box(x, 130, 320, 66, rows, PLAIN, size=13.5)
        f.arrow(x + 160, 198, x + 160, 250, 1)

    f.rect(40, 252, 1020, 216, OFFWHITE, "#7E8378", 10, 1.4)
    f.text(60, 278, "The engine", 15, bold=True, anchor="start")
    f.text(1040, 278, "three ways in:  read what things mean  ·  compute from tested logic  ·  act through a guard",
           13, bold=True, fill=DARK_GREEN, anchor="end")
    f.box(60, 292, 310, 158, ["Representation", "typed statements, each with", "evidence and a test;",
                              "graph and pages built from them", "state: the core exists"], BRAIN, size=13)
    f.box(395, 292, 310, 158, ["Runtime", "check · compile · guard", "act · refresh",
                               "no model inside", "state: check only"], BRAIN_SOFT, size=13)
    f.box(730, 292, 310, 158, ["Serving", "Python calls, agent tools,", "files, a tool server,",
                               "standard exports", "state: Python calls only"], PLAIN, size=13)

    f.text(40, 512, "What Discover extracts", 14.5, bold=True, anchor="start")
    kinds = [(["Structure", "schema, metadata, lineage"], DISC),
             (["Meaning", "entities, codes, joins"], DISC),
             (["Logic and policy", "metrics, rules, permissions"], DISC),
             (["Actions and dynamics", "what can be done; what changes"], ENG)]
    for k, (rows, style) in enumerate(kinds):
        f.box(40 + k * 260, 524, 240, 70, rows, style, size=13)
    f.arrow(215, 522, 215, 470, 1)
    f.text(227, 500, "statements", 13, bold=True, fill=DARK_GREEN, anchor="start")
    f.text(940, 614, "new: not in the brain yet", 12.5, fill=OLIVE, bold=True)
    f.text(40, 614, "the first three are tested by a query that returns no rows", 12.5, fill=MUTE, anchor="start")

    f.arrow(550, 654, 550, 598, 4)
    f.text(562, 638, "Discover reads and never writes", 12.5, fill=MUTE, anchor="start")
    f.rect(40, 656, 1020, 46, OFFWHITE, "#7E8378", 10, 1.4)
    f.text(550, 684, "tables and data lakes   ·   ERP and other application systems   ·   code   ·   documents   ·   logs and traces", 13.5)
    f.text(550, 736, "The brain stays knowledge only. Connections and actions live in the runtime.", 14.5, bold=True)
    f.save()


if __name__ == "__main__":
    for fn in (fig1, fig2, fig3, fig4, fig5, fig6, fig7, fig8, fig9, fig10, fig11, fig12, fig13, fig14, fig15, fig16):
        fn()
    for w in WARNINGS:
        print("WARN", w)
    print("wrote", len(list(OUT.glob("fig*.svg"))), "figures to", OUT)
