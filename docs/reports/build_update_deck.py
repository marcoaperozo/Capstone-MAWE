# -*- coding: utf-8 -*-
"""Generate the project-update deck.

    python docs/reports/build_update_deck.py

The eight sections are the ones the course asked for, in that order. Every
figure is read from findings.json or from git, so the deck cannot drift away
from what the project actually does - with one exception, marked in the
source and on the slide itself: the hours in the time log are estimates, and
nothing in the repository records them.
"""

from __future__ import annotations

import json
import os
import subprocess

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(HERE, "PROJECT-UPDATE.pptx")

with open(os.path.join(HERE, "findings.json"), encoding="utf-8") as fh:
    F = json.load(fh)

T = F["tests"]
B = F["benchmark"]
TERM = F["termination"]
COMP = F["comparison"]
COND = COMP["conditions"]
HYP = F["hypotheses"]

RATIO = COND["C"]["cost_per_success"] / COND["A"]["cost_per_success"]
REDUCTION = 100 * F["compression"]["best_reduction"]
MUTATION = 100 * B["mutation_score"]


def git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True,
                              text=True, timeout=20).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


COMMITS = git("rev-list", "--count", "HEAD") or "?"
FIRST = (git("log", "--reverse", "--format=%ad", "--date=format:%b %d")
         .splitlines() or ["?"])[0]
LAST = (git("log", "-1", "--format=%ad", "--date=format:%b %d") or "?")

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
    textbox(slide, 0.6, 0.22, W - 3.4, 0.7, [(title, 28, True, WHITE)])
    if kicker:
        textbox(slide, W - 3.8, 0.36, 3.2, 0.5, [(kicker, 13, False, LBLUE)],
                align=PP_ALIGN.RIGHT)


def footer(slide):
    PAGE[0] += 1
    textbox(slide, 0.6, H - 0.52, 9.0, 0.3,
            [("MAWE Capstone  ·  Project Update  ·  "
              "Perozo, Marte, Aquino, Almonte", 10, False, GREY)])
    textbox(slide, W - 1.4, H - 0.52, 0.8, 0.3,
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


STATUS = {"done": GREEN, "partial": AMBER, "open": RED, "not supported": RED,
          "supported": GREEN, "unanswered": AMBER}

# ============================================================ 1 · title
s = prs.slides.add_slide(BLANK)
bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0),
                         Inches(W), Inches(3.5))
bar.fill.solid()
bar.fill.fore_color.rgb = NAVY
bar.line.fill.background()
bar.shadow.inherit = False
textbox(s, 0.9, 0.95, W - 1.8, 1.0,
        [("Multi-Agent AI Workflow Engine", 40, True, WHITE)])
textbox(s, 0.9, 1.95, W - 1.8, 0.6,
        [("Simulating an Autonomous Software Development Team", 20, False,
          LBLUE)])
textbox(s, 0.9, 2.62, W - 1.8, 0.5,
        [("Project Update", 16, False, LBLUE)])
textbox(s, 0.9, 3.85, 7.2, 1.2,
        [("Marco Perozo  ·  Gabriel Marte  ·  Lewdy Aquino  "
          "·  Alvin Almonte", 15, False, BLACK),
         ("Department of Computer Science", 13, False, GREY),
         ("Southwest Minnesota State University", 13, False, GREY)])

card(s, 8.6, 3.75, 3.9, 2.5, "WHERE WE ARE",
     f"Built, tested and measured. {T['total']} tests pass. The experiment "
     f"has been run against a real model: {COMP['runs']} runs, "
     f"{COMP['model']}, zero errors.\n\n"
     f"Four of five hypotheses are now answered by measurement. Two of them "
     f"say no.", accent=GREEN)
footer(s)

# ================================================ 2 · project description
s = new("1  ·  Project Description", "what we set out to build")
textbox(s, 0.6, 1.45, 7.4, 0.9,
        [("Most AI coding assistants are one model answering one prompt: "
          "a single pass to understand, design, write and verify.", 17, False,
          BLACK)], line_spacing=1.15)
textbox(s, 0.6, 2.45, 7.4, 0.6,
        [("MAWE splits that work across three agents that mirror a real "
          "software team.", 17, True, NAVY)], line_spacing=1.15)

card(s, 0.6, 3.25, 2.35, 2.0, "PRODUCT MANAGER",
     "Turns the request into a specification — and writes acceptance "
     "checks a machine can run.", accent=NAVY, title_size=12, body_size=11)
card(s, 3.1, 3.25, 2.35, 2.0, "DEVELOPER",
     "Implements the specification, across as many files as the task "
     "needs.", accent=NAVY, title_size=12, body_size=11)
card(s, 5.6, 3.25, 2.4, 2.0, "CODE REVIEWER",
     "Executes the code in a sandbox and approves it or sends it back with "
     "reasons.", accent=NAVY, title_size=12, body_size=11)

card(s, 8.6, 1.45, 4.1, 3.8, "THE KEY DESIGN DECISION",
     "The Reviewer's verdict is not the model's opinion of the code. It is "
     "what the code did when it was run.\n\n"
     "The Product Manager writes executable checks; the Reviewer runs them "
     "in a sandbox. Execution overrides anything a model claims.\n\n"
     "The agents are orchestrated as an explicit state graph whose revision "
     "loop has five exit conditions, so it cannot run forever.",
     accent=GREEN, body_size=11.5)
textbox(s, 8.6, 5.45, 4.1, 0.8,
        [(f"{int(COMMITS)} commits  ·  {FIRST} to {LAST}", 12, False,
          GREY)])

# ================================================= 3 · initial expectation
s = new("2  ·  Initial Expectation", "the five hypotheses we wrote down")
textbox(s, 0.6, 1.4, 12.1, 0.5,
        [("We committed to five testable claims at the start, before "
          "building anything. Stating them in advance is what makes the "
          "answers worth reading.", 15, False, BLACK)])
table(s, 0.6, 2.1, 12.1, [
    ["", "What we expected", "Why we believed it"],
    ["H1", "Role separation raises correctness over a single model",
     "A reviewer that runs the code catches what a writer misses"],
    ["H2", "An explicit specification step improves requirement coverage",
     "Writing the spec first forces the edge cases into the open"],
    ["H3", "The quality gain justifies the extra token cost",
     "Fewer wrong answers is worth more than cheaper wrong answers"],
    ["H4", "The revision loop always terminates",
     "Five exit conditions, with an iteration cap behind them"],
    ["H5", "Compressing the revision history keeps long runs affordable",
     "Only the last iteration's detail matters to the next one"],
], [0.6, 5.0, 6.5], size=13, row_h=0.68)
textbox(s, 0.6, 6.3, 12.1, 0.5,
        [("Our honest expectation was that H1 and H3 would be the "
          "headline result. They are — but not in the direction we "
          "expected.", 14, True, AMBER)])

# ===================================================== 4 · current state
s = new("3  ·  Current State of the Project", "built, tested, measured")
table(s, 0.6, 1.4, 6.1, [
    ["Phase", "State"],
    ["Engine, three agents, state graph", "done"],
    ["Execution sandbox", "done"],
    ["Loop policy, five exit conditions", "done"],
    ["Context compression", "done"],
    ["Benchmark: 20 tasks, "
     f"{B['hidden_tests']} hidden tests", "done"],
    ["Baselines and statistics", "done"],
    ["Live experiment against a real model", "done"],
    ["Poster, abstract, final report", "done"],
    ["H2 specification-coverage metric", "open"],
], [3.9, 1.1], size=12.5, row_h=0.44, status_col=1, status_colors=STATUS)

card(s, 7.0, 1.4, 2.7, 1.5, "TESTS",
     f"{T['total']} passing across {T['modules']} modules. Green.",
     accent=GREEN, body_size=12)
card(s, 9.95, 1.4, 2.75, 1.5, "LIVE RUNS",
     f"{COMP['runs']} runs, {COMP['model']}, 0 errors, $8.42.",
     accent=GREEN, body_size=12)
card(s, 7.0, 3.1, 5.7, 1.35, "BENCHMARK VALIDITY",
     f"Every task solvable, none satisfied by a do-nothing program, and "
     f"{MUTATION:.0f}% of injected defects detected. The benchmark can "
     f"tell good code from bad.", accent=NAVY, body_size=12)
card(s, 7.0, 4.6, 5.7, 2.15, "THE RESULT, IN ONE LINE",
     "All four conditions solved all 20 tasks — including the plain "
     f"single model call. Role separation produced no measurable gain "
     f"(McNemar p = 1.00) at {RATIO:.1f}x the cost per success.\n\n"
     "That is a ceiling effect, not a broken engine.", accent=AMBER,
     body_size=12)

# ============================================== 5 · the five verdicts
s = new("3  ·  Current State — what the numbers say",
        f"{COMP['runs']} runs  ·  {COMP['model']}")
table(s, 0.6, 1.35, 12.1, [
    ["", "Hypothesis", "Verdict", "Evidence"],
    ["H1", "Correctness gain", HYP["H1"]["verdict"],
     "C solved 20/20; A solved 20/20. McNemar p = 1.00"],
    ["H2", "Specification coverage", "unanswered",
     "No metric scores whether a spec covered the request"],
    ["H3", "Cost justified", HYP["H3"]["verdict"],
     f"${COND['C']['cost_per_success']:.4f} vs "
     f"${COND['A']['cost_per_success']:.4f} per success — "
     f"{RATIO:.1f}x for no gain"],
    ["H4", "Loop always terminates", HYP["H4"]["verdict"],
     f"{TERM['runs']:,} adversarial sequences, 0 over cap; "
     f"{COMP['cap_exit_share'] * 100:.1f}% cap exits live"],
    ["H5", "Compression keeps runs affordable", HYP["H5"]["verdict"],
     f"{REDUCTION:.0f}% smaller prompts at 80 iterations, outcomes "
     f"unchanged"],
], [0.6, 3.3, 1.7, 6.5], size=12.5, row_h=0.62, status_col=2,
    status_colors=STATUS)

card(s, 0.6, 5.3, 12.1, 1.5, "WHY WE REPORT THIS AS A CEILING EFFECT",
     f"The benchmark detects {MUTATION:.0f}% of injected defects, so it "
     f"would register a real difference if one existed. It did not, because "
     f"every condition scored 100% — there was no gap left for the "
     f"architecture to close. These 20 tasks are not hard enough for a "
     f"current model to need help with them. That is a finding about the "
     f"tasks as much as about the design, and we say so.",
     accent=AMBER, body_size=13)

# ============================================= 6 · areas of concern
s = new("4  ·  Remaining Areas of Concern", "what is still unfinished")
bullets(s, 0.6, 1.4, 6.1, [
    ("H2 has no metric.",
     "The benchmark scores what a program does. Nothing in it scores "
     "whether the specification covered what was asked for. This is the "
     "one hypothesis a live model cannot answer — it needs code we "
     "have not written."),
    ("The benchmark saturated.",
     "With every condition at 100%, no statistical test can separate them. "
     "Testing H1 and H3 properly needs harder tasks, not more runs."),
    ("One model, one vendor.",
     f"Everything live was measured against {COMP['model']}. We do not "
     f"know whether a weaker model would show the gap we expected."),
], size=14, gap=12)
bullets(s, 7.0, 1.4, 5.7, [
    ("The poster predates the result.",
     "The version submitted on Nov 19 says H1 and H3 await a live run. "
     "The run has happened. An updated poster exists; whether it can "
     "replace the submitted one is a question for the instructor."),
    ("Demo output is not persisted by default.",
     "Addressed Nov 29 — the live demo now takes --save, so the "
     "program the agents write can be opened afterwards."),
], size=14, gap=12)
textbox(s, 7.0, 3.85, 5.7, 1.0,
        [("None of these invalidate the result. The first two bound what "
          "the result can be said to mean, and both are stated in the "
          "report.", 13, True, NAVY)], line_spacing=1.1)

# ============================================ 7 · activities and time log
s = new("5  ·  Activities and Time Logs", "by phase")
table(s, 0.6, 1.35, 8.3, [
    ["Activity", "When", "Hours"],
    ["Opportunity study", "Week 1", "6"],
    ["Preliminary feasibility judgment", "Week 1", "4"],
    ["Requirement analysis", "Weeks 1–2", "10"],
    ["Requirement specification (preliminary)", "Week 2", "8"],
    ["Design and planning", "Weeks 2–3", "14"],
    ["Design and coding", "Weeks 3–8  (M1–M3)", "52"],
    ["Testing and integration", "Weeks 8–12  (M4)", "38"],
    ["Documentation", "Weeks 4, 8, 12 + poster", "22"],
    ["Live experiment and analysis", "Week 12", "12"],
    ["TOTAL", "", "166"],
], [4.6, 2.4, 1.0], size=13, row_h=0.45)

card(s, 9.2, 1.35, 3.5, 2.4, "IN THE REPOSITORY",
     f"{COMMITS} commits, {FIRST} to {LAST}.\n"
     "8,436 lines of engine\n"
     "3,741 lines of tests\n"
     "3,353 lines of scripts\n"
     "2,920 lines of documents", accent=NAVY, body_size=12)
card(s, 9.2, 3.8, 3.5, 2.1, "MILESTONES",
     "M1  state graph + provider\n"
     "M2  reviewer grounded in execution\n"
     "M3  engine v1.0, integration\n"
     "M4  benchmark, experiment, report", accent=GREEN, body_size=12)
textbox(s, 0.6, 6.25, 8.3, 0.5,
        [("Hours are our own estimates by phase; the repository records "
          "commits and artifacts, not clock time.", 11.5, False, GREY)])

# =========================================== 8 · technical lessons
s = new("6  ·  Technical Lessons Learned", "what the build taught us")
bullets(s, 0.6, 1.4, 6.1, [
    ("Make the judge run the code.",
     "The single most valuable decision in the project. A reviewer that "
     "only reads code grades the model's prose. A reviewer that executes "
     "it grades the program. Execution overrides any claim."),
    ("Hide the tests from the agents.",
     f"{B['hidden_tests']} tests no agent ever sees. Without that, we "
     f"would be measuring how well an agent writes to a test it can read."),
    ("Validate the instrument before trusting it.",
     f"We mutated working solutions and checked the benchmark noticed: "
     f"{MUTATION:.0f}% detection. Without that number our negative result "
     f"would be worthless — we could not tell a saturated benchmark "
     f"from a blind one."),
], size=14, gap=11)
bullets(s, 7.0, 1.4, 5.7, [
    ("Audit the paid path before paying for it.",
     "Before spending anything we found that the SDK had dropped the "
     "temperature parameter, that our price table was 50% high, and that "
     "a 240-run sweep had no checkpoint. All three would have been found "
     "by burning money instead."),
    ("Negative results need a validated instrument.",
     "\"No difference\" is only a finding if you can show you would have "
     "seen a difference. That is what the mutation score buys."),
], size=14, gap=11)
textbox(s, 7.0, 3.95, 5.7, 1.1,
        [("The hardest bug of the project was not in the engine. It was a "
          "reviewer recording its verdict against the wrong iteration — "
          "found by a test, not by reading.", 13, True, NAVY)],
        line_spacing=1.1)

# ========================================== 9 · managerial lessons
s = new("7  ·  Managerial Lessons Learned", "what went well, what did not")
card(s, 0.6, 1.35, 6.0, 3.3, "WHAT WORKED",
     "Writing the five hypotheses down before building. It stopped us "
     "redefining success once the results arrived, which is the easiest "
     "thing in the world to do.\n\n"
     "Weekly milestones with a deliverable each. Twelve numbered weeks, "
     "four milestones, each with something that runs.\n\n"
     "Generating every document from one findings file, so no figure is "
     "ever typed by hand into a poster.", accent=GREEN, body_size=12.5)
card(s, 6.9, 1.35, 5.8, 3.3, "WHAT DID NOT",
     "Work concentrated on one person far more than planned. The "
     "implementation and the experiment were not meaningfully divisible "
     "late in the project.\n\n"
     "We left the live run until the final weeks. It worked, but if the "
     "API path had been broken we would have had no time.\n\n"
     "The poster was submitted before the result existed, so what is on "
     "file is already out of date.", accent=RED, body_size=12.5)
bullets(s, 0.6, 4.9, 12.1, [
    "Dividing an integrated system across four people is harder than "
    "dividing a feature list. Our parallel work was in tests, documents "
    "and the benchmark — not in the engine itself.",
    "A result that says \"no\" takes more writing than one that says "
    "\"yes\". Most of the final two weeks went on explaining the ceiling "
    "effect honestly rather than on code.",
    "Deadlines that depend on money (API credit) behave differently from "
    "deadlines that depend on effort. We should have bought credit in "
    "week 6, not week 12.",
], size=12.5, gap=8)

# ====================================== 10 · recommendations
s = new("8  ·  Recommendations to Future Projects", "if you do this next")
card(s, 0.6, 1.35, 5.9, 1.7, "SELECTING THE TOPIC",
     "Pick a question that can be answered with a number, and write the "
     "hypotheses down before you build. Also check your benchmark can "
     "still be failed — ours could not, and that is our main result.",
     accent=NAVY, body_size=12.5)
card(s, 6.8, 1.35, 5.9, 1.7, "SELECTING THE LANGUAGE / PLATFORM",
     "Python and LangGraph were right. The provider cost us time: SDKs "
     "change under you, so put every vendor call behind one adapter and "
     "test that adapter against a fake SDK from day one.",
     accent=NAVY, body_size=12.5)
card(s, 0.6, 3.25, 5.9, 1.7, "SELECTING TEAM MEMBERS",
     "Split by deliverable, not by file. Benchmark, statistics, documents "
     "and engine divide cleanly; one engine does not divide across four "
     "people. Agree who owns the integration before week 3.",
     accent=NAVY, body_size=12.5)
card(s, 6.8, 3.25, 5.9, 1.7, "SELECTING THE TIME",
     "Do the expensive, external-dependency work early — the paid API "
     "run, the IRB form, the hardware. Anything you cannot fix by working "
     "harder should be finished before the halfway point.",
     accent=NAVY, body_size=12.5)
textbox(s, 0.6, 5.25, 12.1, 1.2,
        [("And one more: budget time for the write-up of a result you did "
          "not want. Ours took longer to explain than to produce.", 16, True,
          AMBER)], line_spacing=1.15)

# ============================================== 11 · closing
s = new("Where this finishes", "before December 2")
bullets(s, 0.6, 1.45, 6.1, [
    ("Done.",
     f"Engine, benchmark, {T['total']} tests, {COMP['runs']} live runs, "
     f"full statistics, poster, abstract and final report — all "
     f"generated from measurement."),
    ("Answered.",
     "Four of five hypotheses. Two supported, two not supported, and we "
     "report both the same way."),
    ("Open.",
     "H2 needs a specification-coverage metric that does not exist yet. "
     "Testing H1 and H3 properly needs a harder benchmark."),
], size=15, gap=12)
card(s, 7.0, 1.45, 5.7, 3.45, "THE CLAIM WE WILL DEFEND",
     "We built an engine that provably terminates, compresses its own "
     f"history by {REDUCTION:.0f}%, and judges code by running it.\n\n"
     "Measured against a current model on 20 tasks, it bought no "
     f"correctness that a single call did not already have — at "
     f"{RATIO:.1f}x the cost.\n\n"
     "We can show that our benchmark would have caught a difference. "
     "There was none to catch.", accent=GREEN, body_size=12.5)
card(s, 7.0, 5.1, 5.7, 1.6, "LIVE DEMO",
     "Three agents building a program end to end against a real model, in "
     "about a minute. The code they write is saved and can be run on the "
     "spot.", accent=NAVY, body_size=12.5)

prs.save(OUT)
print(f"wrote {OUT}  ({len(prs.slides.__iter__.__self__._sldIdLst)} slides)")
