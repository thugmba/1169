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
from build_standard_session_deck import blocks, card, dedent, elements, md_inline, ol, session_text, table_html, ul
from chat_box import CHAT_CSS, chat

ROOT = Path(__file__).resolve().parents[1]
NUM = "5.2"
HTML_PATH = ROOT / "slides" / "session_5_2_lecture.html"
PDF_PATH = ROOT / "slides" / "session_5_2_lecture.pdf"

EXTRA_CSS = r'''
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


def build() -> str:
    title, section = session_text(NUM)
    bl = blocks(section)
    pages: list[str] = []
    n = 1

    def add(kicker: str, heading: str, subtitle: str, content: str) -> None:
        nonlocal n
        n += 1
        pages.append(d.slide(kicker, heading, subtitle, content, n).replace("Session 2.1", f"Session {NUM}"))

    # 1. Title
    pages.append(
        '<section class="title-slide"><div class="kicker">Business AI Tools | Session 5.2</div>'
        f"<h1>{d.esc(title)}</h1>"
        '<div class="q">"Can the AI agent do the job I repeat every week, in the same way every time, without me pasting the same long prompt?"</div>'
        '<div class="foot">Tool: Google Antigravity | Practice files: Skills Lab starter folder (ZIP) | Web worksheet</div></section>')

    # 2. Problem
    problem = bl["Problem"].strip()
    add("Problem first", "What problem are we solving?", "Kevin, shift manager at Pearl Lane Tea (fictional)",
        '<div class="grid one">' + card("The situation", "Three jobs, again and again", f"<p>{md_inline(problem)}</p>", "alert") + "</div>")

    # 3. Why the prompts failed (Lecture Part 1 table)
    lecture = bl["Lecture Content (Hour 1 - 20 Minutes)"] if "Lecture Content (Hour 1 - 20 Minutes)" in bl else next(
        v for k, v in bl.items() if k.startswith("Lecture Content"))
    lec_tables = md_tables(lecture)
    add("Part 1", "Why Kevin's prompts failed", "The know-how lives in Kevin's notes app, where the AI cannot find it.",
        table_html(*lec_tables[0])
        + '<p class="big-note">A saved prompt helps only the person who remembers to paste it.<br>A skill stays in the workspace, and the agent finds it by itself.</p>')

    # 4. Goal and plan
    goal = bl["Goal"].strip()
    add("Goal", "Today's goal and plan", "Three hours, mostly hands-on.",
        f'<p style="font-size:26px">{md_inline(goal)}</p>'
        + table_html(["Time", "What you do", "Skill you use or build"], [
            ["Hour 1: 20 min lesson + 30 min practice setup", "Learn the words. Practice Command Prompt (Mac: Terminal) and Notepad (Mac: TextEdit): basic, medium, advanced.", "hello.txt, hello-skill"],
            ["Hour 2: Exercise 1 (25 min) + Exercise 2, Steps 6-7 (25 min)", "Install your first skill and test it. Check expenses with a policy file, then change the policy.", "tea-shop-voice, expense-checker"],
            ["Hour 3: Exercise 2, Steps 8-9 (20 min) + Exercise 3 (30 min)", "Sales briefs with a template and a script. Mia's planner. Build your own skill and swap.", "sales-brief, deadline-planner, your own skill"],
        ]))

    # 5. Tool rule
    add("Rule for this session", "Which AI to use and how", "Follow this rule for every request today.",
        '<div class="grid one">' + card("Rule", "AI tool rule", f"<p>{md_inline(bl['AI tool rule'].strip())}</p>", "alert") + "</div>")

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
    add("Part 3", "A SKILL.md, part by part", "File: .agents/skills/tea-shop-voice/SKILL.md",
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
        part_md = part_md.split(other)[0].split("Check the answer:")[0]
        els = elements(part_md)
        return [v for k, v in els if k == "number"], [v for k, v in els if k == "fence"]

    def level(name: str) -> str:
        start = wtext.index(f"**{name} practice")
        nxt = [wtext.find(f"**{n} practice") for n in ("Basic", "Medium", "Advanced") if wtext.find(f"**{n} practice") > start]
        return wtext[start:min(nxt) if nxt else len(wtext)]

    def check_of(chunk: str) -> str:
        m = re.search(r"Check the answer:\s*(.+)", chunk)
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
            ["**W1 Basic**", "10 min", "hello.txt in a cmd_practice folder", "Open Command Prompt in a folder, open Notepad from it, save, and check the file"],
            ["**W2 Medium**", "10 min", "hello-skill/SKILL.md in .agents/skills", "Make folders and a SKILL.md with commands, and check the path"],
            ["**W3 Advanced**", "10 min", "A backup and a compared change", "Back up a skill, change it, add a line by command, and compare the two files"],
        ]) + '<p class="big-note">Windows: Command Prompt + Notepad. Mac: Terminal + TextEdit.</p>')
    add("Hour 1 | Practice setup", "Words for this practice", "Learn these words first.", table_html(*w_tables[0]))
    add("Hour 1 | Practice setup", "Commands you use today", "Type one command, then press Enter (Mac: Return).", table_html(*w_tables[1]))

    basic = level("Basic")
    win, win_f = os_steps(basic, "Windows")
    mac, mac_f = os_steps(basic, "Mac")
    cmd_mock = ('C:\\Users\\James\\Documents\\cmd_practice&gt; <span class="hl">notepad hello.txt</span>\n\n'
                'C:\\Users\\James\\Documents\\cmd_practice&gt; <span class="hl">dir</span>\n'
                '12/21/2026  10:15 AM    103 hello.txt\n\n'
                'C:\\Users\\James\\Documents\\cmd_practice&gt; <span class="hl">type hello.txt</span>\n'
                'Hello, my name is James.\nToday I am learning agent skills.\nThis file was made with Notepad.')
    steps_slide("Hour 1 | Practice setup", "W1 Basic (Windows): open Command Prompt in a folder", "Steps 1-2.", win[:2],
                side=card("Tip", "The address bar trick", "<p>Typing <b>cmd</b> in the File Explorer address bar opens Command Prompt in that same folder. The prompt line shows where you are.</p>", "good"))
    steps_slide("Hour 1 | Practice setup", "W1 Basic (Windows): open Notepad and read the path", "Step 3. The message tells you which folder you are in.", win[2:3], start=3,
                side=file_box("Notepad - the message you see", "Cannot find the\nC:\\Users\\James\\Documents\\<span class=\"hl\">cmd_practice\\hello.txt</span> file.\n\nDo you want to create a new file?\n\n        [ Yes ]   [ No ]")
                + "<br>" + card("Read the path first", "Is it your practice folder?", "<p>Ends with <b>cmd_practice\\hello.txt</b>: click <b>Yes</b>.<br>Shows <b>C:\\Users\\[your name]\\hello.txt</b>: click <b>No</b>. Command Prompt is in the wrong folder. Open it again from the address bar (step 2).</p>", "alert"))
    add("Hour 1 | Practice setup", "W1 Basic (Windows): write, save, and check", "Steps 4-7.",
        '<div class="grid two">' + card("Steps", "Do them in order", numbered(win[3:], 4))
        + '<div class="stack">' + file_box("Notepad - hello.txt (step 4)", d.esc(win_f[0])) + "<br>"
        + file_box("Command Prompt - what you see", cmd_mock) + "</div></div>")
    steps_slide("Hour 1 | Practice setup", "W1 Basic (Mac): Terminal and TextEdit", "Same task on a Mac. Steps 1-3.", mac[:3],
                side=card("Important", "Turn off Smart Quotes and Smart Dashes", "<p>TextEdit can change <b>---</b> into a long dash. Then a SKILL.md header stops working. Do step 3 once.</p>", "alert")
                + card("Commands", "Mac versions", "<p>dir → <b>ls</b><br>type → <b>cat</b><br>notepad → <b>open -e</b></p>", "good"))
    steps_slide("Hour 1 | Practice setup", "W1 Basic (Mac): write, save, and check", "Steps 4-6.", mac[3:], start=4,
                side=file_box("TextEdit - hello.txt (step 5)", d.esc(win_f[0])))

    medium = level("Medium")
    win, win_f = os_steps(medium, "Windows")
    mac, mac_f = os_steps(medium, "Mac")
    intro = "A skill is a folder with a SKILL.md file. Making the file with a command stops Save As from creating SKILL.md.txt."
    add("Hour 1 | Practice setup", "W2 Medium (Windows): build a skill folder with commands", intro,
        '<div class="grid two">' + card("Steps", "In cmd_practice", ol(win))
        + "<div>" + file_box("SKILL.md - type exactly", d.esc(win_f[0]), "good") + "</div></div>")
    add("Hour 1 | Practice setup", "W2 Medium (Mac): the same skill folder", "Same text in SKILL.md. Check the dashes.",
        '<div class="grid two">' + card("Steps", "In cmd_practice", ol(mac))
        + '<div class="stack">' + card("Check the answer", "Expected result", f"<p>{md_inline(check_of(medium))}</p>", "good") + "</div></div>")

    adv = level("Advanced")
    win, _ = os_steps(adv, "Windows")
    mac, _ = os_steps(adv, "Mac")
    add("Hour 1 | Practice setup", "W3 Advanced (Windows): back up, change, compare", "Keep a copy before you change a skill.",
        '<div class="grid one">' + card("Steps", "Do them in order", ol(win)) + "</div>")
    add("Hour 1 | Practice setup", "W3 Advanced (Mac): back up, change, compare", "cp, echo, and diff.",
        '<div class="grid one">' + card("Steps", "Do them in order", ol(mac)) + "</div>")
    fc_mock = ('&gt; <span class="hl">fc SKILL_backup.txt SKILL.md</span>\n'
               'Comparing files SKILL_backup.txt and SKILL.MD\n'
               '***** SKILL_backup.txt\n'
               'Answer with one sentence: "Hello from my first skill!"\n'
               'End with: [Skill used: hello-skill]\n'
               '***** SKILL.MD\n'
               'Answer with one sentence: "Hello from James\'s skill!"\n'
               'End with: [Skill used: hello-skill]\n'
               '<span class="hl">Answer in English.</span>\n*****')
    diff_mock = ('% <span class="hl">diff SKILL_backup.txt SKILL.md</span>\n'
                 '5c5\n'
                 '&lt; Answer with one sentence: "Hello from my first skill!"\n'
                 '---\n'
                 '&gt; Answer with one sentence: "Hello from James\'s skill!"\n'
                 '6a7\n'
                 '&gt; <span class="hl">Answer in English.</span>')
    add("Hour 1 | Practice setup", "W3: read the compare result", "Only your two changes should appear.",
        '<div class="grid two" style="flex:0 0 auto">' + file_box("Windows - fc", fc_mock) + file_box("Mac - diff", diff_mock) + "</div>"
        + '<p class="note">Old lines are under "SKILL_backup.txt" (Windows) or start with &lt; (Mac). New lines are under "SKILL.MD" or start with &gt;. '
        + 'If "Answer in English." is joined to the line above it, you did not press Enter at the end of the file in step 3: open it, put the rule on its own line, and save.</p>')
    # 13. Starter folder
    practice = bl["Practice files"]
    add("Setup", "What is in the Skills Lab starter folder", "Download the ZIP from the Session 5.2 lecture page.",
        table_html(*md_tables(practice)[0]))

    # 14. Setup steps
    add("Setup", "Open the Skills Lab in Antigravity", "Use the Antigravity app (not Antigravity IDE). 5 minutes, before Exercise 1.",
        '<div class="grid two">' + card("File manager", "Unzip and look", ol([
            "Unzip the file. You get a folder named **Skills_Lab**.",
            "Open it in File Explorer (Windows) or Finder (Mac). Find .agents, inputs, output, skill_library.",
            "**Mac:** cannot see .agents? Press **Cmd+Shift+.** (period).",
            "**Windows:** turn on **View > Show > File name extensions**."]))
        + card("Antigravity app", "Add the project, check three menus", ol([
            "Left sidebar: add a new project (next to **Projects**) > **Add Folder** > select Skills_Lab > **Create**.",
            "Click **+ New Conversation**.",
            "Under the message box: folder = Skills_Lab, **Local Checkout**, and the shield menu = **Request Review**, not Turbo."]), "good")
        + "</div>")

    # Exercise 1
    ex1 = dedent(next(v for k, v in bl.items() if k.startswith("Exercise 1")))
    ex1_fences = [v for k, v in elements(ex1) if k == "fence"]
    add("Hour 2 | Exercise 1", "Install a skill: copy one folder", "In File Explorer or Finder: copy from skill_library, paste into .agents/skills. Then + New Conversation.",
        '<div class="grid two" style="flex:0 0 auto">'
        + file_box("File Explorer / Finder - before", "Skills_Lab\n  .agents\n    skills          <span class=\"cm\">(empty)</span>\n  inputs\n  output\n  skill_library\n    <span class=\"hl\">tea-shop-voice</span>\n    expense-checker\n    ...")
        + file_box("File Explorer / Finder - after", "Skills_Lab\n  .agents\n    skills\n      <span class=\"hl\">tea-shop-voice</span>\n        SKILL.md\n  inputs\n  output\n  skill_library\n    expense-checker\n    ...", "good")
        + '</div><p class="big-note">Installed = .agents/skills/[skill name]/SKILL.md</p>'
        + '<p class="note" style="text-align:center">To change a skill: open the copy in .agents/skills with Notepad (Windows) or TextEdit (Mac), save, then + New Conversation.</p>')
    cmd = ('C:\\...\\Skills_Lab&gt; <span class="hl">dir /s /b .agents\\skills</span>\n'
           'C:\\...\\Skills_Lab\\.agents\\skills\\tea-shop-voice\n'
           'C:\\...\\Skills_Lab\\.agents\\skills\\tea-shop-voice\\SKILL.md\n\n'
           'C:\\...\\Skills_Lab&gt; <span class="hl">dir "%USERPROFILE%\\.gemini\\config\\skills"</span>\n'
           'The system cannot find the file specified.   <span class="cm">&lt;- no global skills</span>')
    add("Hour 2 | Exercise 1", "Where is the skill saved? Check with Command Prompt",
        "File Explorer: open Skills_Lab, click the address bar, type cmd, press Enter.",
        '<div class="grid two" style="flex:0 0 auto"><div style="flex:1.7">' + file_box("Command Prompt", cmd) + "</div>"
        + '<div class="stack">'
        + card("Workspace skill", ".agents\\skills in the project folder", "<p>Works only in this project. Today we use only these.</p>", "good")
        + card("Global skill", "%USERPROFILE%\\.gemini\\config\\skills", "<p>Works in every project on your computer.</p>")
        + "</div></div>"
        + '<p class="note">Mac (Terminal): type cd and a space, drag Skills_Lab into the window, press Return. Then: find .agents/skills and ls ~/.gemini/config/skills</p>')
    add("Hour 2 | Exercise 1", "Steps 2-3: before and after", "Same customer, same problem. First without the skill, then with it.",
        '<div class="grid two">' + agent_chat(ex1_fences[0], "weak", "Step 2 - Before (no skill installed)")
        + agent_chat(ex1_fences[1], "good", "Step 3 - After (skill installed, new conversation)") + "</div>")
    key_part = ex1[ex1.index("**Answer key 1"):]
    key_tables = md_tables(key_part)
    add("Hour 2 | Exercise 1", "Answer key 1: before and after", "Check the agent's reply to Message 2.",
        table_html(*key_tables[0]))
    add("Hour 2 | Exercise 1", "Step 4: change the skill", "Edit one file. Every later conversation follows it.",
        '<div class="grid two">' + card("Edit", "The copy in .agents/skills/tea-shop-voice", ol([
            "Change the sign-off to \"[your first name], Pearl Lane Tea\".",
            "Add rule 7 of your own, for example: \"7. End every reply by inviting the customer to visit again.\"",
            "Open it with Notepad or TextEdit. Save (**Ctrl+S** or **Cmd+S**) and close it.",
            "Click + New Conversation. Send: \"Reply to Message 3 in inputs/customer_messages.txt. Answer in English.\""]))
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
    add("Hours 2-3 | Exercise 2", "Steps 6-7: check expenses, then change the policy", "Install expense-checker. New conversation for each run.",
        '<div class="grid two">' + agent_chat(ex2_fences[0], "good", "Step 6 - copy and send")
        + card("Step 7", "Change the policy, not the prompt", ol([
            "Open .agents/skills/expense-checker/references/expense_policy.md in Notepad or TextEdit.",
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
        + card("Permission", "When the agent asks to run a command", "<p>Read it first: it should start with python or python3. Then allow it.</p>", "alert")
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
            "The agent asks what day it is first (a rule in the skill). Reply: \"Today is Monday. Answer in English.\"",
            "Statistics Homework 4 says \"Not stated\".",
            "There is a question for the teacher about it.",
            "The last line is [Skill used: deadline-planner]."]), "good") + "</div>")
    part_b = ex3[ex3.index("**Part B"):ex3.index("**Part C")]
    ideas = [v for k, v in elements(part_b) if k == "bullet"]
    add("Hour 3 | Exercise 3", "Part B: build your own skill", "Steps 11-12 in the worksheet.",
        '<div class="grid two">' + card("Your task", "Plan, build, test", ol([
            "Choose one job that repeats, with the same kind of input each time.",
            "Plan it (Step 11): name, description (what, when, when not), output format, 2 \"Yes\" requests, 1 \"No\" request.",
            "Install my-skill-template (copy and paste). In the file manager, **Rename** the new folder to your skill name.",
            "In SKILL.md (Notepad or TextEdit): write the same name in the name: line and replace every [square bracket]. Save.",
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
        f"Complete the web worksheet in class. Save it as {file_name} and upload it to iLearn by the end of class.",
        '<div class="grid one">' + card("Submit", "The completed worksheet", ul([f"**{k}:** {v}" for k, v in report])) + "</div>")
    add("Finish and verify", "How to know the work is complete", "Check your worksheet before you hand it in.",
        '<div class="grid one">' + card("Verify", "Success check", ul([bl["Success check"].strip()]), "good") + "</div>")

    return ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            f"<title>Session {NUM}: {d.esc(title)} - Lecture Notes</title>"
            f"{d.STYLE}<style>{CHAT_CSS}{EXTRA_CSS}</style></head><body>" + "".join(pages) + "</body></html>")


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
