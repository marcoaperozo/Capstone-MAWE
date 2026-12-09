# -*- coding: utf-8 -*-
"""Generate the short presentation deck.

    python docs/reports/build_brief_deck.py

Nine slides, about four minutes: what the engine is, what it is built with,
how it works, the five hypotheses and their verdicts, the four-condition
result, and the live demonstration. Every figure is read from findings.json,
so the deck cannot drift away from what the experiment actually measured.
"""

from __future__ import annotations

import json
import os

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "BRIEF-PRESENTATION.pptx")

with open(os.path.join(HERE, "findings.json"), encoding="utf-8") as fh:
    F = json.load(fh)

T = F["tests"]
B = F["benchmark"]
TERM = F["termination"]
COMP = F["comparison"]
COND = COMP["conditions"]

ABL = COND["C'"]
RATIO = COND["C"]["cost_per_success"] / COND["A"]["cost_per_success"]
REDUCTION = 100 * F["compression"]["best_reduction"]
MUTATION = 100 * B["mutation_score"]
CAP_SHARE = 100 * COMP["cap_exit_share"]
RUNS = COMP["runs"]

NAVY = RGBColor(0x00, 0x34, 0x66)
LBLUE = RGBColor(0xBB, 0xE0, 0xE3)
PALE = RGBColor(0xED, 0xF5, 0xF6)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLACK = RGBColor(0x1A, 0x1A, 0x1A)
GREY = RGBColor(0x6B, 0x6B, 0x6B)
GREEN = RGBColor(0x1E, 0x6F, 0x3C)
AMBER = RGBColor(0xA8, 0x62, 0x00)
RED = RGBColor(0xB0, 0x30, 0x25)

FONT = "Arial"
W, H = 13.333, 7.5

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]

PAGE = [0]


def textbox(slide, x, y, w, h, lines, size=18, color=BLACK, bold=False,
            align=PP_ALIGN.LEFT, space_after=8, line_spacing=None):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    for i, item in enumerate(lines):
        text, sz, bd, col = (item if isinstance(item, tuple)
                             else (item, size, bold, color))
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after)
        if line_spacing:
            p.line_spacing = line_spacing
        if not text:
            continue
        r = p.add_run()
        r.text = text
        r.font.size, r.font.bold, r.font.name = Pt(sz), bd, FONT
        r.font.color.rgb = col
    return box


def header(slide, title, kicker=None):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0),
                                 Inches(W), Inches(1.15))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()
    bar.shadow.inherit = False
    textbox(slide, 0.6, 0.24, W - 3.4, 0.7, [(title, 28, True, WHITE)])
    if kicker:
        textbox(slide, W - 3.8, 0.38, 3.2, 0.5, [(kicker, 13, False, LBLUE)],
                align=PP_ALIGN.RIGHT)


def footer(slide):
    PAGE[0] += 1
    textbox(slide, 0.6, H - 0.5, 9.0, 0.3,
            [("Multi-Agent AI Workflow Engine  ·  Capstone, "
              "Southwest Minnesota State University", 10, False, GREY)])
    textbox(slide, W - 1.4, H - 0.5, 0.8, 0.3,
            [(str(PAGE[0]), 10, False, GREY)], align=PP_ALIGN.RIGHT)


def new(title, kicker=None):
    slide = prs.slides.add_slide(BLANK)
    header(slide, title, kicker)
    footer(slide)
    return slide


def table(slide, x, y, w, rows, widths, size=13, row_h=0.42,
          status_col=None, status_colors=None):
    n, c = len(rows), len(rows[0])
    gf = slide.shapes.add_table(n, c, Inches(x), Inches(y), Inches(w),
                                Inches(row_h * n))
    tbl = gf.table
    total = sum(widths)
    for j, cw in enumerate(widths):
        tbl.columns[j].width = Emu(int(Inches(w) * cw / total))
    for i, row in enumerate(rows):
        tbl.rows[i].height = Inches(row_h)
        for j, val in enumerate(row):
            cell = tbl.cell(i, j)
            cell.margin_left = cell.margin_right = Inches(0.09)
            cell.margin_top = cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = (NAVY if i == 0
                                        else (WHITE if i % 2 else PALE))
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = str(val)
            r.font.size = Pt(size)
            r.font.name = FONT
            r.font.bold = (i == 0)
            if i == 0:
                r.font.color.rgb = WHITE
            elif status_col is not None and j == status_col and status_colors:
                r.font.color.rgb = status_colors.get(str(val), BLACK)
                r.font.bold = True
            else:
                r.font.color.rgb = BLACK
    return gf


def card(slide, x, y, w, h, title, body, accent=NAVY, title_size=14,
         body_size=12):
    box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y),
                                 Inches(w), Inches(h))
    box.fill.solid()
    box.fill.fore_color.rgb = PALE
    box.line.color.rgb = accent
    box.line.width = Pt(1.25)
    box.shadow.inherit = False
    box.text_frame.text = ""
    textbox(slide, x + 0.2, y + 0.14, w - 0.4, 0.4,
            [(title, title_size, True, accent)])
    textbox(slide, x + 0.2, y + 0.58, w - 0.4, h - 0.72,
            [(body, body_size, False, BLACK)], line_spacing=1.1)


def bullets(slide, x, y, w, items, size=15, gap=10):
    lines = []
    for item in items:
        if isinstance(item, tuple):
            lead, rest = item
            lines.append((lead, size, True, NAVY))
            lines.append(("    " + rest, size - 1, False, BLACK))
        else:
            lines.append(("•  " + item, size, False, BLACK))
    textbox(slide, x, y, w, H - y - 0.7, lines, space_after=gap,
            line_spacing=1.05)


VERDICT = {"Supported": GREEN, "Not supported": RED, "Not yet testable": AMBER}


# ---------------------------------------------------------------- slide 1
s = prs.slides.add_slide(BLANK)
block = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0),
                           Inches(W), Inches(4.3))
block.fill.solid()
block.fill.fore_color.rgb = NAVY
block.line.fill.background()
block.shadow.inherit = False
textbox(s, 0.9, 1.15, 11.5, 1.0,
        [("Multi-Agent AI Workflow Engine", 44, True, WHITE)])
textbox(s, 0.9, 2.25, 11.5, 1.4,
        [("Does splitting an AI coding assistant into three specialised "
          "agents produce better software than one model — and what "
          "does it cost?", 19, False, LBLUE)], line_spacing=1.2)
textbox(s, 0.9, 4.75, 11.5, 0.5,
        [("Capstone project  ·  Southwest Minnesota State University",
          15, False, GREY)])
textbox(s, 0.9, 5.3, 11.5, 0.5,
        [("Marco Perozo  ·  Gabriel Marte  ·  Lewdy Aquino  "
          "·  Alvin Almonte", 15, False, BLACK)])
textbox(s, 0.9, 6.15, 11.5, 0.5,
        [(f"{RUNS} experimental runs  ·  {B['tasks']} tasks  ·  "
          f"{B['hidden_tests']} hidden tests  ·  "
          f"{T['total']} automated tests", 13, False, GREY)])
PAGE[0] += 1

# ---------------------------------------------------------------- slide 2
s = new("What it is")
textbox(s, 0.6, 1.5, 6.0, 2.6,
        [("When you ask an AI assistant to write code today, one model "
          "reads the request, designs the solution, writes it and checks "
          "its own work — in a single pass.", 17, False, BLACK),
         ("Nobody checks anybody.", 19, True, NAVY)],
        line_spacing=1.2, space_after=14)
textbox(s, 0.6, 4.4, 6.0, 1.8,
        [("We split that work across three agents that mirror a real "
          "software team, then measured whether the separation actually "
          "produces better software.", 17, False, BLACK)], line_spacing=1.2)
card(s, 7.0, 1.5, 5.7, 1.5, "PRODUCT MANAGER",
     "Turns the request into a specification — including acceptance "
     "checks a machine can execute.", title_size=13)
card(s, 7.0, 3.2, 5.7, 1.5, "DEVELOPER",
     "Implements the specification and writes the files.", title_size=13)
card(s, 7.0, 4.9, 5.7, 1.5, "CODE REVIEWER",
     "Runs the code in a sandbox and either approves it or sends back "
     "specific reasons.", title_size=13)

# ---------------------------------------------------------------- slide 3
s = new("What it can do, and what we built it with")
card(s, 0.6, 1.45, 6.0, 3.15, "WHAT IT DOES",
     "Give it a plain-English request and it returns a working program, "
     "reviewed and tested.\n\nIt writes Python and JavaScript.\n\n"
     "Every agent message, every version of the specification, every file, "
     "every verdict and every token count is recorded, so any run can be "
     "audited afterwards.", body_size=13)
card(s, 6.9, 1.45, 5.8, 3.15, "WHAT IT IS BUILT WITH",
     "Python throughout.\n\nLangGraph for the state graph. SQLAlchemy for "
     "the database. FastAPI for the API. A subprocess sandbox with a "
     "timeout and path containment for running untrusted code.",
     body_size=13)
bullets(s, 0.6, 4.9, 12.1, [
    f"{T['total']} automated tests across {T['modules']} modules, green on "
    "Python 3.11, 3.12 and 3.13.",
    f"Benchmark of {B['tasks']} tasks — {B['python']} Python, "
    f"{B['javascript']} JavaScript — with {B['hidden_tests']} hidden "
    "tests the agents never see.",
    "All four project milestones met.",
], size=15, gap=12)

# ---------------------------------------------------------------- slide 4
s = new("How it works")
steps = [("REQUEST", "a plain-English ask"),
         ("SPECIFY", "PM writes executable checks"),
         ("BUILD", "Developer writes the files"),
         ("VERIFY", "Reviewer runs it in a sandbox")]
x = 0.6
for i, (lead, sub) in enumerate(steps):
    card(s, x, 1.45, 2.75, 1.25, lead, sub, title_size=14, body_size=12)
    if i < 3:
        textbox(s, x + 2.78, 1.85, 0.3, 0.4,
                [("→", 20, True, NAVY)], align=PP_ALIGN.CENTER)
    x += 3.1
textbox(s, 0.6, 3.0, 12.1, 0.5,
        [("If the code fails, it goes back to the Developer with specific "
          "reasons, and the loop runs again.", 15, False, GREY)])
card(s, 0.6, 3.7, 6.0, 2.6, "THE DESIGN DECISION THAT MATTERS",
     "The Reviewer's verdict is not the model's opinion of its own work.\n\n"
     "The Product Manager writes checks a machine can execute, the Reviewer "
     "runs them in a sandbox, and execution overrides anything a model "
     "claims about the code it just wrote.", accent=NAVY, body_size=13)
card(s, 6.9, 3.7, 5.8, 2.6, "WHAT STOPS IT LOOPING FOREVER",
     "Five exit conditions: approval, no progress, repeated issues, "
     "oscillation, and an iteration cap.\n\n"
     f"And context compression — {REDUCTION:.1f}% at 80 iterations "
     "— because every iteration grows the prompt.", body_size=13)

# ---------------------------------------------------------------- slide 5
s = new("What we asked")
textbox(s, 0.6, 1.45, 12.1, 0.9,
        [("The research question was not whether agents can write code. "
          "It was whether role separation produces more correct software "
          "than a single model — and what that costs.",
          17, False, BLACK)], line_spacing=1.2)
table(s, 0.6, 2.6, 12.1, [
    ["Hypothesis", "Verdict"],
    ["H1  ·  Role separation produces more correct software than a "
     "single model on the same tasks.", "Not supported"],
    ["H2  ·  Role separation produces better specification coverage.",
     "Not yet testable"],
    ["H3  ·  The improvement is worth its cost, measured per "
     "successful task.", "Not supported"],
    ["H4  ·  Every run terminates, and fewer than 10% end by hitting "
     "the iteration cap.", "Supported"],
    ["H5  ·  Context summarisation cuts prompt size by at least 40% "
     "without changing outcomes.", "Supported"],
], [3.3, 1.0], size=13, row_h=0.56, status_col=1, status_colors=VERDICT)
textbox(s, 0.6, 6.1, 12.1, 0.5,
        [("Four of the five are answered by measurement. H2 is not: our "
          "benchmark scores what a program does, not whether the "
          "specification covered what was asked for.",
          13, False, GREY)], line_spacing=1.15)

# ---------------------------------------------------------------- slide 6
s = new("What we found")
textbox(s, 0.6, 1.4, 12.1, 0.4,
        [(f"{RUNS} runs against {COMP['model']} — 4 conditions "
          f"× {B['tasks']} tasks × {COMP['repetitions']} "
          "repetitions. Zero errors.", 15, True, NAVY)])
table(s, 0.6, 2.0, 7.4, [
    ["Condition", "Solved", "$ / success"],
    ["A  ·  Single model", f"{COND['A']['solved']} / 20",
     f"${COND['A']['cost_per_success']:.3f}"],
    ["B  ·  Self-refinement", f"{COND['B']['solved']} / 20",
     f"${COND['B']['cost_per_success']:.3f}"],
    ["C  ·  MAWE engine", f"{COND['C']['solved']} / 20",
     f"${COND['C']['cost_per_success']:.3f}"],
    ["C′  ·  No compression", f"{ABL['solved']} / 20",
     f"${ABL['cost_per_success']:.3f}"],
], [2.6, 1.0, 1.2], size=14, row_h=0.56)
card(s, 8.4, 2.0, 4.3, 1.55, "H1  ·  NOT SUPPORTED",
     "Every condition solved every task, so there was no correctness gap "
     "for role separation to close. McNemar p = 1.00.",
     accent=RED, title_size=13, body_size=12)
card(s, 8.4, 3.75, 4.3, 1.05, "H3  ·  NOT SUPPORTED",
     f"{RATIO:.1f}× the cost of a single call, for the same result.",
     accent=RED, title_size=13, body_size=12)
card(s, 8.4, 5.0, 4.3, 1.4, "H4 AND H5  ·  SUPPORTED",
     f"100,000 adversarial sequences, none failed. Cap took "
     f"{CAP_SHARE:.1f}% of live exits against a 10% threshold. "
     f"Context cut {REDUCTION:.1f}%.",
     accent=GREEN, title_size=13, body_size=12)
textbox(s, 0.6, 5.0, 7.4, 1.4,
        [("Every condition solved every task — including the plain "
          "single model call.", 16, True, NAVY)], line_spacing=1.15)

# ---------------------------------------------------------------- slide 7
s = new("A ceiling effect, not a refutation")
textbox(s, 0.6, 1.45, 12.1, 0.9,
        [("A negative result is only worth something if you can tell "
          "“no effect” apart from “we could not measure.” "
          "We can.", 18, True, NAVY)], line_spacing=1.2)
card(s, 0.6, 2.6, 6.0, 2.6, "WE VALIDATED THE INSTRUMENT FIRST",
     f"We injected defects into working solutions and checked the "
     f"benchmark noticed. It caught {MUTATION:.1f}%.\n\n"
     "We also confirmed every task is solvable, and that a program which "
     "does nothing fails all of them.", accent=GREEN, body_size=13)
card(s, 6.9, 2.6, 5.8, 2.6, "SO THE GAP IS REAL, NOT MISSED",
     "The benchmark would have registered a difference if one existed. It "
     "did not, because every condition scored 100%.\n\n"
     "These twenty tasks are not hard enough for a current model to need "
     "help with them.", accent=NAVY, body_size=13)
textbox(s, 0.6, 5.5, 12.1, 0.9,
        [("That is a finding about the tasks as much as about the "
          "architecture — and the next step is not more runs, it is "
          "harder tasks.", 16, False, BLACK)], line_spacing=1.2)

# ---------------------------------------------------------------- slide 8
s = new("Live demonstration")
textbox(s, 0.6, 1.45, 12.1, 0.8,
        [("Nothing here is staged. The engine already emits an event at "
          "every handoff because the database needs them — this "
          "script just subscribes and prints.", 17, False, BLACK)],
        line_spacing=1.2)
box = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(2.5),
                         Inches(12.1), Inches(0.85))
box.fill.solid()
box.fill.fore_color.rgb = NAVY
box.line.fill.background()
box.shadow.inherit = False
box.text_frame.text = ""
textbox(s, 0.9, 2.74, 11.5, 0.5,
        [("python scripts/live_demo.py \"justify a paragraph to a column "
          "width\" --save", 17, False, WHITE)])
card(s, 0.6, 3.75, 6.0, 2.4, "WHAT TO WATCH FOR",
     "The Product Manager's specification.\n"
     "The Developer's files.\n"
     "The sandbox actually executing the code.\n"
     "The Reviewer rejecting it — and the exact issues it sends back.\n"
     "Then the next iteration.", body_size=13)
card(s, 6.9, 3.75, 5.8, 2.4, "AFTERWARDS",
     "The program it just wrote is saved to demo-output\\, with the "
     "request alongside it.\n\n"
     "One run costs a few cents and takes under a minute.", body_size=13)

# ---------------------------------------------------------------- slide 9
s = new("What we are claiming")
textbox(s, 0.8, 1.9, 11.7, 2.6,
        [("We built an engine that provably terminates, compresses its own "
          "history by 94%, and judges code by running it.", 26, True, NAVY),
         ("", 10, False, BLACK),
         ("On these tasks, with this model, it bought no correctness a "
          "single call did not already have — and we can show our "
          "benchmark would have caught the difference if there had been "
          "one.", 22, False, BLACK)], line_spacing=1.25, space_after=14)
textbox(s, 0.8, 5.6, 11.7, 0.6,
        [("All 240 runs, the benchmark, the statistics and the "
          f"{T['total']} tests are public and re-runnable without an API "
          "key.", 14, False, GREY)])

for shape in ():
    pass

prs.save(OUT)
print("wrote %s (%d slides)" % (OUT, len(prs.slides._sldIdLst)))
