# -*- coding: utf-8 -*-
"""Render the final submission report and stamp the demo QR code on page 1.

    python docs/reports/build_submission_pdf.py

The QR is generated here rather than kept as a checked-in image, so the URL
in the markdown and the URL in the code can never disagree: change DEMO_URL,
rerun, and both move together.
"""

from __future__ import annotations

import os
import pathlib
import sys
import tempfile

import pymupdf
import segno

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)

from build_bundle_pdf import render_markdown, to_html  # noqa: E402

DEMO_URL = "https://youtu.be/zyweDj4HSQQ"
REPO_URL = "https://github.com/marcoaperozo/Capstone-MAWE"

SRC = pathlib.Path(HERE) / "FINAL-SUBMISSION.md"
OUT = os.path.join(HERE, "FINAL-SUBMISSION.pdf")
QR = os.path.join(HERE, "demo-qr.png")
#: the Story engine writes here, outside the repository; the stamped copy
#: becomes OUT. Windows can hold the handle open after close(), so this
#: never lands anywhere that would leave a stray file behind.
RAW = os.path.join(tempfile.mkdtemp(prefix="mawe-report-"), "raw.pdf")

# 1. the QR itself. Error correction H survives a poster being scuffed or a
#    page being folded through the code, which M does not.
segno.make(DEMO_URL, error="h").save(QR, scale=12, border=2)
print("qr    : %s -> %s" % (QR, DEMO_URL))

# 2. the report
writer = pymupdf.DocumentWriter(RAW)
pages = render_markdown(writer, to_html(SRC))
writer.close()
print("report: %d pages" % pages)

# 3. stamp the QR into the top-right corner of page 1, with a caption under it
doc = pymupdf.open(RAW)
page = doc[0]
w = page.rect.width

SIDE = 92.0
RIGHT = w - 54.0                     # match the 0.75in page margin
box = pymupdf.Rect(RIGHT - SIDE, 56.0, RIGHT, 56.0 + SIDE)
page.insert_image(box, filename=QR)
page.insert_textbox(
    pymupdf.Rect(box.x0 - 30, box.y1 + 4, box.x1, box.y1 + 30),
    "Scan for the live demo", fontsize=7.5, fontname="helv",
    color=(0.35, 0.35, 0.35), align=pymupdf.TEXT_ALIGN_CENTER)

# a real, clickable link over the image, for whoever reads this on a screen
page.insert_link({"kind": pymupdf.LINK_URI, "from": box, "uri": DEMO_URL})

doc.save(OUT, deflate=True)
doc.close()
print("saved : %s  (QR stamped and linked)" % OUT)
