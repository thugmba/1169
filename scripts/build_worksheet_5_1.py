#!/usr/bin/env python3
"""Build the Session 5.1 student worksheet (Word) from template.docx.

Usage: python3 scripts/build_worksheet_5_1.py
Output: worksheets/Session_5_1_Worksheet.docx

The worksheet keeps the look of template.docx (styles, page setup, header
logo) and replaces the body with step-by-step instructions, copy-ready
prompts, worked examples (Mia), and blank cells for the student's results.
"""

from __future__ import annotations

from pathlib import Path

import docx
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "worksheets" / "Session_5_1_Worksheet.docx"

GRAY_BOX = "F2F2F2"   # prompt boxes
EXAMPLE_BOX = "EAF1FB"  # Mia's worked example
INPUT_BOX = "FFF8D6"  # cells the student fills in
HEAD_BOX = "D9E2F3"   # table headers
MUTED = RGBColor(0x59, 0x59, 0x59)
EX_INK = RGBColor(0x1F, 0x3A, 0x68)  # example rows inside input tables

doc = docx.Document(str(ROOT / "template.docx"))
body = doc.element.body
for child in list(body):
    if child.tag != qn("w:sectPr"):
        body.remove(child)


# ---------------- helpers ----------------

def shade(cell, color: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tc_pr.append(shd)


def add_runs(par, text: str, size: float | None = None, italic: bool = False, color=None) -> None:
    """Add text where **bold** parts become bold runs."""
    parts = text.replace("`", "").split("**")
    for i, part in enumerate(parts):
        if not part:
            continue
        run = par.add_run(part)
        run.bold = i % 2 == 1
        run.italic = italic
        if size:
            run.font.size = Pt(size)
        if color is not None:
            run.font.color.rgb = color


def para(text: str = "", style: str = "Normal", **kw):
    p = doc.add_paragraph(style=style)
    add_runs(p, text, **kw)
    if text.startswith("**Example") or text.startswith("Why the order matters"):
        p.paragraph_format.keep_with_next = True
    return p


def bullets(items: list[str], numbered: bool = False) -> None:
    for i, item in enumerate(items, 1):
        p = doc.add_paragraph(style="Normal")
        p.paragraph_format.left_indent = Pt(18)
        p.paragraph_format.first_line_indent = Pt(-14)
        p.paragraph_format.space_after = Pt(2)
        add_runs(p, (f"{i}.  " if numbered else "•  ") + item)


def cell_text(cell, text: str, bold: bool = False, align: str = "center", size: float = 11,
              italic: bool = False, color=None) -> None:
    cell.text = ""
    lines = text.split("\n")
    for k, line in enumerate(lines):
        p = cell.paragraphs[0] if k == 0 else cell.add_paragraph()
        p.alignment = {"center": WD_ALIGN_PARAGRAPH.CENTER, "left": WD_ALIGN_PARAGRAPH.LEFT}[align]
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        add_runs(p, f"**{line}**" if bold and line else line, size=size, italic=italic, color=color)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def table(head: list[str], rows: list[list[str]], fill: str | None = None, align: list[str] | None = None,
          widths: list[float] | None = None, size: float = 11, height_pt: float | None = None,
          italic: bool = False, write: str | None = None, ex: list[str] | None = None):
    """ex: an example row shown first (blue, italic) so students see what to write."""
    if write:
        write_badge(write)
    if ex:
        rows = [ex] + rows
    t = doc.add_table(rows=1 + len(rows), cols=len(head))
    if write:
        orange_border(t)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    align = align or ["center"] * len(head)
    for j, h in enumerate(head):
        cell_text(t.rows[0].cells[j], h, bold=True, size=size)
        shade(t.rows[0].cells[j], HEAD_BOX)
    for i, row in enumerate(rows, 1):
        for j, value in enumerate(row):
            c = t.rows[i].cells[j]
            cell_text(c, value, align=align[j], size=size, italic=italic and bool(value))
            if fill and not value:
                shade(c, fill)
            elif fill == EXAMPLE_BOX:
                shade(c, fill)
        if height_pt and not (ex and i == 1):
            t.rows[i].height = Pt(height_pt)
    if ex:
        for j, value in enumerate(ex):
            c = t.rows[1].cells[j]
            cell_text(c, value, align=align[j], size=min(size, 10), italic=True, color=EX_INK)
            shade(c, EXAMPLE_BOX)
    widths = widths or [451 / len(head)] * len(head)
    set_widths(t, widths)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return t


def set_widths(t, widths: list[float]) -> None:
    t.autofit = False
    grid = t._tbl.tblGrid
    for j, col in enumerate(grid.findall(qn("w:gridCol"))):
        col.set(qn("w:w"), str(int(widths[j] * 20)))
    for row in t.rows:
        for j, w in enumerate(widths):
            row.cells[j].width = Pt(w)


def box(lines: list[str], color: str, label: str | None = None, mono: bool = False, size: float = 10.5) -> None:
    if label:
        p = para(f"**{label}**")
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
    t = doc.add_table(rows=1, cols=1)
    t.style = "Table Grid"
    c = t.rows[0].cells[0]
    shade(c, color)
    c.text = ""
    for k, line in enumerate(lines):
        p = c.paragraphs[0] if k == 0 else c.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        if mono:
            run = p.add_run(line)
            run.font.name = "Consolas"
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
            run.font.size = Pt(size)
        else:
            add_runs(p, line, size=size)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def prompt(lines: list[str], label: str = "Copy and send this prompt:") -> None:
    if lines[-1] != "Answer in English.":
        lines = lines + ["Answer in English."]
    box(lines, GRAY_BOX, label, mono=True)


def example(lines: list[str], label: str = "Example (Mia)") -> None:
    box(lines, EXAMPLE_BOX, label, size=10.5)


WRITE_COLOR = "C55A11"
write_count = 0


def write_badge(title: str) -> None:
    """Orange 'WRITE HERE' badge that marks every place the student fills in."""
    global write_count
    write_count += 1
    p = doc.add_paragraph(style="Normal")
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(f" \u270f WRITE HERE {write_count} ")
    run.bold = True
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), WRITE_COLOR)
    run._element.get_or_add_rPr().append(shd)
    add_runs(p, f"  **{title}**", color=RGBColor(0xC5, 0x5A, 0x11))


def orange_border(t) -> None:
    tbl_pr = t._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "12" if edge in ("top", "left", "bottom", "right") else "6")
        el.set(qn("w:color"), WRITE_COLOR)
        borders.append(el)
    tbl_pr.append(borders)


def answer(label: str, lines: int = 2, ex: str | None = None) -> None:
    write_badge(label)
    t = doc.add_table(rows=2 if ex else 1, cols=1)
    orange_border(t)
    t.style = "Table Grid"
    if ex:
        e = t.rows[0].cells[0]
        cell_text(e, ex, align="left", size=10, italic=True, color=EX_INK)
        shade(e, EXAMPLE_BOX)
    c = t.rows[-1].cells[0]
    shade(c, INPUT_BOX)
    c.text = ""
    for _ in range(lines - 1):
        c.add_paragraph()
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def step(title: str, minutes: int, todo: list[str]) -> None:
    h = doc.add_paragraph(style="Heading 2")
    h.add_run(f"{title} ({minutes} min)")
    h.paragraph_format.keep_with_next = True
    p = para("**What to do:**")
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    bullets(todo, numbered=True)


def page_break() -> None:
    doc.add_paragraph().add_run().add_break(docx.enum.text.WD_BREAK.PAGE)


# ---------------- prompts ----------------

ANN1 = [
    "Marketing (iLearn): Case study report, 2 pages, PDF. Due Thursday 23:59 on iLearn.",
    "Accounting (class slide): Quiz on Chapter 3 this Tuesday in class.",
    "Business English (email): Group presentation in the Week 14 class. Send your slides to the teacher before class.",
    "Statistics (LINE group): Homework 4 is posted. Submit soon.",
]

PLAN_RULES = [
    "Write exactly these four sections:",
    "1. Assignments, as a table with the columns Course | Task | Due date | What to submit | Where to submit",
    "2. Plan: for each task with a due date, the day to start and 2 or 3 small steps. Finish one day before the due date.",
    "3. Questions to ask the teacher",
    "4. This week's top 3, in order of due date",
    "If a due date, what to submit, or where to submit is not in the announcements, write \"Not stated\" and add a question to section 3.",
    "Include tests and quizzes. Include only course work. Do not add anything that is not in the announcements.",
]


def fix_prompt(difficulty: str, example_text: str) -> list[str]:
    return [
        "Here is my scheduling difficulty and one real example.",
        f"Difficulty: {difficulty}",
        f"Example: {example_text}",
        "Using my plan above, suggest 3 actions I can do this week.",
        "Each action must use my real tasks and dates, give a day and a time, and be easy to check with yes or no on Sunday.",
        "Then write one new rule I can add to my planning template to prevent this problem.",
    ]


# ---------------- content ----------------

doc.add_paragraph("Session 5.1 Worksheet: Solve My Scheduling Problem", style="Title")
doc.add_paragraph("Start from your own difficulty, build a plan you can trust, and get fixes you can check", style="Author")

table(["First name", "Student ID", "Date"], [["", "", ""]], fill=INPUT_BOX, height_pt=22, write="Your name and student ID",
      ex=["Example: James", "S1234567", "Dec 14, 2026"])

doc.add_paragraph("How to Use This Worksheet", style="Heading 1")
bullets([
    "Do the steps **in order**. Each step says what to do, gives a prompt to copy, and shows Mia's example.",
    "**AI rule:** use only the course AI chat at **https://chat.ithu.tw/**. End **every** prompt with \"Answer in English.\" (the gray boxes already have it).",
    "**Gray boxes** are prompts. Copy them into the AI exactly. Change only the words in [square brackets].",
    "**Blue boxes and blue rows** are Mia's example. Every yellow table starts with a blue example row: write your own answers in the same way below it.",
    "**\u270f WRITE HERE** (orange label, yellow cells) marks every place you must fill in. There are 16 places. You do not write anywhere else.",
    "**You check the AI.** Check every due date against the real announcement, and check every action with three questions.",
    "Do not type your name, student ID, phone number, or classmates' names into the AI.",
    "**Submit:** save this file as `FirstName_StudentID_M5_Worksheet.docx` (for example, "
    "`James_S1234567_M5_Worksheet.docx`) and upload it to **iLearn** by **23:59 today**.",
])

para("**Words to know**")
bullets([
    "**Due date:** the day and time a task must be finished. Example: Thursday 23:59.",
    "**\"Not stated\" rule:** if an announcement has no due date, the AI writes \"Not stated\" and does not guess. Then you ask the teacher.",
    "**Generic advice:** a tip that fits everyone and uses none of your facts. Example: \"Avoid procrastination.\"",
    "**Checkable action:** an action with a task, a day, and a time. Example: \"Write the Marketing draft on Tuesday, 19:00-21:00.\" On Sunday you can answer yes or no.",
])

# ---------- Hour 1 ----------
doc.add_paragraph("Start Here (Hour 1): My Scheduling Problems", style="Heading 1")
step("Step 1. Write your scheduling difficulties", 10, [
    "Think about homework, reports, quizzes, and tests in this semester or the last one.",
    "Write 2 or 3 difficulties you really had. **My difficulty** is the problem that usually goes wrong, in one sentence. **One real time it happened** is one true story: the course, what happened, and what it cost (points, sleep, a late submission).",
    "After the lecture, write the type number from the list below. Then circle your **biggest** difficulty. You will solve it in Hour 3.",
])
para("Types: **1** Scattered or missing information · **2** Unclear words (\"next Tuesday\") · **3** Starting too late · "
     "**4** Everything in one week · **5** No reminder", size=10.5)
table(["#", "My difficulty (what usually goes wrong)", "One real time it happened (course, what happened, what it cost)", "Type (1-5)"],
      [[str(i), "", "", ""] for i in range(1, 4)], fill=INPUT_BOX, height_pt=40, size=10,
      widths=[25, 150, 216, 60], write="Step 1: my scheduling difficulties (circle the biggest one)",
      ex=["Ex.", "I start big assignments too late.", "Marketing: my last report took about 6 hours, but I started it the night before and submitted it 2 hours late.", "3"])

# ---------- Part 1 ----------
doc.add_paragraph("Part 1 (Hour 2): Mia's Plan and Mia's Fix", style="Heading 1")
box(["Today is Monday."] + ANN1, EXAMPLE_BOX, "Mia's announcements, Week 1 (fictional)", size=10.5)

step("Step 2. Two poor prompts: what went wrong?", 10, [
    "Open the AI (https://chat.ithu.tw/) and start a **new chat**. Send Poor Prompt 1. Compare the answer with Mia's announcements.",
    "Answer the four checks in the first yellow table. Different AIs give different answers, so look at your own answer.",
    "Start a **new chat** and send Poor Prompt 2. Write two tips from the answer in the second yellow table. Does each tip use any of Mia's facts?",
])
prompt(["Organize my homework:"] + ANN1, "Poor Prompt 1:")
prompt(["How can I stop missing deadlines?"], "Poor Prompt 2:")
table(["Check", "My answer"], [
    ["1. Which task has no due date in the announcements?", ""],
    ["2. What did the AI write for that task's due date?", ""],
    ["3. Where is that task in the AI's list (1st, 2nd, 3rd, 4th)?", ""],
    ["4. What did the AI add that is not in the announcements (for example, priority or status)?", ""],
], fill=INPUT_BOX, align=["left", "left"], height_pt=26, widths=[251, 200],
      write="Step 2: your check of the Poor Prompt 1 answer",
      ex=["Example: Which task is due on Thursday?", "Marketing case study report"])
para("**Why it matters:** if the AI writes \"As soon as possible\" and puts the task last, it looks safe. "
     "Mia did not ask the teacher, and she missed the real due date (Wednesday). A hidden missing date is as dangerous as a wrong date.",
     size=10.5)
table(["Tip from the Poor Prompt 2 answer", "Uses any of Mia's facts? (Yes/No)"], [["", ""] for _ in range(2)],
      fill=INPUT_BOX, align=["left", "center"], height_pt=24, widths=[331, 120], write="Step 2: generic advice from Poor Prompt 2",
      ex=["Example: \"Take regular breaks.\"", "No"])

step("Step 3. Improved Prompt 1: a plan the AI cannot guess", 10, [
    "Start a **new chat**. Send Improved Prompt 1.",
    "Answer the four checks in the yellow table with Yes or No.",
])
prompt(["You turn my course announcements into a weekly plan. Use only the announcements below. Today is Monday."]
       + PLAN_RULES + ["", "Announcements:"] + ANN1, "Improved Prompt 1 (send in a new chat):")
table(["Check", "Yes / No"], [
    ["Statistics Homework 4: the due date says \"Not stated\".", ""],
    ["Section 3 asks the teacher about Homework 4.", ""],
    ["There is no priority or status that the announcements did not give.", ""],
    ["Every dated task finishes one day before its due date.", ""],
], fill=INPUT_BOX, align=["left", "center"], widths=[371, 80], height_pt=20,
      write="Step 3: your check of Mia's plan", ex=["Example: The Marketing report is in the Assignments table.", "Yes"])

step("Step 4. Improved Prompt 2: specific fixes for Mia's difficulty", 10, [
    "In the **same chat**, send Improved Prompt 2.",
    "Copy the AI's 3 actions into the yellow table.",
    "Check each action with three questions: real task and date? this week? check with yes or no?",
])
prompt(fix_prompt("I start big assignments too late.",
                  "My last Marketing report took about 6 hours, but I started it the night before and submitted it 2 hours late."),
       "Improved Prompt 2 (send in the same chat):")
table(["Action from the AI", "Real task and date?", "This week?", "Check with yes or no?"],
      [["", "", "", ""] for _ in range(3)], fill=INPUT_BOX, height_pt=28, size=10,
      widths=[231, 80, 60, 80], write="Step 4: your check of Mia's 3 actions",
      ex=["Example: \"Avoid procrastination.\" (from Poor Prompt 2)", "No", "No", "No"])

step("Step 5. Save the template with the new rule", 10, [
    "In the **same chat**, send the prompt below.",
    "Copy the full template into the yellow box. Also save it in your notes app. You will use it in Hour 3 and every week.",
])
prompt(["Add the new rule to my first prompt and turn it into a reusable template with the placeholders {Announcements} and {Today}.",
        "Keep all other instructions exactly the same.",
        "Show the full template in one block."], "Save prompt (send in the same chat):")
answer("Step 5: your saved template (paste the whole template)", 10,
       ex="Example (start of the template): You turn my course announcements into a weekly plan. Use only the announcements below. Today is {Today}. ... Announcements: {Announcements} ... For each task, estimate how many hours it needs, and plan the start day so that it finishes one day before the due date.")

# ---------- Part 2 ----------
doc.add_paragraph("Part 2 (Hour 3): Solve My Own Scheduling Problem", style="Heading 1").paragraph_format.page_break_before = True

step("Step 6. Mia's exam-week example", 5, [
    "In the **same chat** as Step 5, send the prompt below. It is Mia's Difficulty 3 (Type 4: everything in one week).",
    "Answer the two checks in the yellow table.",
])
prompt(fix_prompt("Tests and assignments come in the same week, and I forget one of them.",
                  "I studied for an Accounting test and forgot a Marketing reading quiz on the same day."),
       "Mia's Difficulty 3 (send in the same chat):")
example(["\"Review Chapter 3 on Monday, 19:00-20:30.\" and \"Start the Marketing case on Monday, 20:30-21:30, so the quiz does not push the report aside.\"",
         "Rule: \"If two tasks are due within 2 days of each other, put both in the top 3 and start the bigger one first.\""])
table(["Check", "Yes / No"], [
    ["Every action names a real task from Mia's plan with a day and a time.", ""],
    ["The new rule would stop a test from pushing another task aside.", ""],
], fill=INPUT_BOX, align=["left", "center"], widths=[371, 80], height_pt=20,
      write="Step 6: your check of Mia's exam-week fix", ex=["Example: Every action is something Mia can do this week.", "Yes"])

step("Step 7. Make your own plan", 15, [
    "Find this week's announcements for your own courses (iLearn, slides, email, LINE groups). Remove classmates' names and phone numbers.",
    "Start a **new chat**. Send your saved template from Step 5 with today's day and your announcements.",
    "Copy the Assignments table into the first yellow table.",
    "Check every due date against the original announcement. Copy the words of the announcement exactly.",
    "If a due date is wrong, send: \"Row [task] has the wrong due date. The announcement says [words]. Fix it. Answer in English.\"",
])
table(["Course", "Task", "Due date", "What to submit", "Where to submit"],
      [["", "", "", "", ""] for _ in range(6)], fill=INPUT_BOX, height_pt=22, size=10,
      widths=[80, 110, 85, 96, 80], write="Step 7: my Assignments table",
      ex=["Marketing", "Case study report", "Thursday 23:59", "2-page report, PDF", "iLearn"])
table(["Task", "Due date in the AI's table", "Words in the announcement", "Same? (Yes/No)"],
      [["", "", "", ""] for _ in range(6)], fill=INPUT_BOX, height_pt=22, size=10,
      widths=[110, 110, 161, 70], write="Step 7: my check of every due date",
      ex=["Statistics Homework 4", "Not stated", "\"Homework 4 is posted. Submit soon.\"", "Yes"])

step("Step 8. Ask for specific fixes for my biggest difficulty", 15, [
    "Take your biggest difficulty from Step 1. Write it and its example in the first yellow box.",
    "In the **same chat** as Step 7, send the template below with your difficulty and example.",
    "Copy the 3 actions and check each one. If an action fails a check, send the follow-up prompt and check it again.",
])
prompt(fix_prompt("[your biggest difficulty from Step 1]", "[what happened, and what it cost]"),
       "My difficulty prompt (send in the same chat):")
prompt(["Action [number] is too general. Rewrite it with one of my real tasks, a day, and a time, so I can check it with yes or no on Sunday."],
       "Follow-up prompt (if an action fails a check):")
answer("Step 8: my difficulty and example, as I sent them", 3,
       ex="Example: Difficulty: I start big assignments too late. Example: My last Marketing report took about 6 hours, but I started it the night before and submitted it 2 hours late.")
table(["Action from the AI", "Real task and date?", "This week?", "Check with yes or no?"],
      [["", "", "", ""] for _ in range(3)], fill=INPUT_BOX, height_pt=28, size=10,
      widths=[231, 80, 60, 80], write="Step 8: my check of the 3 actions",
      ex=["Example: Write the Marketing draft on Tuesday, 19:00-21:00.", "Yes", "Yes", "Yes"])

step("Step 9. Add my new rule to my template", 5, [
    "Copy the new rule the AI suggested. Change the words if you want.",
    "Add it to your template in your notes app and save the new version.",
])
answer("Step 9: my new template rule", 2,
       ex="Example: For each task, estimate how many hours it needs, and plan the start day so that it finishes one day before the due date.")

doc.add_paragraph("Step 10. My Conclusion (5 min)", style="Heading 2")
para("Write three sentences in your own words. Do not copy the AI's words.")
answer("Step 10: my biggest difficulty", 2,
       ex="Example: My biggest difficulty is starting big assignments too late (Type 3).")
answer("Step 10: how the AI's general advice differed from my specific actions", 2,
       ex="Example: The AI's first advice was \"avoid procrastination,\" but my new actions have a real task, a day, and a time, such as \"Write the Marketing draft on Tuesday, 19:00-21:00.\"")
answer("Step 10: how and when I will check my actions next Sunday", 2,
       ex="Example: Next Sunday at 21:00, I will answer yes or no for each action and run my template for the new week.")

doc.add_paragraph("Before You Submit", style="Heading 1")
bullets([
    "\u2610  I wrote 2 or 3 real difficulties with examples and circled the biggest one (Step 1).",
    "\u2610  I saved my template with the new rule (Step 5).",
    "\u2610  I checked every due date in my own plan against the original announcement (Step 7).",
    "\u2610  All 3 of my actions use a real task, a day, and a time (Step 8).",
    "\u2610  I removed classmates' names and personal details before using the AI (Step 7).",
    "\u2610  The file name is `FirstName_StudentID_M5_Worksheet.docx`, and I uploaded it to iLearn by 23:59 today.",
])

for t in doc.tables:
    for row in t.rows:
        tr_pr = row._tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit")
        tr_pr.append(cant)
    for row in t.rows[:-1]:
        for cell in row.cells:
            for par in cell.paragraphs:
                par.paragraph_format.keep_with_next = True

print(f"Write-here places: {write_count}")
OUT.parent.mkdir(exist_ok=True)
doc.save(str(OUT))
print(f"Saved {OUT}")
