#!/usr/bin/env python3
"""Build the Session 5.2 lecture deck (16:9 HTML + PDF).

Usage: python3 scripts/build_session_5_2_deck.py
Output: slides/session_5_2_lecture.html, slides/session_5_2_lecture.pdf

Session 5.2 (agent skills in Google Antigravity) does not follow the standard
session format (no poor/improved prompts), so it has its own builder. It uses
the same slide design as the other decks. Text and tables come from 1169.md
where possible, so editing the lecture page and rerunning keeps the deck in sync.
"""

from __future__ import annotations

import re
from pathlib import Path

from pypdf import PdfReader
from weasyprint import HTML

import build_session_2_1_deck as d
import build_standard_session_deck as sd
from build_standard_session_deck import blocks, card, dedent, elements, ol, session_text, table_html, ul
from chat_box import CHAT_CSS, chat


def _nw(code_text: str) -> str:
    """Short file and folder names stay on one line; long commands may wrap."""
    return ' class="nw"' if len(code_text) <= 24 else ""


def md_inline(text: str) -> str:
    """Like the shared md_inline, but keep `code` as <code>: file names, folder names, and text students type."""
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    codes: list[str] = []

    def keep(m: re.Match) -> str:
        codes.append(f"<code{_nw(m.group(1))}>{d.esc(m.group(1))}</code>")
        return f"\x00{len(codes) - 1}\x00"

    html = d.inline(re.sub(r"`([^`]+)`", keep, text))  # bold may wrap around code, so mark code first
    return re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], html)


sd.md_inline = md_inline  # the shared helpers (card text, ol, ul, table_html) use this version in this deck only

ROOT = Path(__file__).resolve().parents[1]
NUM = "5.2"
HTML_PATH = ROOT / "slides" / "session_5_2_lecture.html"
PDF_PATH = ROOT / "slides" / "session_5_2_lecture.pdf"

EXTRA_CSS = r'''
code { font-family: 'Cascadia Mono', Consolas, 'DejaVu Sans Mono', monospace; font-size: .88em; font-weight: normal; color: #0f172a;
       background: #eef1f5; border: 1px solid #d5dbe3; border-radius: 4px; padding: 0 .22em; overflow-wrap: anywhere; }
b code, h2 code, th code { font-weight: bold; }
code.nw { white-space: nowrap; }
.title-slide { width: 16in; height: 9in; padding: 1in 1.1in; display: flex; flex-direction: column; justify-content: center;
  background: linear-gradient(135deg, #172033 0%, #263a5e 100%); color: #fff; page-break-after: always; }
.title-slide .kicker { font-size: 22px; font-weight: bold; letter-spacing: .14em; text-transform: uppercase; color: #fca5a5; }
.title-slide h1 { font: bold 72px/1.08 Georgia, 'Times New Roman', serif; margin: 18px 0 22px; color: #fff; }
.title-slide .q { font-size: 34px; line-height: 1.3; color: #e2e8f0; border-left: 6px solid #f87171; padding-left: 22px; max-width: 12in; }
.title-slide .foot { margin-top: 48px; font-size: 20px; color: #cbd5e1; }
.file { border: 1px solid #94a3b8; border-radius: 12px; background: #0f172a; color: #e2e8f0; padding: 16px 20px; }
.file .fname { font: bold 16px Arial, sans-serif; color: #94a3b8; letter-spacing: .06em; margin-bottom: 8px; }
.file pre { margin: 0; white-space: pre-wrap; font: 19px/1.38 'Courier New', monospace; }
.file .hl { color: #fbbf24; }
.file .cm { color: #86efac; }
.file.weak { border-color: #fda4af; }
.file.good { border-color: #86efac; }
.steps3 .card h2 { font-size: 26px; }
.big-note { margin-top: 16px; font: bold 30px/1.25 Georgia, serif; color: #991b1b; text-align: center; }
table.data.small { font-size: 20px; }
table.data.small th { font-size: 18px; padding: 7px 10px; }
table.data.small td { padding: 7px 10px; }
'''


def file_box(name: str, body_html: str, kind: str = "") -> str:
    return f'<div class="file {kind}"><div class="fname">{d.esc(name)}</div><pre>{body_html}</pre></div>'


def agent_chat(text: str, kind: str, label: str) -> str:
    return (chat(text, kind, label)
            .replace("AI Chat", "Antigravity | New Conversation")
            .replace("Message AI...", "Ask the agent..."))


def numbered(items: list[str], start: int = 1) -> str:
    """Numbered list that can start at any number (WeasyPrint ignores <ol start>)."""
    return ('<ol style="list-style:none;padding-left:0">'
            + "".join(f'<li style="padding-left:30px;text-indent:-30px">{start + i}.&nbsp; {md_inline(x)}</li>' for i, x in enumerate(items))
            + "</ol>")


def md_tables(text: str) -> list[tuple[list[str], list[list[str]]]]:
    return [v for k, v in elements(dedent(text)) if k == "table"]


# ---------------- realistic OS windows (Windows 11 / macOS replicas) ----------------

def _font_face() -> str:
    """Cascadia Mono (SIL OFL) for the Windows Terminal look, if it is on this machine."""
    for path in (ROOT / "assets" / "fonts" / "CascadiaMono.ttf", Path("/mnt/c/Windows/Fonts/CascadiaMono.ttf"),
                 Path("C:/Windows/Fonts/CascadiaMono.ttf")):
        if path.exists():
            return f"@font-face {{ font-family: 'Cascadia Mono'; src: url('{path.as_uri()}'); }}"
    return ""


OS_CSS = r'''
.win-term { border: 1px solid #3b3b3b; border-radius: 8px; overflow: hidden; background: #0c0c0c; box-shadow: 0 6px 18px rgba(0,0,0,.28); }
.win-term .tabs { background: #1f1f1f; height: 34px; display: flex; align-items: flex-end; padding: 0 0 0 8px; position: relative; }
.win-term .tab { background: #0c0c0c; color: #fff; font: 15px Arial, sans-serif; height: 28px; padding: 0 12px; border-radius: 7px 7px 0 0; display: flex; align-items: center; gap: 8px; min-width: 190px; }
.win-term .tab .ico { width: 16px; height: 13px; background: #000; border: 1px solid #8a8a8a; color: #fff; font: 7px/11px 'Cascadia Mono', monospace; text-align: center; }
.win-term .tab .x { margin-left: auto; color: #bbb; font-size: 13px; }
.win-term .plus { color: #ccc; font: 16px Arial, sans-serif; padding: 0 10px 6px; }
.win-term .ctrl, .win-np .ctrl { position: absolute; right: 0; top: 0; height: 34px; display: flex; }
.win-term .ctrl span, .win-np .ctrl span { width: 44px; text-align: center; font: 13px/34px Arial, sans-serif; color: #e6e6e6; }
.win-term pre { margin: 0; padding: 8px 12px 12px; color: #cccccc; white-space: pre-wrap; overflow-wrap: anywhere; font: 17px/1.3 'Cascadia Mono', Consolas, 'DejaVu Sans Mono', monospace; }
.win-term pre b { color: #ffffff; font-weight: bold; }
.mac-win { border: 1px solid #c4c4c4; border-radius: 10px; overflow: hidden; background: #fff; box-shadow: 0 6px 18px rgba(0,0,0,.22); }
.mac-win .bar { height: 28px; background: #e8e6e8; border-bottom: 1px solid #cfcfcf; position: relative; text-align: center; font: 15px/28px Arial, sans-serif; color: #4d4d4d; }
.mac-win .lights { position: absolute; left: 10px; top: 8px; display: flex; gap: 8px; }
.mac-win .lights span { width: 12px; height: 12px; border-radius: 50%; display: block; }
.mac-win .l1 { background: #ff5f57; border: 1px solid #e2463f; } .mac-win .l2 { background: #febc2e; border: 1px solid #e1a116; } .mac-win .l3 { background: #28c840; border: 1px solid #14ae2c; }
.mac-win pre { margin: 0; padding: 6px 8px 10px; color: #000; white-space: pre-wrap; overflow-wrap: anywhere; font: 17px/1.3 Menlo, 'SF Mono', 'DejaVu Sans Mono', monospace; }
.mac-win pre b { font-weight: bold; }
.win-np { border: 1px solid #c9c9c9; border-radius: 8px; overflow: hidden; background: #fff; box-shadow: 0 6px 18px rgba(0,0,0,.18); }
.win-np .tabs { background: #f3f3f3; height: 34px; display: flex; align-items: flex-end; padding-left: 8px; position: relative; }
.win-np .tab { background: #fff; color: #1a1a1a; font: 15px Arial, sans-serif; height: 28px; padding: 0 12px; border-radius: 7px 7px 0 0; display: flex; align-items: center; gap: 8px; min-width: 150px; }
.win-np .tab .ico { width: 12px; height: 14px; background: #4aa3df; border-radius: 2px; }
.win-np .tab .x { margin-left: auto; color: #555; }
.win-np .ctrl span { color: #333; }
.win-np .menu { font: 15px Arial, sans-serif; color: #1a1a1a; padding: 6px 14px; border-bottom: 1px solid #ececec; word-spacing: 18px; }
.win-np pre { margin: 0; padding: 10px 14px; min-height: 70px; color: #000; white-space: pre-wrap; overflow-wrap: anywhere; font: 17px/1.35 'Cascadia Mono', Consolas, 'DejaVu Sans Mono', monospace; }
.win-np .status { background: #f3f3f3; border-top: 1px solid #e5e5e5; font: 14px Arial, sans-serif; color: #444; padding: 5px 14px; text-align: right; word-spacing: 2px; }
.win-dialog { width: 100%; border: 1px solid #d0d0d0; border-radius: 8px; overflow: hidden; background: #fff; box-shadow: 0 10px 28px rgba(0,0,0,.25); font-family: Arial, sans-serif; }
.win-dialog .body { padding: 24px 28px 18px; }
.win-dialog .title { font-size: 28px; font-weight: bold; color: #1a1a1a; margin-bottom: 10px; }
.win-dialog .body div { font-size: 22px; color: #1a1a1a; line-height: 1.35; }
.win-dialog .foot { background: #f3f3f3; border-top: 1px solid #e5e5e5; padding: 18px 28px; display: flex; gap: 10px; }
.win-dialog .btn { display: block; flex: 1; text-align: center; font-size: 22px; padding: 10px 0; border-radius: 4px; border: 1px solid #d0d0d0; background: #fff; color: #1a1a1a; }
.win-dialog .btn.primary { background: #005fb8; border-color: #005fb8; color: #fff; box-shadow: 0 0 0 2px #fff, 0 0 0 4px #1a1a1a; }
.win-term pre.sm, .mac-win pre.sm { font-size: 14px; line-height: 1.25; }
.os-cap { font: bold 16px Arial, sans-serif; color: #475569; letter-spacing: .06em; text-transform: uppercase; margin: 0 0 6px; }
'''


def win_terminal(body_html: str, caption: str = "", small: bool = False) -> str:
    """Windows 11 Windows Terminal window with a Command Prompt tab (dark theme)."""
    cap = f'<div class="os-cap">{d.esc(caption)}</div>' if caption else ""
    return (cap + '<div class="win-term"><div class="tabs"><div class="tab"><span class="ico">C:\\</span>Command Prompt'
            '<span class="x">✕</span></div><span class="plus">+&nbsp;&nbsp;⌄</span>'
            '<div class="ctrl"><span>─</span><span>☐</span><span>✕</span></div></div>'
            f"<pre{' class=sm' if small else ''}>{body_html}</pre></div>")


def mac_window(title: str, body_html: str, caption: str = "", small: bool = False) -> str:
    """macOS window (Terminal or TextEdit, light theme)."""
    cap = f'<div class="os-cap">{d.esc(caption)}</div>' if caption else ""
    return (cap + '<div class="mac-win"><div class="bar"><div class="lights"><span class="l1"></span><span class="l2"></span>'
            f'<span class="l3"></span></div>{d.esc(title)}</div><pre{" class=sm" if small else ""}>{body_html}</pre></div>')


def win_notepad(file_name: str, text: str, status: str, caption: str = "") -> str:
    """Windows 11 Notepad window."""
    cap = f'<div class="os-cap">{d.esc(caption)}</div>' if caption else ""
    return (cap + f'<div class="win-np"><div class="tabs"><div class="tab"><span class="ico"></span>{d.esc(file_name)}'
            '<span class="x">✕</span></div><span style="color:#333;font:16px Arial;padding:0 10px 6px">+</span>'
            '<div class="ctrl"><span>─</span><span>☐</span><span>✕</span></div></div>'
            '<div class="menu">File Edit View</div>'
            f'<pre>{d.esc(text)}</pre><div class="status">{d.esc(status)}</div></div>')


def win_dialog(path: str) -> str:
    """Windows 11 Notepad message when the file does not exist (matches a real screenshot)."""
    return ('<div class="win-dialog"><div class="body"><div class="title">Notepad</div>'
            f"<div>Cannot find the {path} file.</div><br><div>Do you want to create a new file?</div></div>"
            '<div class="foot"><span class="btn primary">Yes</span><span class="btn">No</span></div></div>')


WIN_P = "C:\\Users\\James\\Documents\\James_S1234567&gt;"
MAC_P = "james@MacBook-Air James_S1234567 % "


def build() -> str:
    title, section = session_text(NUM)
    bl = blocks(section)
    pages: list[str] = []
    n = 1

    def add(kicker: str, heading: str, subtitle: str, content: str) -> None:
        nonlocal n
        n += 1
        html = d.slide(kicker, heading, subtitle, content, n).replace("Session 2.1", f"Session {NUM}")
        parts = re.split(r"(<pre[\s\S]*?</pre>)", html)
        pages.append("".join(x if x.startswith("<pre") else re.sub(r"`([^`<>\n]+)`", lambda m: f"<code{_nw(m.group(1))}>{m.group(1)}</code>", x) for x in parts))

    # 0. Opening illustration (full page, before the title)
    pages.append(
        '<section style="width:16in;height:9in;box-sizing:border-box;page-break-after:always;display:flex;'
        'align-items:center;justify-content:center;background:white;overflow:hidden">'
        '<img src="assets/session_5_2_agent_skills_before_after.png" '
        'alt="From repeated prompts and clutter to an organized workflow supported by an agent skill" '
        'style="width:100%;height:100%;object-fit:contain"></section>')

    # 1. Title
    pages.append(
        '<section class="title-slide"><div class="kicker">Business AI Tools | Session 5.2</div>'
        f"<h1>{d.esc(title)}</h1>"
        '<div class="q">"Can the AI agent do the job I repeat every week, in the same way every time, without me pasting the same long prompt?"</div>'
        '<div class="foot">Tool: Google Antigravity | Practice files: Skills Lab starter folder (ZIP) | Web worksheet</div></section>')

    # Contents
    add("Contents", "Today's map", "Three hours. One lesson, one practice setup, three exercises.",
        table_html(["", "Part", "What you do", "When"], [
            ["**1**", "**Lesson**", "Why saved prompts fail, the words you need, and how the agent uses a skill", "Hour 1, 20 min"],
            ["**2**", "**Practice setup (W1-W3)**", "Command Prompt (Mac: Terminal) and Notepad (Mac: TextEdit). Send each result to Teams.", "Hour 1, 30 min"],
            ["**3**", "**Exercise 1: My first skill**", "Install `tea-shop-voice`, compare before and after, change it, test when it starts", "Hour 2, 25 min"],
            ["**4**", "**Exercise 2: Supporting files**", "`expense-checker` with a policy file, `sales-brief` with a template and a script", "Hours 2-3, 45 min"],
            ["**5**", "**Exercise 3: Your own skill**", "Mia's planner as a skill, build and test your own skill, skill swap", "Hour 3, 30 min"],
            ["**6**", "**Finish**", "Troubleshooting, submit the worksheet", "End of class"],
        ]))

    # 2. Problem
    add("Problem first", "What problem are we solving?", "Kevin, shift manager at Pearl Lane Tea, a small bubble tea shop (fictional)",
        '<div class="grid two">'
        + card("The situation", "Three jobs, again and again", ul([
            "**Every day:** reply to customer messages.",
            "**Every month:** check staff expense claims.",
            "**Every month:** write a sales brief for the owner.",
            "**His method:** keep a long prompt in his notes app and paste it into an AI chat."]))
        + card("What went wrong", "Last month", ul([
            "He forgot to paste the expense policy. The AI used a \"NT$500 meal limit\" that it invented.",
            "A new part-time worker used her own prompt. Her reply said \"We apologize for any inconvenience\" and offered a refund that only the manager may give.",
            "The October and November briefs had different layouts. The owner could not compare them."]), "alert")
        + '</div><p class="big-note">Root problem: the AI cannot find Kevin\'s know-how in his notes app.<br>Every person and every chat starts from zero.</p>')

    # 3. Why the prompts failed (Lecture Part 1 table)
    lecture = bl["Lecture Content (Hour 1 - 20 Minutes)"] if "Lecture Content (Hour 1 - 20 Minutes)" in bl else next(
        v for k, v in bl.items() if k.startswith("Lecture Content"))
    lec_tables = md_tables(lecture)
    add("Part 1", "Why Kevin's prompts failed", "The know-how lives in Kevin's notes app, where the AI cannot find it.",
        table_html(*lec_tables[0])
        + '<p class="big-note">A saved prompt helps only the person who remembers to paste it.<br>A skill stays in the workspace, and the agent finds it by itself.</p>')

    # 4. Goal and plan
    add("Goal", "Today's goal and plan", "Three hours, mostly hands-on.",
        f'<p style="font-size:24px;margin:0 0 4px">{md_inline("**Goal:** turn a job you repeat into an **agent skill**: a folder of instructions the AI agent finds and uses by itself.")}</p>'
        + '<div style="font-size:21px;columns:2;margin:0 0 10px">' + ul([
            "**Install** skills and test when they start",
            "**Change** their rules in one file",
            "**Add** supporting files: a policy, a template, a script",
            "**Build** and test your own skill"]) + "</div>"
        + table_html(["Time", "What you do", "Skill you use or build"], [
            ["Hour 1: 20 min lesson + 30 min practice setup", "Learn the words. Practice Command Prompt (Mac: Terminal) and Notepad (Mac: TextEdit): basic, medium, advanced.", "`hello.txt`, `hello-skill`"],
            ["Hour 2: Exercise 1 (25 min) + Exercise 2, Steps 6-7 (25 min)", "Install your first skill and test it. Check expenses with a policy file, then change the policy.", "`tea-shop-voice`, `expense-checker`"],
            ["Hour 3: Exercise 2, Steps 8-9 (20 min) + Exercise 3 (30 min)", "Sales briefs with a template and a script. Mia's planner. Build your own skill and swap.", "`sales-brief`, `deadline-planner`, your own skill"],
        ]))

    # 5. Tool rule
    add("Rule for this session", "Which AI to use and how", "Follow this rule for every request today.",
        '<div class="grid two">'
        + card("Tools", "What you use", ul([
            "**AI:** the **Google Antigravity** app, version 2.40 or later. Not Antigravity IDE.",
            "**Where:** your own laptop, signed in with your own Google account.",
            "**\"The agent\":** the AI you talk to in an Antigravity conversation.",
            "**Install and change skills:** File Explorer (Windows) or Finder (Mac), and Notepad (Windows) or TextEdit (Mac)."]))
        + card("Rules", "Rules for today", ul([
            "End **every** request with `Answer in English.`",
            "All companies, people, and numbers in the practice files are fictional.",
            "Do not put real personal data into the agent."]), "alert")
        + "</div>")

    # 6-7. Words (Lecture Part 2)
    part2 = re.search(r"\*\*Part 2:.*?\*\*(.*?)- \*\*Part 3", lecture, re.S).group(1)
    words = [re.match(r"\*\*(.+?):\*\*\s*(.*)", v).groups() for k, v in elements(dedent(part2)) if k == "bullet"]
    for start in range(0, len(words), 4):
        chunk = words[start:start + 4]
        add("Part 2", "Words you need first" + (" (continued)" if start else ""), "Learn these before you open Antigravity.",
            table_html(["Word", "Meaning"], [[f"**{w}**", m] for w, m in chunk]))

    # 8. Prompt vs skill
    part3 = lecture[lecture.index("**Part 3"):]
    p3_tables = md_tables(part3)
    add("Part 3", "Saved prompt vs. skill", "The same instructions, kept in a different place.", table_html(*p3_tables[0]))

    # 9. How the agent uses a skill
    steps = [v for k, v in elements(dedent(part3)) if k == "number"][:3]
    add("Part 3", "How the agent uses a skill", "It reads a short list first, and the full skill only when it matches.",
        '<div class="grid three steps3">'
        + "".join(card(f"Step {i}", t, f"<p>{md_inline(s)}</p>") for i, (t, s) in enumerate(
            zip(["It sees the list", "It opens the match", "It follows the steps"], steps), 1))
        + '</div><p class="big-note">The description decides IF. The body decides HOW.</p>')

    # 10. SKILL.md anatomy
    anatomy = (
        '<span class="hl">---</span>\n'
        '<span class="hl">name:</span> tea-shop-voice             <span class="cm">&lt;- same as the folder name</span>\n'
        '<span class="hl">description:</span> Writes replies to Pearl Lane Tea customer\n'
        '  messages ... in the shop\'s brand voice. Use when asked to\n'
        '  reply to, answer, or respond to a customer message, review,\n'
        '  or complaint ... Don\'t use for emails to suppliers or staff,\n'
        '  reports, or data analysis.\n'
        '<span class="hl">---</span>                               <span class="cm">&lt;- header ends, body starts</span>\n'
        '# Pearl Lane Tea: customer reply voice\n'
        '## Shop facts (use only these facts)  <span class="cm">&lt;- no invented facts</span>\n'
        '## Voice rules                        <span class="cm">&lt;- numbered, one idea each</span>\n'
        '## Never write                        <span class="cm">&lt;- banned phrases</span>\n'
        '## Skill tag (for class testing)      <span class="cm">&lt;- [Skill used: tea-shop-voice]</span>')
    add("Part 3", "A `SKILL.md`, part by part", "File: `.agents/skills/tea-shop-voice/SKILL.md`",
        '<div class="grid two" style="flex:0 0 auto"><div style="flex:1.6">' + file_box("SKILL.md", anatomy) + "</div>"
        + '<div class="stack">' + card("Header", "Name + description", "<p>The agent sees only this part when it decides.</p>")
        + card("Body", "Steps, rules, output format", "<p>The agent reads this after it decides to use the skill.</p>", "good")
        + "</div></div>")

    # 11-12. Description examples
    poor_reasons = ["It does not say what the skill produces (a reply in the shop's voice).",
                    "It gives no words people use when they need it (reply, answer, respond, review, complaint).",
                    "It does not say when **not** to use it."]
    add("Compare examples", "Poor description", "Same skill. Only the description is different.",
        '<div class="grid two">' + '<div>' + file_box("SKILL.md header - do not use", '<span class="hl">description:</span> Customer stuff.', "weak") + "</div>"
        + '<div class="stack">' + card("What often happens", "A typical result",
                                       "<p>The skill does not start for \"A customer asked about dairy-free drinks. What should we answer?\" It may start for an email to a supplier.</p>", "alert")
        + card("Why it is weak", "Reasons", ul(poor_reasons)) + "</div></div>")
    good_desc = ('<span class="hl">description:</span> Writes replies to Pearl Lane Tea\n'
                 '  customer messages (complaints, questions, and\n  praise) in the shop\'s brand voice.\n'
                 '  Use when asked to reply to, answer, or respond to\n  a customer message, review, or complaint for\n  Pearl Lane Tea.\n'
                 '  Don\'t use for emails to suppliers or staff,\n  reports, or data analysis.')
    add("Compare examples", "Improved description", "What + when + when not.",
        '<div class="grid two"><div>' + file_box("SKILL.md header - use this pattern", good_desc, "good") + "</div>"
        + card("Why it works", "Three parts", ul([
            "**What:** \"Writes replies ... in the shop's brand voice.\"",
            "**When:** the words people really use: reply, answer, respond, message, review, complaint.",
            "**When not:** \"Don't use for emails to suppliers or staff\" stops it on similar but wrong requests."]), "good")
        + "</div>")


    # Practice setup: Command Prompt and Notepad
    wkey = next(k for k in bl if k.startswith("Practice setup"))
    wtext = dedent(bl[wkey])
    w_tables = md_tables(wtext)

    def os_steps(chunk: str, os_name: str) -> tuple[list[str], list[str]]:
        part_md = chunk.split(f"*{os_name}*")[1]
        other = "*Mac*" if os_name == "Windows" else "*Windows*"
        part_md = part_md.split(other)[0].split("Check the answer")[0]
        els = elements(part_md)
        return [v for k, v in els if k == "number"], [v for k, v in els if k == "fence"]

    def level(name: str) -> str:
        start = wtext.index(f"**{name} practice")
        nxt = [wtext.find(f"**{n} practice") for n in ("Basic", "Medium", "Advanced") if wtext.find(f"**{n} practice") > start]
        return wtext[start:min(nxt) if nxt else len(wtext)]

    def check_of(chunk: str) -> str:
        m = re.search(r"Check the answer[^:]*:\s*(.+)", chunk)
        t = m.group(1).strip() if m else ""
        return t[:1].upper() + t[1:]

    def steps_slide(kicker, heading, subtitle, steps, start=1, side=""):
        body = numbered(steps, start)
        if side:
            add(kicker, heading, subtitle, f'<div class="grid two">{card("Steps", "Do them in order", body)}<div class="stack">{side}</div></div>')
        else:
            add(kicker, heading, subtitle, '<div class="grid one">' + card("Steps", "Do them in order", body) + "</div>")

    add("Hour 1 | Practice setup", "Practice setup: Command Prompt and Notepad", "30 minutes. You will use these two tools in every exercise today.",
        table_html(["Level", "Time", "What you make", "What you learn"], [
            ["**W1 Basic**", "10 min", "`hello.txt` in a `FirstName_StudentID` folder", "Open Command Prompt in a folder, open Notepad from it, save, and check the file"],
            ["**W2 Medium**", "10 min", "`hello-skill/SKILL.md` in `.agents/skills`", "Make folders and a `SKILL.md` with commands, and check the path"],
            ["**W3 Advanced**", "10 min", "A backup and a compared change", "Back up a skill, change it, add a line by command, and compare the two files"],
        ]) + '<p class="big-note">Windows: Command Prompt + Notepad. Mac: Terminal + TextEdit.</p>')
    add("Hour 1 | Practice setup", "Words for this practice", "Learn these words first.", table_html(*w_tables[0]))
    add("Hour 1 | Practice setup", "Commands you use today", "Type one command, then press Enter (Mac: Return).", table_html(*w_tables[1]))
    add("Hour 1 | Practice setup", "Send your proof to Teams after W1, W2, and W3",
        "The last step of each practice clears the window and runs the check. Then you send a picture of that window.",
        '<div class="grid two">'
        + card("How", "Screenshot, paste, send", numbered([
            "**Make the window larger** so every line of the result is visible. Small text? **Ctrl +** (Mac: **Cmd +**).",
            "Windows: press **Windows key + Shift + S**, choose **Window mode**, and click the Command Prompt window.",
            "Mac: press **Cmd + Ctrl + Shift + 4**, then **Space**, and click the Terminal window.",
            "**Teams:** go to the place your teacher gives in class. Type `W1 - [first name] - [student ID]`, press **Ctrl+V** (Mac: **Cmd+V**), and send."], 1))
        + card("Check before you send", "Your teacher checks the picture", ul([
            "It shows the **whole window**, from the first command to the last prompt line.",
            "Every line is **easy to read**.",
            "It shows **only today's result**: you typed `cls` (Mac: `clear`) first.",
            "Your **folder name** (first name + student ID) is visible in the prompt lines.",
            "The message says **which practice** (W1, W2, or W3), your first name, and your student ID.",
            "A picture of another student's screen does **not** count.",
            "Something wrong? Fix it, run the check again, and send a new picture."]), "alert")
        + "</div>")

    basic = level("Basic")
    win, win_f = os_steps(basic, "Windows")
    mac, mac_f = os_steps(basic, "Mac")
    w1_text = "Hello, my name is James.\nToday I am learning agent skills.\nThis file was made with Notepad."
    cmd_out = (f"{WIN_P}<b>dir</b>\n"
               " Volume in drive C has no label.\n Volume Serial Number is 6A2C-1F3B\n\n"
               " Directory of C:\\Users\\James\\Documents\\James_S1234567\n\n"
               "12/21/2026  10:15 AM    &lt;DIR&gt;          .\n"
               "12/21/2026  10:14 AM    &lt;DIR&gt;          ..\n"
               "12/21/2026  10:15 AM                93 hello.txt\n"
               "               1 File(s)             93 bytes\n\n"
               f"{WIN_P}<b>type hello.txt</b>\n{w1_text}\n\n{WIN_P}")
    steps_slide("Hour 1 | Practice setup", "W1 Basic (Windows): open Command Prompt in a folder", "Steps 1-2.", win[:2],
                side=card("Tip", "The address bar trick", "<p>Typing `cmd` in the File Explorer address bar opens Command Prompt in that same folder. The prompt line shows where you are.</p>", "good")
                + win_terminal("Microsoft Windows [Version 10.0.26100.4061]\n(c) Microsoft Corporation. All rights reserved.\n\n" + WIN_P,
                               "What you see after step 2"))
    steps_slide("Hour 1 | Practice setup", "W1 Basic (Windows): open Notepad and read the path", "Step 3. The message tells you which folder you are in.", win[2:3], start=3,
                side=win_dialog("C:\\Users\\James\\Documents\\James_S1234567\\hello.txt")
                + "<br>" + card("Read the path first", "Is it your practice folder?", "<p>Ends with `FirstName_StudentID\\hello.txt`: click <b>Yes</b>.<br>Shows `C:\\Users\\[your name]\\hello.txt`: click <b>No</b>. Command Prompt is in the wrong folder. Open it again from the address bar (step 2).</p>", "alert"))
    add("Hour 1 | Practice setup", "W1 Basic (Windows): write, save, and check", "Steps 4-7. If Windows is set to another language, the messages are in that language.",
        '<div class="grid two"><div class="stack" style="flex:1.15">' + card("Steps", "Do them in order", numbered(win[3:], 4)) + "</div>"
        + "<div>" + win_terminal(cmd_out, "Step 7: after cls - send this to Teams (W1)") + "</div></div>")
    steps_slide("Hour 1 | Practice setup", "W1 Basic (Mac): Terminal and TextEdit", "Same task on a Mac. Steps 1-3.", mac[:3],
                side=card("Important", "Turn off Smart Quotes and Smart Dashes", "<p>TextEdit can change `---` into a long dash. Then a `SKILL.md` header stops working. Do step 3 once.</p>", "alert")
                + mac_window("James_S1234567 — -zsh — 80×24",
                             "Last login: Mon Dec 21 10:02:11 on ttys000\njames@MacBook-Air ~ % <b>cd /Users/james/Documents/James_S1234567</b>\n" + MAC_P,
                             "What you see after step 2"))
    steps_slide("Hour 1 | Practice setup", "W1 Basic (Mac): write, save, and check", "Steps 4-6.", mac[3:], start=4,
                side=mac_window("hello.txt", w1_text, "Step 5: TextEdit") + "<br>"
                + mac_window("James_S1234567 — -zsh — 80×24",
                             f"{MAC_P}<b>pwd</b>\n/Users/james/Documents/James_S1234567\n{MAC_P}<b>ls</b>\nhello.txt\n"
                             f"{MAC_P}<b>cat hello.txt</b>\n{w1_text}\n{MAC_P}", "Step 6: after clear - send this to Teams (W1)"))

    medium = level("Medium")
    win, win_f = os_steps(medium, "Windows")
    mac, mac_f = os_steps(medium, "Mac")
    intro = "A skill is a folder with a `SKILL.md` file. Making the file with a command stops Save As from creating `SKILL.md.txt`."
    w2_dir = (f"{WIN_P}<b>dir /s /b .agents</b>\n"
              "C:\\Users\\James\\Documents\\James_S1234567\\.agents\\skills\n"
              "C:\\Users\\James\\Documents\\James_S1234567\\.agents\\skills\\hello-skill\n"
              "C:\\Users\\James\\Documents\\James_S1234567\\.agents\\skills\\hello-skill\\SKILL.md\n\n"
              f"{WIN_P}<b>type .agents\\skills\\hello-skill\\SKILL.md</b>\n" + d.esc(win_f[0]) + "\n\n" + WIN_P)
    add("Hour 1 | Practice setup", "W2 Medium (Windows): build a skill folder with commands", intro,
        '<div class="grid one">' + card("Steps", "In your `FirstName_StudentID` folder", ol(win)) + "</div>")
    add("Hour 1 | Practice setup", "W2 step 3: type this text in `SKILL.md`", "Windows and Mac. Type it exactly: three short dashes, not a long dash.",
        '<div class="grid one" style="flex:0 0 auto"><div>'
        + win_notepad("SKILL.md", win_f[0], "Ln 6, Col 37    100%    Windows (CRLF)    UTF-8", "Windows: Notepad") + "<br>"
        + mac_window("SKILL.md", d.esc(win_f[0]), "Mac: TextEdit") + "</div></div>"
        + f'<p class="note">{md_inline("Lines 1 and 4 are `---`. The `name:` line is the folder name. The last line is the skill tag. Save (**Ctrl+S**, Mac: **Cmd+S**) and close.")}</p>')
    add("Hour 1 | Practice setup", "W2 Medium (Mac): the same skill folder", "Same text in `SKILL.md`. Check the dashes.",
        '<div class="grid one">' + card("Steps", "In your `FirstName_StudentID` folder", ol(mac)) + "</div>")
    add("Hour 1 | Practice setup", "W2 proof: the folder list and the file text", "Steps 4-5. Send this window to Teams as W2.",
        '<div class="grid two" style="flex:0 0 auto"><div>' + win_terminal(w2_dir, "Windows: after cls, dir, and type", small=True) + "</div><div>"
        + mac_window("James_S1234567 — -zsh — 80×24",
                     f"{MAC_P}<b>find .agents</b>\n.agents\n.agents/skills\n.agents/skills/hello-skill\n.agents/skills/hello-skill/SKILL.md\n"
                     f"{MAC_P}<b>cat .agents/skills/hello-skill/SKILL.md</b>\n" + d.esc(win_f[0]) + f"\n{MAC_P}",
                     "Mac: after clear, find, and cat", small=True) + "</div></div>"
        + '<p class="note">Check: the last path ends with `hello-skill\\SKILL.md` (Mac: `hello-skill/SKILL.md`), not `SKILL.md.txt`. The file text has six lines, and lines 1 and 4 are exactly `---`.</p>')

    adv = level("Advanced")
    win, _ = os_steps(adv, "Windows")
    mac, _ = os_steps(adv, "Mac")
    add("Hour 1 | Practice setup", "W3 Advanced (Windows): back up, change, compare", "Keep a copy before you change a skill.",
        '<div class="grid one">' + card("Steps", "Do them in order", ol(win)) + "</div>")
    add("Hour 1 | Practice setup", "W3 Advanced (Mac): back up, change, compare", "`cp`, `echo`, and `diff`.",
        '<div class="grid one">' + card("Steps", "Do them in order", ol(mac)) + "</div>")
    hs = "C:\\Users\\James\\Documents\\James_S1234567\\.agents\\skills\\hello-skill&gt;"
    cp_dir = "C:\\Users\\James\\Documents\\James_S1234567"
    fc_out = (f"{hs}<b>fc SKILL_backup.txt SKILL.md</b>\n"
              "Comparing files SKILL_backup.txt and SKILL.MD\n"
              "***** SKILL_backup.txt\n"
              'Answer with one sentence: "Hello from my first skill!"\n'
              "End with: [Skill used: hello-skill]\n"
              "***** SKILL.MD\n"
              'Answer with one sentence: "Hello from James\'s skill!"\n'
              "End with: [Skill used: hello-skill]\n"
              "Answer in English.\n*****\n\n"
              f"{hs}<b>cd ..\\..\\..</b>\n\n"
              f"{WIN_P}<b>dir /s /b</b>\n"
              f"{cp_dir}\\.agents\n{cp_dir}\\hello.txt\n{cp_dir}\\.agents\\skills\n{cp_dir}\\.agents\\skills\\hello-skill\n"
              f"{cp_dir}\\.agents\\skills\\hello-skill\\SKILL.md\n{cp_dir}\\.agents\\skills\\hello-skill\\SKILL_backup.txt\n\n{WIN_P}")
    mp = "james@MacBook-Air hello-skill % "
    diff_out = (f"{mp}<b>diff SKILL_backup.txt SKILL.md</b>\n"
                "5,6c5,7\n"
                '&lt; Answer with one sentence: "Hello from my first skill!"\n'
                "&lt; End with: [Skill used: hello-skill]\n"
                "\\ No newline at end of file\n"
                "---\n"
                '&gt; Answer with one sentence: "Hello from James\'s skill!"\n'
                "&gt; End with: [Skill used: hello-skill]\n"
                "&gt; Answer in English.\n"
                f"{mp}<b>cd ../../..</b>\n"
                f"{MAC_P}<b>find . -not -name .DS_Store</b>\n"
                ".\n./hello.txt\n./.agents\n./.agents/skills\n./.agents/skills/hello-skill\n"
                "./.agents/skills/hello-skill/SKILL.md\n./.agents/skills/hello-skill/SKILL_backup.txt\n" + MAC_P)
    read_card = lambda os_word, old, new: card("How to read it", "Only your two changes", ul([
        f"**Old lines:** {old}. **New lines:** {new}.",
        "New: `Hello from [your first name]'s skill!` and `Answer in English.` on its own line.",
        "The file list shows `SKILL_backup.txt` and `SKILL.md` in `hello-skill`.",
        "`Answer in English.` joined to the line above? You did not press Enter in step 3. Fix the file, then run steps 5-6 again."]), "good")
    add("Hour 1 | Practice setup", "W3 proof (Windows): the compare result and the file list", "Steps 5-6. Send this window to Teams as W3.",
        '<div class="grid two"><div style="flex:1.5">' + win_terminal(fc_out, "After cls, fc, cd, and dir /s /b", small=True) + "</div>"
        + read_card("Windows", "under `SKILL_backup.txt`", "under `SKILL.MD`") + "</div>")
    add("Hour 1 | Practice setup", "W3 proof (Mac): the compare result and the file list", "Steps 5-6. Send this window to Teams as W3.",
        '<div class="grid two"><div style="flex:1.5">' + mac_window("James_S1234567 — -zsh — 80×24", diff_out, "After clear, diff, cd, and find", small=True) + "</div>"
        + read_card("Mac", "start with `<`", "start with `>`")
        .replace("</ul>", "<li>`\\ No newline at end of file` only means the old file did not end with Enter: ignore it.</li></ul>") + "</div>")
    add("Hour 1 | Practice setup", "Before you send: what each screenshot must show", "Your teacher checks these points. If one is missing, fix it and send a new picture.",
        table_html(["Practice", "Teams message", "The picture must show"], [
            ["**W1**", "`W1 - [first name] - [student ID]`", "Every prompt line shows **your** folder name (for example, `James_S1234567`). The list shows `hello.txt`. The file text has three lines, with **your** first name."],
            ["**W2**", "`W2 - [first name] - [student ID]`", "The last path ends with `hello-skill\\SKILL.md` (not `.txt`). The file text has six lines, and lines 1 and 4 are `---`."],
            ["**W3**", "`W3 - [first name] - [student ID]`", "The compare result shows only `Hello from [your first name]'s skill!` and `Answer in English.` as new lines. The file list shows `SKILL_backup.txt` and `SKILL.md`."],
        ]) + '<p class="big-note">One picture for each practice. The whole window. Every line readable.</p>')
    # 13. Starter folder
    practice = bl["Practice files"]
    add("Setup", "What is in the Skills Lab starter folder", "Download the ZIP from the Session 5.2 lecture page. Unzip it and move `Skills_Lab` to your `Documents` folder.",
        table_html(*md_tables(practice)[0]))

    # 14. Setup steps
    add("Setup", "Open the Skills Lab in Antigravity", "Use the Antigravity app (not Antigravity IDE). 5 minutes, before Exercise 1.",
        '<div class="grid two">' + card("File manager", "Unzip, move to `Documents`, look", ol([
            "Windows: `Downloads` > right-click the ZIP > **Extract All**. Cut `Skills_Lab` and paste it into `Documents`. Mac: double-click the ZIP, drag `Skills_Lab` onto `Documents`.",
            "Open it in File Explorer (Windows) or Finder (Mac). Find `.agents`, `inputs`, `output`, `skill_library`.",
            "**Mac:** cannot see `.agents`? Press **Cmd+Shift+.** (period).",
            "**Windows:** turn on **View > Show > File name extensions**."]))
        + card("Antigravity app", "Add the project, check three menus", ol([
            "Left sidebar: add a new project (next to **Projects**) > **Add Folder** > select `Skills_Lab` > **Create**.",
            "Click **+ New Conversation**.",
            "Under the message box: folder = `Skills_Lab`, **Local Checkout**, and the shield menu = **Request Review**, not Turbo."]), "good")
        + "</div>")

    # Exercise 1
    ex1 = dedent(next(v for k, v in bl.items() if k.startswith("Exercise 1")))
    ex1_fences = [v for k, v in elements(ex1) if k == "fence"]
    add("Hour 2 | Exercise 1", "Install a skill: copy one folder", "In File Explorer or Finder: copy from `skill_library`, paste into `.agents/skills`. Then + New Conversation.",
        '<div class="grid two" style="flex:0 0 auto">'
        + file_box("File Explorer / Finder - before", "Skills_Lab\n  .agents\n    skills          <span class=\"cm\">(empty)</span>\n  inputs\n  output\n  skill_library\n    <span class=\"hl\">tea-shop-voice</span>\n    expense-checker\n    ...")
        + file_box("File Explorer / Finder - after", "Skills_Lab\n  .agents\n    skills\n      <span class=\"hl\">tea-shop-voice</span>\n        SKILL.md\n  inputs\n  output\n  skill_library\n    expense-checker\n    ...", "good")
        + '</div><p class="big-note">Installed = `.agents/skills/[skill name]/SKILL.md`</p>'
        + '<p class="note" style="text-align:center">To change a skill: open the copy in `.agents/skills` with Notepad (Windows) or TextEdit (Mac), save, then + New Conversation.</p>')
    sp = "C:\\Users\\James\\Documents\\Skills_Lab&gt;"
    cmd = (f"{sp}<b>dir /s /b .agents\\skills</b>\n"
           "C:\\Users\\James\\Documents\\Skills_Lab\\.agents\\skills\\tea-shop-voice\n"
           "C:\\Users\\James\\Documents\\Skills_Lab\\.agents\\skills\\tea-shop-voice\\SKILL.md\n\n"
           f"{sp}<b>dir \"%USERPROFILE%\\.gemini\\config\\skills\"</b>\n"
           " Volume in drive C has no label.\n Volume Serial Number is 6A2C-1F3B\n\n"
           " Directory of C:\\Users\\James\\.gemini\\config\n\nFile Not Found\n\n" + sp)
    add("Hour 2 | Exercise 1", "Where is the skill saved? Check with Command Prompt",
        "File Explorer: open `Documents` > `Skills_Lab`, click the address bar, type `cmd`, press Enter.",
        '<div class="grid two" style="flex:0 0 auto"><div style="flex:1.7">' + win_terminal(cmd) + "</div>"
        + '<div class="stack">'
        + card("Workspace skill", "`.agents\\skills` in the project folder", "<p>Works only in this project. Today we use only these.</p>", "good")
        + card("Global skill", "`%USERPROFILE%\\.gemini\\config\\skills`", "<p>Works in every project on your computer. `File Not Found` or `cannot find the path` means you have none.</p>")
        + "</div></div>"
        + '<p class="note">Mac (Terminal): type `cd ` and a space, drag `Skills_Lab` into the window, press Return. Then: `find .agents/skills` and `ls ~/.gemini/config/skills`</p>')
    add("Hour 2 | Exercise 1", "Steps 2-3: before and after", "Same customer, same problem. First without the skill, then with it.",
        '<div class="grid two">' + agent_chat(ex1_fences[0], "weak", "Step 2 - Before (no skill installed)")
        + agent_chat(ex1_fences[1], "good", "Step 3 - After (skill installed, new conversation)") + "</div>")
    key_part = ex1[ex1.index("**Answer key 1"):]
    key_tables = md_tables(key_part)
    add("Hour 2 | Exercise 1", "Answer key 1: before and after", "Check the agent's reply to Message 2.",
        table_html(*key_tables[0]))
    add("Hour 2 | Exercise 1", "Step 4: change the skill", "Edit one file. Every later conversation follows it.",
        '<div class="grid two">' + card("Edit", "The copy in `.agents/skills/tea-shop-voice`", ol([
            "Change the sign-off to `[your first name], Pearl Lane Tea`.",
            "Add rule 7 of your own, for example: `7. End every reply by inviting the customer to visit again.`",
            "Open it with Notepad or TextEdit. Save (**Ctrl+S** or **Cmd+S**) and close it.",
            "Click + New Conversation. Send: `Reply to Message 3 in inputs/customer_messages.txt. Answer in English.`"]))
        + card("Check", "Did the change work?", ul([
            "The sign-off has your first name.",
            "The reply follows your rule 7.",
            "It does not promise how long the Taro Smoothie stays on the menu (a shop fact)."]), "good") + "</div>")
    trig = md_tables(ex1[: ex1.index("**Answer key 1")])[0]
    add("Hour 2 | Exercise 1", "Step 5: trigger test", "Send each request in its own new conversation. Did the tag appear?",
        table_html(*trig)
        + '<p class="note">T1: a correct answer offers oat milk for NT$15 more. T3: 75 minutes late, so one free drink coupon and no refund. If T2 shows the tag, read the "Don\'t use for" part of the description again.</p>')

    # Exercise 2
    ex2 = dedent(next(v for k, v in bl.items() if k.startswith("Exercise 2")))
    ex2_fences = [v for k, v in elements(ex2) if k == "fence"]
    add("Hours 2-3 | Exercise 2", "Skills with supporting files", "The skill folder holds more than instructions.",
        '<div class="grid two" style="flex:0 0 auto">'
        + file_box("expense-checker", "SKILL.md\nreferences/\n  <span class=\"hl\">expense_policy.md</span>   <span class=\"cm\">&lt;- six rules</span>")
        + file_box("sales-brief", "SKILL.md\nresources/\n  <span class=\"hl\">brief_template.html</span> <span class=\"cm\">&lt;- fixed layout</span>\nscripts/\n  <span class=\"hl\">make_brief.py</span>       <span class=\"cm\">&lt;- exact numbers</span>")
        + '</div><p class="big-note">Rules in a file: the agent cannot "forget to paste" them.</p>')
    add("Hours 2-3 | Exercise 2", "Steps 6-7: check expenses, then change the policy", "Install `expense-checker`. New conversation for each run.",
        '<div class="grid two">' + agent_chat(ex2_fences[0], "good", "Step 6 - copy and send")
        + card("Step 7", "Change the policy, not the prompt", ol([
            "Open `.agents/skills/expense-checker/references/expense_policy.md` in Notepad or TextEdit.",
            "Rule 3: change NT$250 to **NT$400** for a staff meal. Save.",
            "New conversation. Send the same request.",
            "Which claim left the list? How did E20 change?"])) + "</div>")
    ex2_tables = md_tables(ex2)
    exp_head, exp_rows = ex2_tables[0]
    add("Hours 2-3 | Exercise 2", "Answer key 2: expense claims", "24 claims checked. 10 problem claims, NT$11,200.",
        f'<table class="data small"><thead><tr>' + "".join(f"<th>{md_inline(h)}</th>" for h in exp_head)
        + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{md_inline(c)}</td>" for c in r) + "</tr>" for r in exp_rows)
        + "</tbody></table>")
    exp_notes = [v for k, v in elements(ex2[ex2.index("**Answer key 2"):ex2.index("**Answer key 3")]) if k == "bullet"]
    add("Hours 2-3 | Exercise 2", "Answer key 2: what to watch for", "Check the agent like a manager checks a new employee.",
        '<div class="grid two">' + card("Key", "Cannot decide and summary", ul(exp_notes[:2]))
        + card("Watch for", "Common AI mistakes and the policy change", ul(exp_notes[2:]), "alert") + "</div>")
    add("Hours 2-3 | Exercise 2", "Steps 8-9: sales brief, two methods", "The skill checks for Python first, then chooses.",
        '<div class="grid two">' + agent_chat(ex2_fences[1], "good", "Step 8 - copy and send")
        + '<div class="stack">'
        + card("Method: Script", "Python is installed", "<p>The script calculates every number and fills the template. Same input, same numbers, every time.</p>", "good")
        + card("Method: Template", "No Python", "<p>The agent calculates and fills the template. Check its numbers against the answer key.</p>")
        + card("Permission", "When the agent asks to run a command", "<p>Read it first: it should start with `python` or `python3`. Then allow it.</p>", "alert")
        + "</div></div>")
    sales_head, sales_rows = ex2_tables[1]
    sales_notes = [v for k, v in elements(ex2[ex2.index("**Answer key 3"):]) if k == "bullet"]
    add("Hours 2-3 | Exercise 2", "Answer key 3: sales briefs", "Step 9: run the same skill on November. Same layout, new numbers.",
        table_html(sales_head, sales_rows) + "".join(f'<p class="note">{md_inline(x)}</p>' for x in sales_notes))

    # Exercise 3
    ex3 = dedent(next(v for k, v in bl.items() if k.startswith("Exercise 3")))
    part_a = re.search(r"\*\*Part A[^*]*\*\*\s*(.*?)\n\s*\*\*Part B", ex3, re.S).group(1)
    add("Hour 3 | Exercise 3", "Part A: Mia's weekly plan as a skill", "Session 5.1's template, now a skill the agent finds by itself.",
        '<div class="grid two">' + agent_chat("Plan my week from inputs/announcements_week1.txt.\nAnswer in English.", "good",
                                             "Step 10 - copy and send")
        + card("Check the answer", "Expected result", ul([
            "The agent asks what day it is first (a rule in the skill). Reply: `Today is Monday. Answer in English.`",
            "Statistics Homework 4 says \"Not stated\".",
            "There is a question for the teacher about it.",
            "The last line is `[Skill used: deadline-planner]`."]), "good") + "</div>")
    part_b = ex3[ex3.index("**Part B"):ex3.index("**Part C")]
    ideas = [v for k, v in elements(part_b) if k == "bullet"]
    add("Hour 3 | Exercise 3", "Part B: build your own skill", "Steps 11-12 in the worksheet.",
        '<div class="grid two">' + card("Your task", "Plan, build, test", ol([
            "Choose one job that repeats, with the same kind of input each time.",
            "Plan it (Step 11): name, description (what, when, when not), output format, 2 \"Yes\" requests, 1 \"No\" request.",
            "Install `my-skill-template` (copy and paste). In the file manager, **Rename** the new folder to your skill name.",
            "In `SKILL.md` (Notepad or TextEdit): write the same name in the `name:` line and replace every `[square bracket]`. Save.",
            "Test each request in a new conversation. If a test fails, change the description or steps and test again."]))
        + card("Ideas", "Jobs that repeat", ul(ideas), "good") + "</div>")
    template = ('<span class="hl">---</span>\n<span class="hl">name:</span> meeting-actions\n'
                '<span class="hl">description:</span> Turns meeting notes into a table of\n'
                '  actions with the owner and the due date. Use when\n  asked to list actions, tasks, or next steps from\n'
                '  meeting notes or minutes. Don\'t use for writing a\n  meeting agenda or an email.\n<span class="hl">---</span>\n'
                '## Steps\n1. Find every action in the notes. ...\n## Output format\nTable: Action | Owner | Due date\n'
                '## Rules\n- If the owner or date is missing, write "Not stated".\n'
                '## Skill tag (for class testing)\nEnd with: [Skill used: meeting-actions]')
    add("Hour 3 | Exercise 3", "Example: a finished skill from the template", "Folder name = name line = tag name.",
        '<div class="grid two" style="flex:0 0 auto"><div style="flex:1.5">' + file_box(".agents/skills/meeting-actions/SKILL.md", template, "good") + "</div>"
        + card("Test it", "Three requests, three new conversations", ul([
            "Two requests that **should** start it.",
            "One similar request that should **not** start it.",
            "If a test fails: change the description or the steps, save, and test again."])) + "</div>")
    part_c = " ".join(v for k, v in elements(ex3[ex3.index("**Part C"):]) if k == "para")
    part_c = re.sub(r"^\*\*Part C[^*]*\*\*\s*", "", part_c)
    add("Hour 3 | Exercise 3", "Part C: skill swap", "Step 13 in the worksheet. 10 minutes.",
        '<div class="grid two">' + card("How it works", "Switch laptops", f"<p>{md_inline(part_c)}</p>")
        + card("Why", "The real test", ul([
            "You know what your skill is for. Your partner does not.",
            "If the skill does not start for your partner's words, add those words to the description.",
            "A good skill works for people who never read it."]), "good") + "</div>")

    # Troubleshooting
    trouble = [v for k, v in elements(dedent(bl["Troubleshooting"])) if k == "bullet"]
    add("Help", "Troubleshooting", "Check these before you ask for help.", '<div class="grid one">' + card("Fixes", "Common problems", ul(trouble)) + "</div>")

    # Report + success
    report_md = bl["Report"]
    report = re.findall(r"(?m)^  - \*\*(.+?):\*\* (.+)$", report_md)
    file_name = re.search(r"File name: `(\S+?\.pdf)`", report_md).group(1)
    add("Session worksheet", "Submit your worksheet",
        f"Complete the web worksheet in class. Save it as `{file_name}` and upload it to iLearn by the end of class.",
        '<div class="grid one">' + card("Submit", "The completed worksheet", ul([f"**{k}:** {v}" for k, v in report])) + "</div>")
    add("Finish and verify", "How to know the work is complete", "Check your worksheet before you hand it in.",
        '<div class="grid one">' + card("Verify", "Success check", ul([bl["Success check"].strip()]), "good") + "</div>")

    return ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            f"<title>Session {NUM}: {d.esc(title)} - Lecture Notes</title>"
            f"{d.STYLE}<style>{_font_face()}{CHAT_CSS}{EXTRA_CSS}{OS_CSS}</style></head><body>" + "".join(pages) + "</body></html>")


def main() -> None:
    HTML_PATH.write_text(build(), encoding="utf-8")
    HTML(filename=str(HTML_PATH), base_url=str(HTML_PATH.parent)).write_pdf(str(PDF_PATH))
    reader = PdfReader(str(PDF_PATH))
    for page_no, page in enumerate(reader.pages, start=1):
        box = page.mediabox
        if abs(float(box.width) - 1152) > 0.2 or abs(float(box.height) - 648) > 0.2:
            raise RuntimeError(f"page {page_no}: unexpected page size {box}")
    print(f"Session {NUM}: {len(reader.pages)} pages -> {PDF_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
