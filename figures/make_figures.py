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


if __name__ == "__main__":
    for fn in (fig1, fig2, fig3, fig4, fig5, fig6, fig7):
        fn()
    for w in WARNINGS:
        print("WARN", w)
    print("wrote", len(list(OUT.glob("fig*.svg"))), "figures to", OUT)
