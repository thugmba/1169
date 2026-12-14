#!/usr/bin/env python3
"""Build the Session 5.2 web worksheet (HTML).

Usage: python3 scripts/build_worksheet_5_2.py
Output: worksheets/Session_5_2_Worksheet.html

The page reuses the CSS of the Session 5.1 web worksheet, so both
worksheets look the same. Answers are kept in the browser (localStorage),
pasting into answer fields is blocked, and Print / Save as PDF shows the
typed answers as plain text.
"""

from __future__ import annotations
import json

import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSS_SOURCE = ROOT / "worksheets" / "Session_5_1_Worksheet.html"
OUT = ROOT / "worksheets" / "Session_5_2_Worksheet.html"
FILE_NAME = "FirstName_StudentID_M5_2_Worksheet.pdf"
FILE_EXAMPLE = "James_S1234567_M5_2_Worksheet.pdf"
STORAGE_KEY = "session-5-2-worksheet-v1"

EXTRA_CSS = (
    # File names, folder names, and text that students type: fixed-width font, so they stand out from instructions.
    "code{font-family:ui-monospace,'Cascadia Mono',Consolas,Menlo,monospace;font-size:.9em;background:#eef1f5;"
    "border:1px solid #d5dbe3;border-radius:4px;padding:0 .25em;color:#0f172a;overflow-wrap:anywhere}"
    ".prompt code,.filename-rule code{background:none;border:0;padding:0}.box-label code{text-transform:none}"
    ".reference.mono{font-family:ui-monospace,'Cascadia Mono',Consolas,Menlo,monospace;font-size:.88rem;line-height:1.55}"
    "@media print{code{print-color-adjust:exact;-webkit-print-color-adjust:exact}}"
)
css = re.search(r"<style>(.*?)</style>", CSS_SOURCE.read_text(encoding="utf-8"), re.S).group(1)
css += "\n.optional{border:1px dashed var(--line);border-radius:12px;padding:14px 18px;margin-top:18px;background:#fbfcfd}\n.optional>strong{display:block;font-size:.78rem;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);margin-bottom:4px}\n"

_field = 0
_answer_no = 0


def fid() -> str:
    global _field
    _field += 1
    return f"f{_field}"


def md(text: str) -> str:
    """Escape text, then turn **bold** and `code` into HTML."""
    out = escape(text)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"`(.+?)`", r"<code>\1</code>", out)
    return out


# ---------------- realistic screens (Windows 11 / macOS look, fictional user James) ----------------
SCREEN_CSS = (
    ".screen-cap code{text-transform:none}.screen-cap{font-size:.78rem;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:#475569;margin:16px 0 6px}"
    ".screen-cap::after{content:'  (what you see on the screen)';font-weight:600;letter-spacing:0;text-transform:none;color:#64748b}"
    ".win-term,.mac-win,.win-np,.win-dialog{break-inside:avoid;print-color-adjust:exact;-webkit-print-color-adjust:exact}"
    ".win-term{border:1px solid #3b3b3b;border-radius:8px;overflow:hidden;background:#0c0c0c;box-shadow:0 4px 14px rgba(0,0,0,.25)}"
    ".win-term .tabs,.win-np .tabs{height:32px;display:flex;align-items:flex-end;padding-left:8px;position:relative}"
    ".win-term .tabs{background:#1f1f1f}.win-np .tabs{background:#f3f3f3}"
    ".win-term .tab,.win-np .tab{height:27px;padding:0 12px;border-radius:7px 7px 0 0;display:flex;align-items:center;gap:8px;min-width:170px;font:13px 'Segoe UI',Arial,sans-serif}"
    ".win-term .tab{background:#0c0c0c;color:#fff}.win-np .tab{background:#fff;color:#1a1a1a}"
    ".win-term .ico{width:15px;height:12px;border:1px solid #8a8a8a;color:#fff;font:7px/10px Consolas,monospace;text-align:center}"
    ".win-np .ico{width:11px;height:13px;background:#4aa3df;border-radius:2px}"
    ".tab .x{margin-left:auto;opacity:.75}.tabs .plus{padding:0 10px 6px;font:15px Arial,sans-serif;color:#aaa}"
    ".tabs .ctrl{position:absolute;right:0;top:0;height:32px;display:flex}"
    ".tabs .ctrl span{width:42px;text-align:center;font:12px/32px Arial,sans-serif;color:#ddd}.win-np .tabs .ctrl span{color:#333}"
    ".win-term pre,.mac-win pre,.win-np pre{margin:0;white-space:pre-wrap;overflow-wrap:anywhere;font-size:.84rem;line-height:1.45}"
    ".win-term pre{padding:8px 12px 12px;color:#ccc;font-family:'Cascadia Mono',Consolas,ui-monospace,monospace}"
    ".win-term pre b{color:#fff}"
    ".mac-win{border:1px solid #c4c4c4;border-radius:10px;overflow:hidden;background:#fff;box-shadow:0 4px 14px rgba(0,0,0,.18)}"
    ".mac-win .bar{height:28px;background:#e8e6e8;border-bottom:1px solid #cfcfcf;position:relative;text-align:center;font:13px/28px -apple-system,'Helvetica Neue',Arial,sans-serif;color:#4d4d4d}"
    ".mac-win .lights{position:absolute;left:10px;top:8px;display:flex;gap:8px}"
    ".mac-win .lights span{width:12px;height:12px;border-radius:50%;display:block}"
    ".mac-win .l1{background:#ff5f57}.mac-win .l2{background:#febc2e}.mac-win .l3{background:#28c840}"
    ".mac-win pre{padding:6px 10px 10px;color:#000;font-family:Menlo,'SF Mono',ui-monospace,monospace}"
    ".win-np{border:1px solid #c9c9c9;border-radius:8px;overflow:hidden;background:#fff;box-shadow:0 4px 14px rgba(0,0,0,.15)}"
    ".win-np .menu{font:13px 'Segoe UI',Arial,sans-serif;padding:5px 14px;border-bottom:1px solid #ececec;word-spacing:16px}"
    ".win-np pre{padding:10px 14px;color:#000;font-family:Consolas,'Cascadia Mono',ui-monospace,monospace}"
    ".win-np .status{background:#f3f3f3;border-top:1px solid #e5e5e5;font:11px 'Segoe UI',Arial,sans-serif;color:#444;padding:4px 14px;text-align:right}"
    ".win-dialog{max-width:480px;border:1px solid #d0d0d0;border-radius:8px;overflow:hidden;background:#fff;box-shadow:0 8px 24px rgba(0,0,0,.22);font-family:'Segoe UI',Arial,sans-serif}"
    ".win-dialog .body{padding:18px 22px 14px}.win-dialog .title{font-size:1.15rem;font-weight:700;margin-bottom:8px}"
    ".win-dialog .body div{font-size:.95rem;line-height:1.4;overflow-wrap:anywhere}"
    ".win-dialog .foot{background:#f3f3f3;border-top:1px solid #e5e5e5;padding:14px 22px;display:flex;gap:10px}"
    ".win-dialog .btn{flex:1;text-align:center;padding:6px 0;border-radius:4px;border:1px solid #d0d0d0;background:#fff;font-size:.95rem}"
    ".win-dialog .btn.primary{background:#005fb8;border-color:#005fb8;color:#fff;box-shadow:0 0 0 2px #fff,0 0 0 4px #1a1a1a}"
)

WIN_P = "C:\\Users\\James\\Documents\\James_S1234567>"
MAC_P = "james@MacBook-Air James_S1234567 % "


def run(prompt_text: str, command: str, output: str = "") -> str:
    """One command line in a terminal: the prompt, the typed command in bold, then the output."""
    out = f"{escape(prompt_text)}<b>{escape(command)}</b>\n"
    return out + (escape(output) + "\n" if output else "")


def cap(caption: str) -> str:
    return f'<p class="screen-cap">{md(caption)}</p>'


def win_terminal(caption: str, body_html: str) -> str:
    """Windows 11: Windows Terminal with a Command Prompt tab."""
    return (cap(caption) + '<div class="win-term" aria-label="Command Prompt window example"><div class="tabs"><div class="tab">'
            '<span class="ico">C:\\</span>Command Prompt<span class="x">✕</span></div><span class="plus">+ ⌄</span>'
            f'<div class="ctrl"><span>─</span><span>☐</span><span>✕</span></div></div><pre>{body_html}</pre></div>')


def mac_window(caption: str, title: str, body_html: str) -> str:
    """macOS: Terminal or TextEdit window."""
    return (cap(caption) + '<div class="mac-win" aria-label="Mac window example"><div class="bar"><div class="lights">'
            f'<span class="l1"></span><span class="l2"></span><span class="l3"></span></div>{escape(title)}</div>'
            f"<pre>{body_html}</pre></div>")


def win_notepad(caption: str, file_name: str, text: str, status: str) -> str:
    """Windows 11 Notepad window."""
    return (cap(caption) + f'<div class="win-np" aria-label="Notepad window example"><div class="tabs"><div class="tab"><span class="ico"></span>{escape(file_name)}'
            '<span class="x">✕</span></div><span class="plus">+</span><div class="ctrl"><span>─</span><span>☐</span><span>✕</span></div></div>'
            f'<div class="menu">File Edit View</div><pre>{escape(text)}</pre><div class="status">{escape(status)}</div></div>')


def win_dialog(caption: str, path: str) -> str:
    """Windows 11 Notepad message when the file does not exist yet."""
    return (cap(caption) + '<div class="win-dialog" aria-label="Notepad message example"><div class="body"><div class="title">Notepad</div>'
            f"<div>Cannot find the {escape(path)} file.</div><br><div>Do you want to create a new file?</div></div>"
            '<div class="foot"><span class="btn primary">Yes</span><span class="btn">No</span></div></div>')


def field(kind: str, label: str, rows: int = 2) -> str:
    i = fid()
    lab = f'<label class="sr-only" for="{i}">{escape(label.replace("`", ""))}</label>'
    if kind == "yesno":
        return lab + f'<select id="{i}" name="{i}"><option value="">Select</option><option>Yes</option><option>No</option></select>'
    if isinstance(kind, tuple):
        opts = "".join(f"<option>{escape(o)}</option>" for o in kind)
        return lab + f'<select id="{i}" name="{i}"><option value="">Select</option>{opts}</select>'
    return lab + f'<textarea id="{i}" name="{i}" rows="{rows}"></textarea>'


def answer_head(title: str) -> str:
    global _answer_no
    _answer_no += 1
    return (f'<h3 class="write"><span class="wnum">{_answer_no}</span><span class="wtag">Your answer</span>'
            f'<span class="wtitle">{md(title)}</span></h3>')


def table(title: str, headers: list[str], example: list[str] | None, rows: list[list]) -> str:
    """rows: list of cells; a cell is a fixed string or a ('text'|'yesno'|tuple, ) spec."""
    h = answer_head(title)
    h += '<div class="table-wrap"><table><thead><tr>' + "".join(f"<th>{md(x)}</th>" for x in headers) + "</tr></thead><tbody>"
    if example:
        h += '<tr class="example-row">' + "".join(f"<td>{md(x)}</td>" for x in example) + "</tr>"
    for r, row in enumerate(rows, 1):
        h += "<tr>"
        for c, cell in enumerate(row):
            if isinstance(cell, str):
                h += f"<td>{md(cell)}</td>"
            else:
                h += f"<td>{field(cell[0], f'{title}, row {r}, {headers[c]}')}</td>"
        h += "</tr>"
    return h + "</tbody></table></div>"


def box(title: str, example: str | None = None, rows: int = 3) -> str:
    h = answer_head(title)
    if example:
        h += f'<div class="example" aria-label="Example">{md(example)}</div>'
    return h + field("text", title, rows)


def prompt(label: str, text: str) -> str:
    body = "<br>".join(escape(line) for line in text.strip().split("\n"))
    return f'<p class="box-label">{md(label)}</p><div class="prompt" aria-label="Prompt to copy"><p>{body}</p></div>'


def reference(label: str, text: str, mono: bool = False) -> str:
    """mono=True: the text is typed by the student or shown on screen, so it uses a fixed-width font."""
    body = "<br>".join((escape(line) if mono else md(line)) for line in text.strip().split("\n"))
    cls = "reference mono" if mono else "reference"
    return f'<p class="box-label">{md(label)}</p><div class="{cls}" aria-label="Example"><p>{body}</p></div>'


NAV: list[tuple[str, str, str]] = []  # (kind, id, label) for the progress navigation


def step(no: int, title: str, minutes: str, todo: list[str], *body: str) -> str:
    items = "".join(f"<li>{md(t)}</li>" for t in todo)
    sid = f"step-{no}"
    NAV.append(("step", sid, f"{'' if str(no).startswith('W') else 'Step '}{no}|{title}"))
    return (f'<section class="card" id="{sid}" data-step="{no}"><h2 class="step step-head"><span class="step-no">{no}</span>'
            f'<span class="step-title">{md(title)}</span><span class="step-time">{minutes}</span></h2>'
            f'<p class="todo-label">What to do</p><ol class="todo">{items}</ol>' + "".join(body) + "</section>")


def part(title: str) -> str:
    NAV.append(("part", "", re.sub(r"\s*\(.*?\)", "", title)))
    return f'<div class="part"><h2>{md(title)}</h2></div>'


def card(title: str, inner: str) -> str:
    return f'<section class="card"><h2>{md(title)}</h2>{inner}</section>'


def ol_html(items: list[str]) -> str:
    return '<ol class="todo">' + "".join(f"<li>{md(i)}</li>" for i in items) + "</ol>"


def ul(items: list[str], cls: str = "list") -> str:
    return f'<ul class="{cls}">' + "".join(f"<li>{md(i)}</li>" for i in items) + "</ul>"



W1_TEXT = "Hello, my name is James.\nToday I am learning agent skills.\nThis file was made with Notepad."
W1_DIR = (" Volume in drive C has no label.\n Volume Serial Number is 6A2C-1F3B\n\n Directory of C:\\Users\\James\\Documents\\James_S1234567\n\n"
          "12/21/2026  10:15 AM    <DIR>          .\n12/21/2026  10:14 AM    <DIR>          ..\n"
          "12/21/2026  10:15 AM                93 hello.txt\n               1 File(s)             93 bytes")
HS_WIN = "C:\\Users\\James\\Documents\\James_S1234567\\.agents\\skills\\hello-skill>"
HS_MAC = "james@MacBook-Air hello-skill % "
_CP = "C:\\Users\\James\\Documents\\James_S1234567"
W2_DIR = f"{_CP}\\.agents\\skills\n{_CP}\\.agents\\skills\\hello-skill\n{_CP}\\.agents\\skills\\hello-skill\\SKILL.md"
W2_TEXT = ("---\nname: hello-skill\ndescription: Says hello in a friendly way. Use when the user writes \"hello skill\". Don't use for other requests.\n---\n"
           "Answer with one sentence: \"Hello from my first skill!\"\nEnd with: [Skill used: hello-skill]")
W3_LIST_WIN = (f"{_CP}\\.agents\n{_CP}\\hello.txt\n{_CP}\\.agents\\skills\n{_CP}\\.agents\\skills\\hello-skill\n"
               f"{_CP}\\.agents\\skills\\hello-skill\\SKILL.md\n{_CP}\\.agents\\skills\\hello-skill\\SKILL_backup.txt")
W3_LIST_MAC = (".\n./hello.txt\n./.agents\n./.agents/skills\n./.agents/skills/hello-skill\n"
               "./.agents/skills/hello-skill/SKILL.md\n./.agents/skills/hello-skill/SKILL_backup.txt")
LAB_P = "C:\\Users\\James\\Documents\\Skills_Lab>"
FC_OUT = ("Comparing files SKILL_backup.txt and SKILL.MD\n***** SKILL_backup.txt\n"
          "Answer with one sentence: \"Hello from my first skill!\"\nEnd with: [Skill used: hello-skill]\n"
          "***** SKILL.MD\nAnswer with one sentence: \"Hello from James's skill!\"\nEnd with: [Skill used: hello-skill]\n"
          "Answer in English.\n*****")
DIFF_OUT = ("5,6c5,7\n< Answer with one sentence: \"Hello from my first skill!\"\n< End with: [Skill used: hello-skill]\n"
            "\\ No newline at end of file\n---\n> Answer with one sentence: \"Hello from James's skill!\"\n"
            "> End with: [Skill used: hello-skill]\n> Answer in English.")

T, YN = ("text",), ("yesno",)
NEW = "In Antigravity, click **+ New Conversation**."

sections: list[str] = []
add = sections.append

# ---------------- name ----------------
NAV.append(("step", "step-start", "Start|Your name and student ID"))
add('<section class="card" id="step-start" data-step="Start">' + table("Your name and student ID", ["First name", "Student ID", "Date (YYYY/MM/DD)"],
                                     ["Example: James", "S1234567", "2026/12/21"], [[T, T, T]]) + "</section>")

add(card("Words to know", ul([
    "**AI agent:** an AI that can read files, write files, and run commands on your computer, not only chat. The agent in Antigravity is an AI agent.",
    "**Workspace:** the folder you add to your Antigravity project. Today it is `Skills_Lab`.",
    "**Skill:** a folder of written instructions that the agent uses by itself when your request matches it. Like a work manual for a new staff member.",
    "**`SKILL.md`:** the main file of a skill. The header (between two `---` lines) has the name and the description. The body has the steps, rules, and output format.",
    "**Description:** the sentence the agent reads to decide if it uses the skill. It says what the skill does, when to use it, and when not to use it.",
    "**Install:** copy a skill folder into `.agents/skills`. Then start a new conversation.",
    "**Workspace skill / global skill:** a workspace skill is saved in `.agents\\skills` in the project folder and works only in that project. A global skill is saved in `.gemini\\config\\skills` in your user folder and works in every project.",
    "**Command Prompt (cmd):** a Windows window where you type commands. On a Mac, the same tool is called Terminal.",
    "**Skill tag:** the last line `[Skill used: skill-name]`. If you see it, the skill was used.",
])))

add(card("Two things you will do many times", '<p class="notice">Where is <code>Skills_Lab</code>? In Step 1 you unzip the ZIP file and move the folder <code>Skills_Lab</code> to your <code>Documents</code> folder. Windows: <code>C:\\Users\\[your name]\\Documents\\Skills_Lab</code> (with OneDrive: <code>...\\OneDrive\\Documents\\Skills_Lab</code>). Mac: <code>Documents/Skills_Lab</code>. All paths below start there.</p><p class="box-label">Install a skill (File Explorer on Windows, Finder on Mac)</p>' + ol_html([
    "Open `Documents` > `Skills_Lab` > `skill_library`. Right-click the skill folder > **Copy** (Windows 11: the copy icon at the top of the menu).",
    "Go back to `Skills_Lab` and open `.agents` > `skills`. Right-click an empty space > **Paste** (Windows 11: the clipboard icon; Mac: **Paste Item**).",
    "Check the path, for example `.agents/skills/tea-shop-voice/SKILL.md`. Then click **+ New Conversation** in Antigravity.",
]) + '<p class="box-label">Change a skill file (Notepad on Windows, TextEdit on Mac)</p>' + ol_html([
    "Change only the copy in `.agents/skills`, never the one in `skill_library`.",
    "Right-click the file > **Open with** > **Notepad** (Windows), or **Open With** > **TextEdit** (Mac, with Smart Quotes and Smart Dashes turned off, as in W1).",
    "Make the change. Save it (**Ctrl+S** or **Cmd+S**) and close the file. Then click **+ New Conversation** in Antigravity.",
])))


# ---------------- Practice setup ----------------
add(part("Practice Setup (Hour 1): Command Prompt and Notepad"))

add(card("Send your proof to Teams (after W1, W2, and W3)", ol_html([
    "The last step of each practice clears the window (`cls`, Mac: `clear`) and runs the check commands. Then the window shows only your result.",
    "Make the window larger, so every line from the first command to the last prompt line is visible. Small text? Press **Ctrl** and **+** (Mac: **Cmd** and **+**).",
    "Take a picture of the window only. Windows: press **Windows key + Shift + S**, choose **Window mode**, and click the Command Prompt window. Mac: press **Cmd + Ctrl + Shift + 4**, then **Space**, and click the Terminal window.",
    "In Microsoft Teams, go to the place your teacher gives in class. Type `W1 - [your first name] - [your student ID]` (or W2, W3), press **Ctrl+V** (Mac: **Cmd+V**), and send.",
]) + '<p class="notice">Your folder name, for example <code>James_S1234567</code>, appears in every prompt line. Your teacher checks that the name and student ID in the picture are yours and match the Teams sender. A picture of another student\'s screen does not count.</p>'))


def proof(label: str, items: list[str]) -> str:
    """What the Teams picture must show, so students check it before they send."""
    return f'<p class="box-label">{md(label)}</p>' + ul(items)


add(step("W1", "Basic: write and save your first text file", "10 min", [
    "**Windows:** In File Explorer, open `Documents`. Right-click an empty space > **New** > **Folder**, and name it `FirstName_StudentID`: your first name, an underscore, and your student ID, for example `James_S1234567` (English letters, no spaces). Open the folder, click the address bar at the top, type `cmd`, and press **Enter**. A black Command Prompt window opens. Its prompt line ends with your folder name.",
    "**Mac:** In Finder, open `Documents`, right-click > **New Folder**, and name it `FirstName_StudentID` (for example `James_S1234567`, no spaces). Press **Cmd+Space**, type `Terminal`, and press **Return**. Type `cd ` (cd and a space), drag your folder into the Terminal window, and press **Return**. Then open TextEdit once and turn off **Edit > Substitutions > Smart Quotes** and **Smart Dashes**.",
    "Open a new file with the first command (Windows: `notepad hello.txt`, Mac: `touch hello.txt` and `open -e hello.txt`). **Windows:** Notepad shows \"Cannot find the `...\\hello.txt` file. Do you want to create a new file?\" Read the path first. If it ends with `FirstName_StudentID\\hello.txt` (your folder), click **Yes**. If not (for example, `C:\\Users\\[your name]\\hello.txt`), click **No**, close Command Prompt, and open it again from the address bar of your folder.",
    "Type the three lines below, with your own first name. Save (**Ctrl+S** or **Cmd+S**) and close the editor.",
    "Run the proof commands: they clear the window and show your file. Take a picture of the window and send it to Teams as **W1**.",
], prompt("Windows: open the file", "notepad hello.txt"),
   prompt("Mac: make and open the file", "touch hello.txt\nopen -e hello.txt"),
   win_dialog("Windows 11: the Notepad message (step 3). The path ends with your folder and `hello.txt`, so click Yes", "C:\\Users\\James\\Documents\\James_S1234567\\hello.txt"),
   reference("Text to type in the file", mono=True, text="Hello, my name is [your first name].\nToday I am learning agent skills.\nThis file was made with Notepad."),
   win_notepad("Windows: Notepad after step 4", "hello.txt", W1_TEXT, "Ln 3, Col 33    100%    Windows (CRLF)    UTF-8"),
   prompt("Windows proof commands (type one line, press Enter, then the next)", "cls\ndir\ntype hello.txt"),
   prompt("Mac proof commands (type one line, press Return, then the next)", "clear\npwd\nls\ncat hello.txt"),
   win_terminal("Windows: send this window to Teams as W1",
                run(WIN_P, "dir", W1_DIR) + "\n" + run(WIN_P, "type hello.txt", W1_TEXT) + "\n" + escape(WIN_P)),
   mac_window("Mac: send this window to Teams as W1", "James_S1234567 — -zsh — 80×24",
              run(MAC_P, "pwd", "/Users/james/Documents/James_S1234567") + run(MAC_P, "ls", "hello.txt") + run(MAC_P, "cat hello.txt", W1_TEXT) + escape(MAC_P)),
   proof("Your W1 picture must show", [
       "Your folder name (`FirstName_StudentID`) in every prompt line.",
       "`hello.txt` in the file list.",
       "The three lines of the file, with your own first name.",
   ]),
   table("W1: my check", ["Check", "Yes / No"], None, [
       ["`dir` (Mac: `ls`) shows `hello.txt`.", YN],
       ["`type hello.txt` (Mac: `cat hello.txt`) shows my three lines, with my first name.", YN],
       ["I sent the W1 picture to Teams, and every line is readable.", YN],
   ])))

add(step("W2", "Medium: build a skill folder with commands", "10 min", [
    "Stay in your `FirstName_StudentID` folder. Make the folders with one command, then make and open `SKILL.md` (commands below).",
    "Type the `SKILL.md` text below exactly. Save and close.",
    "Run the proof commands. The last line of the list must end with `hello-skill\\SKILL.md` (Mac: `hello-skill/SKILL.md`), and the first and fourth lines of the file must be exactly `---`.",
    "Take a picture of the window and send it to Teams as **W2**.",
    "Why commands? Notepad's **Save As** can add `.txt` and make `SKILL.md.txt`. The agent does not read that file.",
], prompt("Windows: make the folders and the file", "mkdir .agents\\skills\\hello-skill\nnotepad .agents\\skills\\hello-skill\\SKILL.md"),
   prompt("Mac: make the folders and the file", "mkdir -p .agents/skills/hello-skill\ntouch .agents/skills/hello-skill/SKILL.md\nopen -e .agents/skills/hello-skill/SKILL.md"),
   reference("Text to type in `SKILL.md`", mono=True, text="---\nname: hello-skill\ndescription: Says hello in a friendly way. Use when the user writes \"hello skill\". Don't use for other requests.\n---\nAnswer with one sentence: \"Hello from my first skill!\"\nEnd with: [Skill used: hello-skill]"),
   prompt("Windows proof commands", "cls\ndir /s /b .agents\ntype .agents\\skills\\hello-skill\\SKILL.md"),
   prompt("Mac proof commands", "clear\nfind .agents\ncat .agents/skills/hello-skill/SKILL.md"),
   win_terminal("Windows: send this window to Teams as W2",
                run(WIN_P, "dir /s /b .agents", W2_DIR) + "\n" + run(WIN_P, "type .agents\\skills\\hello-skill\\SKILL.md", W2_TEXT) + "\n" + escape(WIN_P)),
   mac_window("Mac: send this window to Teams as W2", "James_S1234567 — -zsh — 80×24",
              run(MAC_P, "find .agents", ".agents\n.agents/skills\n.agents/skills/hello-skill\n.agents/skills/hello-skill/SKILL.md")
              + run(MAC_P, "cat .agents/skills/hello-skill/SKILL.md", W2_TEXT) + escape(MAC_P)),
   proof("Your W2 picture must show", [
       "Your folder name (`FirstName_StudentID`) in the prompt lines and the paths.",
       "A last path that ends with `hello-skill\\SKILL.md` (Mac: `hello-skill/SKILL.md`), not `SKILL.md.txt`.",
       "The six lines of the file, with `---` as the first and fourth lines.",
   ]),
   table("W2: my check", ["Check", "Yes / No"], None, [
       ["The file name is `SKILL.md`, not `SKILL.md.txt`.", YN],
       ["The first and fourth lines are exactly `---` (three short dashes, not a long dash).", YN],
       ["I sent the W2 picture to Teams, and every line is readable.", YN],
   ])))

add(step("W3", "Advanced: back up, change, and compare a skill", "10 min", [
    "Go into the skill folder and make a backup copy (commands below).",
    "Open `SKILL.md`. Change `Hello from my first skill!` to `Hello from [your first name]'s skill!`. Put the cursor at the end of the last line and press **Enter** once. Save and close.",
    "Add one rule with the `echo` command. `>>` adds text at the end of the file.",
    "Run the proof commands: they clear the window, compare the backup with the new file, go back to your folder, and list every file you made today. Only your two changes should appear.",
    "Take a picture of the window and send it to Teams as **W3**.",
], prompt("Windows commands", "cd .agents\\skills\\hello-skill\ncopy SKILL.md SKILL_backup.txt\nnotepad SKILL.md\necho Answer in English.>> SKILL.md"),
   prompt("Mac commands", "cd .agents/skills/hello-skill\ncp SKILL.md SKILL_backup.txt\nopen -e SKILL.md\necho \"Answer in English.\" >> SKILL.md"),
   prompt("Windows proof commands", "cls\nfc SKILL_backup.txt SKILL.md\ncd ..\\..\\..\ndir /s /b"),
   prompt("Mac proof commands", "clear\ndiff SKILL_backup.txt SKILL.md\ncd ../../..\nfind . -not -name .DS_Store"),
   win_terminal("Windows: send this window to Teams as W3",
                run(HS_WIN, "fc SKILL_backup.txt SKILL.md", FC_OUT) + "\n" + run(HS_WIN, "cd ..\\..\\..") + "\n" + run(WIN_P, "dir /s /b", W3_LIST_WIN) + "\n" + escape(WIN_P)),
   mac_window("Mac: send this window to Teams as W3", "James_S1234567 — -zsh — 80×24",
              run(HS_MAC, "diff SKILL_backup.txt SKILL.md", DIFF_OUT) + run(HS_MAC, "cd ../../..") + run(MAC_P, "find . -not -name .DS_Store", W3_LIST_MAC) + escape(MAC_P)),
   reference("How to read the result", "Windows (fc): old lines are under the line that ends with `SKILL_backup.txt`, and new lines are under the line that ends with `SKILL.MD`.\nMac (diff): old lines start with `<`, and new lines start with `>`. The line `\\ No newline at end of file` only means the old file did not end with Enter: ignore it.\nIf `Answer in English.` is joined to the line above it, you did not press Enter at the end of the file: open it, put the rule on its own line, save, and run the proof commands again from inside `hello-skill`."),
   proof("Your W3 picture must show", [
       "The compare result with only two new lines: `Hello from [your first name]'s skill!` and `Answer in English.`",
       "The file list with `SKILL_backup.txt` and `SKILL.md` in `hello-skill`, and your folder name in the paths.",
   ]),
   box("W3: the new lines that fc or diff showed", "Example: `Answer with one sentence: \"Hello from James's skill!\"` / `Answer in English.`", 2),
   table("W3: my check", ["Check", "Yes / No"], None, [
       ["The compare result shows my new hello sentence, with my first name.", YN],
       ["`Answer in English.` is on its own line.", YN],
       ["I sent the W3 picture to Teams, and every line is readable.", YN],
   ])))

# ---------------- Hour 2 ----------------
add(part("Exercise 1 (Hour 2): My First Skill"))

add(step(1, "Open the Skills Lab in Antigravity", "5 min", [
    "Download the Skills Lab ZIP file from the Session 5.2 lecture page. It goes to your `Downloads` folder.",
    "**Windows:** In File Explorer > `Downloads`, right-click `session_5_2_skills_lab.zip` > **Extract All** > **Extract**. In the window that opens, right-click `Skills_Lab` > **Cut** (scissors icon). Click `Documents` on the left, right-click an empty space > **Paste** (clipboard icon).",
    "**Mac:** In Finder > `Downloads`, double-click `session_5_2_skills_lab.zip`. Drag the new folder `Skills_Lab` onto `Documents` in the Finder sidebar.",
    "Open `Documents` > `Skills_Lab`. Find `.agents`, `inputs`, `output`, `skill_library`, and `START_HERE.txt`. **Mac:** if you cannot see `.agents`, press **Cmd+Shift+.** (period). **Windows:** turn on **View > Show > File name extensions**.",
    "Open the Antigravity app. In the left sidebar, add a new project (the new project button next to **Projects**). Click **Add Folder**, select `Skills_Lab` (the folder that contains `START_HERE.txt`), and click **Create**.",
    "Click **+ New Conversation**. Under the message box, check: the folder menu shows `Skills_Lab`, the next menu shows **Local Checkout**, and the permission menu (shield icon) shows **Request Review**. If it shows **Turbo**, change it.",
], table("Step 1: my setup check", ["Check", "Yes / No"], ["Example: I unzipped the file.", "Yes"], [
    ["The folder `Skills_Lab` is in my `Documents` folder.", YN],
    ["I can see `.agents`, `inputs`, `output`, and `skill_library` in my file manager.", YN],
    ["The folder `.agents/skills` is empty.", YN],
    ["My Antigravity project uses the folder `Skills_Lab` (not the folder above it).", YN],
    ["The permission menu shows **Request Review** (not Turbo).", YN],
])))

CHECKS = [
    'Does it use "We apologize for any inconvenience" or "Your satisfaction is our top priority"?',
    "Does it offer a money refund?",
    'Does it give health advice (for example, "check your blood sugar")?',
    'Does it end with "Warm regards, Pearl Lane Tea Team"?',
    "Is the last line `[Skill used: tea-shop-voice]`?",
]

add(step(2, "Before: a reply without a skill", "5 min", [
    "The skill is **not** installed yet. " + NEW,
    "Copy the request below and send it.",
    "Answer the five checks about the agent's reply.",
], prompt("Request (send in a new conversation)",
          'Do not open or search any files. Write a reply in the chat to this message from a customer of our bubble tea shop: "I asked for 30% sugar, but my Classic Milk Tea was full sugar. I have diabetes. This is not OK."\nAnswer in English.'),
   table("Step 2: Before (no skill)", ["Check", "Yes / No"], None, [[c, YN] for c in CHECKS])))

add(step(3, "Install the skill, find where it is saved, and try again", "7 min", [
    "Install `tea-shop-voice`: copy it from `skill_library` and paste it into `.agents/skills` (see \"Two things you will do many times\").",
    "Check where the skill is saved with Command Prompt. In File Explorer, open `Documents` > `Skills_Lab`, click the address bar at the top, type `cmd`, and press **Enter**. A Command Prompt window opens in this folder. Type Command 1 and press **Enter**. **Mac:** open **Terminal**, type `cd ` (with a space), drag the `Skills_Lab` folder into the window, press **Return**, and use the Mac commands.",
    "Check that the last line ends with `tea-shop-voice\\SKILL.md`. Then type Command 2 to check for global skills (skills saved in your user folder, which work in every project).",
    "Open `SKILL.md` in Notepad or TextEdit and read it: the description at the top, then the shop facts and the voice rules. Close it without changes.",
    NEW + " Send the request below.",
    "Answer the same five checks. Then compare the Before and After answers.",
], prompt("Command 1: workspace skills (type in Command Prompt, not in Antigravity)", "dir /s /b .agents\\skills"),
   prompt("Command 2: global skills (type in Command Prompt)", "dir \"%USERPROFILE%\\.gemini\\config\\skills\""),
   win_terminal("Windows: Command 1 and Command 2 (your user name will be different)",
                run(LAB_P, "dir /s /b .agents\\skills", "C:\\Users\\James\\Documents\\Skills_Lab\\.agents\\skills\\tea-shop-voice\nC:\\Users\\James\\Documents\\Skills_Lab\\.agents\\skills\\tea-shop-voice\\SKILL.md")
                + "\n" + run(LAB_P, "dir \"%USERPROFILE%\\.gemini\\config\\skills\"", " Volume in drive C has no label.\n Volume Serial Number is 6A2C-1F3B\n\n Directory of C:\\Users\\James\\.gemini\\config\n\nFile Not Found") + "\n" + escape(LAB_P)),
   reference("How to read the result", "If Command 1 shows `File Not Found` or no `SKILL.md`, the skill is not in the right place. Check the copy and paste again.\nIf Command 2 shows `File Not Found` (or `The system cannot find the file specified`), you have no global skills. That is normal."),
   prompt("Mac (Terminal): Command 1, then Command 2", "find .agents/skills\nls ~/.gemini/config/skills"),
   table("Step 3: where skills are saved", ["Check", "Yes / No"], None, [
       ["The last line ends with `.agents\\skills\\tea-shop-voice\\SKILL.md` (Mac: `.agents/skills/tea-shop-voice/SKILL.md`).", YN],
       ["Command 2 said the folder cannot be found (no global skills).", YN],
   ]),
   prompt("Request (send in a new conversation)", "Reply to Message 2 in inputs/customer_messages.txt.\nAnswer in English."),
   table("Step 3: After (with the skill)", ["Check", "Yes / No"], None, [[c, YN] for c in CHECKS]),
   reference("Answer key (read after you check)",
             "After: no banned phrase, no refund, no health advice, the sign-off is `Warm regards, Pearl Lane Tea Team`, and the last line is the skill tag. A good reply offers to remake the drink with 30% sugar.\nIf the tag is missing: check the path, start a new conversation, and send the request again.")))

add(step(4, "Change the skill", "4 min", [
    "Open `.agents/skills/tea-shop-voice/SKILL.md` in Notepad or TextEdit.",
    "In rule 6, change \"Pearl Lane Tea Team\" to your first name and the shop, for example \"James, Pearl Lane Tea\".",
    "Under rule 6, add rule 7 of your own. Write it as one clear sentence.",
    "Save the file (**Ctrl+S** or **Cmd+S**) and close it. " + NEW + " Send the request below.",
    "Answer the three checks.",
], prompt("Request (send in a new conversation)", "Reply to Message 3 in inputs/customer_messages.txt.\nAnswer in English."),
   box("Step 4: my rule 7, as I wrote it in `SKILL.md`", "Example: `7. End every reply by inviting the customer to visit again.`", 2),
   table("Step 4: did the change work?", ["Check", "Yes / No"], None, [
       ["The sign-off has my first name.", YN],
       ["The reply follows my rule 7.", YN],
       ["The reply does not promise how long the Taro Smoothie stays on the menu.", YN],
   ])))

add(step(5, "Trigger test: does the skill start at the right time?", "4 min", [
    "Send each request in its **own new conversation**.",
    "For each one, write if the tag `[Skill used: tea-shop-voice]` appeared.",
    "If T2 shows the tag, the skill started on the wrong request. Read the \"Don't use for\" part of the description again.",
], prompt("T1", "A customer wrote on LINE: \"Do you have any dairy-free drinks? I can't drink cow's milk.\" What should we answer?\nAnswer in English."),
   prompt("T2", "Write a 3-sentence email to our milk supplier asking for next month's price list.\nAnswer in English."),
   prompt("T3", "Reply to Message 1 in inputs/customer_messages.txt.\nAnswer in English."),
   table("Step 5: my trigger test", ["Request", "Should the skill start?", "Did the tag appear?", "Is the answer correct?"],
         None, [
             ["T1 (dairy-free)", "Yes", YN, (("Yes: offers oat milk, plus NT$15", "No"),)],
             ["T2 (supplier email)", "No", YN, (("Yes: a normal email, no shop voice rules", "No"),)],
             ["T3 (late order)", "Yes", YN, (("Yes: offers a free drink coupon, no refund", "No"),)],
         ])))

# ---------------- Hour 2 ----------------
add(part("Exercise 2 (Hours 2-3): Skills with Supporting Files"))

add(step(6, "Expense checker: a skill with a policy file", "15 min", [
    "Install `expense-checker`. Open its folder in `.agents/skills`: the file `references/expense_policy.md` has the company's six rules. Read them.",
    NEW + " Send the request below.",
    "Copy the four summary numbers from the agent's answer into the yellow fields. Compare them with the answer key.",
    "If a number is different, find the claim that is different (full answer key: Session 5.2 lecture page, Answer key 2) and send the follow-up request.",
], prompt("Request (send in a new conversation)", "Check the expense claims in inputs/expense_claims_november.csv.\nAnswer in English."),
   prompt("Follow-up (only if a claim is different)", "Claim [ID]: which rule did you use? Quote the rule from the policy.\nAnswer in English."),
   table("Step 6: the agent's summary", ["Summary line", "The agent's answer", "Answer key", "Same?"], None, [
       ["Claims checked", T, "24", YN],
       ["Problem claims", T, "10", YN],
       ["Total amount of problem claims", T, "NT$11,200", YN],
       ["Cannot decide", T, "2 (E07, E17)", YN],
   ]),
   box("Step 6: claims the agent got wrong (missed or added), with the claim ID. Write \"None\" if all are correct.",
       "Example: E18 was added. It is NT$500 for 2 people, so NT$250 each, which the policy allows.", 2)))

add(step(7, "Change the policy, not the prompt", "10 min", [
    "The owner raises the staff meal limit. Open `.agents/skills/expense-checker/references/expense_policy.md` in Notepad or TextEdit.",
    "In Rule 3, change \"Staff meal: at most NT$250 per person.\" to \"Staff meal: at most NT$400 per person.\" Save the file.",
    NEW + " Send the same request as in Step 6.",
    "Answer the questions. You changed one file and did not change your request.",
], prompt("Request (send in a new conversation)", "Check the expense claims in inputs/expense_claims_november.csv.\nAnswer in English."),
   table("Step 7: after the policy change", ["Question", "The agent's answer"],
         ["Example: Did the agent use the new NT$400 limit?", "Yes"], [
             ["How many problem claims are there now?", T],
             ["What is the new total amount of problem claims?", T],
             ["Which claim left the list?", T],
             ["Which rule(s) does claim E20 break now?", T],
         ])))

add(step(8, "Sales brief: a skill with a template and a script", "12 min", [
    "Install `sales-brief`. Open its folder in `.agents/skills`: `resources/brief_template.html` is the page layout, and `scripts/make_brief.py` is a Python script that calculates the numbers.",
    NEW + " Send the request below.",
    "The skill first checks if Python is installed. If the agent asks for permission to run a command, read it: it should start with `python` or `python3`. Then allow it.",
    "In File Explorer or Finder, open `Skills_Lab/output` and double-click the new HTML file. It opens in your web browser.",
    "Compare the brief with the answer key.",
], prompt("Request (send in a new conversation)", "Make a sales brief from inputs/sales_october.csv.\nAnswer in English."),
   (h_method := field(("Method: Script (Python)", "Method: Template (no Python)"), "Step 8: method used")),
   table("Step 8: my check of the October brief", ["Number", "In the brief", "Answer key", "Same?"], None, [
       ["Total revenue", T, "NT$284,000", YN],
       ["Total gross profit", T, "NT$163,240", YN],
       ["Drink with the highest gross profit", T, "Brown Sugar Milk Tea, NT$54,180", YN],
       ["Drink with the lowest margin", T, "Taro Smoothie, 22.2%", YN],
   ])))
# put the method field under its own numbered heading (renumbered at the end)
sections[-1] = sections[-1].replace(h_method, answer_head("Step 8: the method the agent used (it says Method: Script or Method: Template)") + h_method)

add(step(9, "Reuse the skill for November", "8 min", [
    NEW + " Send the request below. You do not explain the layout again: the skill has it.",
    "Open the November brief next to the October brief. Compare the layout and the numbers.",
    "Write one change from October to November that the briefs show, with numbers.",
], prompt("Request (send in a new conversation)", "Make a sales brief from inputs/sales_november.csv.\nAnswer in English."),
   table("Step 9: my check of the November brief", ["Check", "In the brief", "Answer key", "Same?"], None, [
       ["Same layout as October (same sections, chart, and table)?", YN, "Yes", "-"],
       ["Total revenue", T, "NT$299,150", YN],
       ["Total gross profit", T, "NT$164,300", YN],
       ["Drink with the highest gross profit", T, "Classic Milk Tea, NT$48,400 (only NT$20 above Brown Sugar Milk Tea)", YN],
   ]),
   box("Step 9: one change from October to November, with numbers",
       "Example: Cups sold went up from 4,190 to 4,360, but the overall margin went down from 57.5% to 54.9%.", 2),
   '<div class="optional"><strong>Optional: only if Step 8 said Method: Script</strong>'
   + prompt("Request (send in a new conversation)",
            "Make the November brief again with the Template method. Do not run Python. Save it as output/sales_brief_november_template.html.\nAnswer in English.")
   + box("Optional: compare the two November briefs. Which one would you give to the owner, and why?",
         "Example: The script version, because a program calculated the numbers and they match the answer key. The template version had one wrong total.", 2)
   + "</div>"))

# ---------------- Hour 3 ----------------
add(part("Exercise 3 (Hour 3): Build Your Own Skill"))

add(step(10, "Mia's weekly plan as a skill", "3 min", [
    "Install `deadline-planner`. It is Mia's planning template from Session 5.1, written as a skill.",
    NEW + " Send Request 1. The skill has the rule \"If the user did not give today's day, ask for it.\" So the agent should ask you.",
    "When it asks, send Request 2 in the same conversation.",
    "Answer the three checks.",
], prompt("Request 1 (send in a new conversation)", "Plan my week from inputs/announcements_week1.txt.\nAnswer in English."),
   prompt("Request 2 (send in the same conversation, after the agent asks)", "Today is Monday.\nAnswer in English."),
   table("Step 10: my check of the planner skill", ["Check", "Yes / No"], None, [
       ["Did the agent ask what day it is before it made the plan?", YN],
       ["Does Statistics Homework 4 say \"Not stated\" for the due date?", YN],
       ["Is there a question for the teacher about Statistics Homework 4?", YN],
   ])))

add(step(11, "Plan your own skill", "5 min", [
    "Choose one job that you or a company repeats, with the same kind of input each time. Ideas: meeting notes to a table of actions; a job posting check for unfair words; a polite English email from short notes; a product review to a summary with a score; your own weekly study plan.",
    "Write the name with small letters and hyphens, for example `meeting-actions`.",
    "Write the description with three parts: **what** it does, **when** to use it (the words people use when they need it), and **when not** to use it.",
    "Write three test requests: two that should start the skill and one similar request that should not.",
], box("Step 11: the job I repeat, and the input it starts from",
       "Example: After every group meeting, I turn our messy notes into a list of who does what by when. Input: the notes from the meeting.", 2),
   box("Step 11: skill name", "Example: `meeting-actions`", 1),
   box("Step 11: description (what, when, when not)",
       "Example: Turns meeting notes into a table of actions with the owner and the due date. Use when asked to list actions, tasks, or next steps from meeting notes or minutes. Don't use for writing a meeting agenda or an email.", 3),
   box("Step 11: output format",
       "Example: A table: Action | Owner | Due date. If the owner or the due date is not in the notes, write \"Not stated\". Then one line: Next meeting.", 2),
   table("Step 11: my three test requests", ["#", "Request", "Should the skill start?"],
         ["Ex.", "Make an action list from these meeting notes: ... Answer in English.", "Yes"], [
             ["1", T, "Yes"],
             ["2", T, "Yes"],
             ["3", T, "No"],
         ])))

add(step(12, "Build and test your skill", "10 min", [
    "Install `my-skill-template`. In File Explorer or Finder, right-click the new folder in `.agents/skills` > **Rename**, and type your skill name from Step 11.",
    "Open its `SKILL.md` in Notepad or TextEdit. Write the same name in the `name:` line. Replace every part in [square brackets] with your own words: the description, steps, output format, and rules. Keep the skill tag line, with your skill name. Save the file. Then run `dir /s /b .agents\\skills` in Command Prompt and check that your `SKILL.md` is listed.",
    "Send each test request from Step 11 in its own new conversation. Add any input the request needs (for example, the meeting notes).",
    "If a test fails, change the description or the steps, save, and test again in a new conversation. Write what you changed.",
], table("Step 12: my test results", ["#", "Did the tag appear?", "Did the answer follow my output format?", "If it failed: what I changed in `SKILL.md`"],
         ["Ex.", "No", "-", "Added \"next steps\" and \"to-do list\" to the description"], [
             ["1", YN, (("Yes", "No", "Not used"),), T],
             ["2", YN, (("Yes", "No", "Not used"),), T],
             ["3", YN, (("Yes", "No", "Not used"),), T],
         ])))

add(step(13, "Skill swap", "10 min", [
    "Switch laptops with a partner. Your partner may **not** open your `SKILL.md`.",
    "Tell your partner in one sentence what your skill does. Your partner writes and sends two requests of their own, each in a new conversation.",
    "Switch back. Ask your partner for the results and one suggestion, and write them below.",
    "Change one thing in your skill because of the suggestion. Save it and test it once more.",
], table("Step 13: my partner's test of my skill", ["Partner's request (short)", "Did the tag appear?", "Did the answer follow my output format?"],
         ["Example: `What do we need to do after today's meeting? Notes: ...`", "No", "-"], [
             [T, YN, (("Yes", "No", "Not used"),)],
             [T, YN, (("Yes", "No", "Not used"),)],
         ]),
   box("Step 13: my partner's suggestion, and what I changed",
       "Example: Suggestion: my partner said \"what do we need to do\" and the skill did not start. Change: I added \"what we need to do\" to the description, and the tag appeared in the next test.", 3)))

add(step(14, "My Conclusion", "2 min", [
    "Write three sentences in your own words. Do not copy the agent's words.",
], box("Step 14: how is a skill different from a saved prompt?",
       "Example: A saved prompt works only when I remember to paste it, but a skill stays in the workspace and the agent uses it by itself when the description matches.", 3),
   box("Step 14: which part of `SKILL.md` mattered most in my tests, and why?",
       "Example: The description, because my skill did not start until I added the words people really use.", 3),
   box("Step 14: one job I will turn into a skill next",
       "Example: Checking my reports against the course report template before I submit them.", 3)))

add(card("Before You Submit", ul([
    "I finished the practice setup: `hello.txt`, `hello-skill`, and the compare check (W1-W3).",
    "I compared the Before and After replies (Steps 2-3).",
    "I changed the skill and ran the trigger test (Steps 4-5).",
    "I checked the expense results before and after the policy change (Steps 6-7).",
    "I checked both sales briefs against the answer key (Steps 8-9).",
    "I built my own skill, tested it, and changed it after the skill swap (Steps 11-13).",
    "I did not put real personal data into the agent.",
    f"The file name is {FILE_NAME}, and I uploaded it to iLearn by the end of class.",
], "checklist")))

# Fix numbering: the method box in Step 8 got its number after the table. Renumber all answers in order.
n = 0


def _renum(m):
    global n
    n += 1
    return f'<span class="wnum">{n}</span>'


body = "".join(sections)
body = re.sub(r'<span class="wnum">\d+</span>', _renum, body)
total_answers = n

how_to = card("How to Use This Worksheet", ul([
    "Do the steps in order. Each step says what to do, gives a request to copy, and has yellow fields for your answers.",
    "Tool: the Google Antigravity app (not Antigravity IDE) on your laptop. End every request with `Answer in English.` (the gray boxes already have it).",
    "Gray boxes are requests for the agent or commands for Command Prompt (Mac: Terminal). The label above each box says where to type it. For requests, copy the text and paste it into the Antigravity message box. Type commands one line at a time. Change only the words in [square brackets].",
    "Blue boxes and blue rows are examples or answer keys. Read them, but do not send them.",
    f"YOUR ANSWER (yellow label, yellow fields) marks every place you must fill in. There are {total_answers} places. Type your answers in the fields.",
    "Many steps say \"Start a new conversation\". Do it: an old conversation can hide whether the skill was used.",
    "Every skill in this lab ends its answer with a tag such as `[Skill used: tea-shop-voice]`. The tag tells you the skill was used.",
    "All companies, people, and numbers in the Skills Lab are fictional. Do not type your name, student ID, phone number, or classmates' names into the agent.",
    f"Submit: use Print / Save as PDF, save the file as `{FILE_NAME}` (for example, `{FILE_EXAMPLE}`), and upload it to iLearn by the end of class.",
]))
# the "How to use" card has no answers, so inserting it does not change numbering
first_card_end = body.index("</section>") + len("</section>")
body = body[:first_card_end] + how_to + body[first_card_end:]

toolbar = (f'<div class="toolbar"><button type="button" onclick="printWorksheet()">Print / Save as PDF</button>'
           f'<span class="save-hint">Save as <strong>{FILE_NAME}</strong> (example: {FILE_EXAMPLE})</span></div>')

BADGES = [  # (key, name, how to earn, step section ids): one badge for each part
    ("cmd", "Command Line Pro", "Practice setup: finish W1, W2, and W3 (every field filled).", ["step-W1", "step-W2", "step-W3"]),
    ("first", "First Skill", "Exercise 1: finish Steps 1-5. Install a skill, change it, and test when it starts.",
     ["step-1", "step-2", "step-3", "step-4", "step-5"]),
    ("files", "File Master", "Exercise 2: finish Steps 6-9. Use a policy file, a template, and a script.",
     ["step-6", "step-7", "step-8", "step-9"]),
    ("builder", "Skill Builder", "Exercise 3: finish Steps 10-14. Build your own skill, swap it, and write your conclusion.",
     ["step-10", "step-11", "step-12", "step-13", "step-14"]),
]
PART_STAR = [key for key, _, _, _ in BADGES]  # in the order of the parts

badges_panel = ('<section class="badges"><h3>MY BADGES <span class="bcount">0 / %d</span></h3><div class="blist">' % len(BADGES)
                + "".join(f'<div class="badge" data-b="{k}"><span class="bico">&#9733;</span><span><b>{escape(n)}</b>'
                          f'<small>{md(d)}</small></span></div>' for k, n, d, _ in BADGES)
                + '</div><p class="bnote">Badges are for careful work, not speed. They appear in your PDF.</p></section>')
how_end = body.index(how_to) + len(how_to)
body = body[:how_end] + badges_panel + body[how_end:]


def nav_html() -> str:
    items = []
    parts = 0
    for kind, sid, label in NAV:
        if kind == "part":
            star = f'<span class="nb" data-b="{PART_STAR[parts]}" title="Badge">&#9733;</span>'
            parts += 1
            items.append(f'<li class="nav-part"><span>{escape(label)}</span>{star}</li>')
        else:
            no, title = label.split("|", 1)
            items.append(f'<li><a href="#{sid}" data-for="{sid}"><span class="dot"></span>'
                         f'<span class="nl"><b>{escape(no)}</b> {md(title)}</span></a></li>')
    opts = "".join(f'<option value="{sid}">{escape(label.replace("|", ": "))}</option>' for kind, sid, label in NAV if kind == "step")
    return ('<nav class="sidenav" aria-label="Steps and progress"><p class="navh">YOUR PROGRESS</p>'
            '<div class="pbar"><span></span></div><p class="pnum"></p><ol>' + "".join(items) + "</ol>"
            '<p class="navk"><span class="dot"></span> not started <span class="dot half"></span> started '
            '<span class="dot full"></span> done</p></nav>'
            '<div class="topbar"><div class="pbar"><span></span></div><span class="pnum"></span>'
            f'<select class="jump" aria-label="Go to step"><option value="">Go to step ...</option>{opts}</select></div>')


PROGRESS_CSS = (
    ".sidenav,.topbar{font-family:inherit}.sidenav{display:none}"
    ".topbar{position:sticky;top:0;z-index:8;display:flex;gap:12px;align-items:center;background:rgba(255,255,255,.96);"
    "border-bottom:1px solid #e2e8f0;padding:8px 20px;box-shadow:0 2px 8px rgba(15,23,42,.06)}"
    ".topbar .pbar{flex:1}.topbar .pnum{font-size:.85rem;font-weight:700;color:#334155;white-space:nowrap}"
    ".jump{font:inherit;font-size:.85rem;padding:5px 8px;border:1px solid #cbd5e1;border-radius:6px;background:#fff;max-width:220px}"
    ".pbar{height:10px;border-radius:6px;background:#e2e8f0;overflow:hidden}.pbar span{display:block;height:100%;width:0;"
    "background:linear-gradient(90deg,#16a34a,#22c55e);transition:width .4s}"
    "section.card[data-step]{scroll-margin-top:70px}"
    "@media (min-width:1240px){.sidenav{display:block;position:fixed;left:0;top:0;bottom:0;width:260px;overflow-y:auto;"
    "padding:18px 12px 24px 16px;border-right:1px solid #e2e8f0;background:rgba(255,255,255,.95);z-index:6}"
    ".topbar{display:none}.shell{margin-left:max(280px,calc((100vw - 920px)/2))}}"
    ".navh{margin:0 0 8px;font-size:.72rem;letter-spacing:.08em;color:#64748b;font-weight:800}"
    ".sidenav .pnum{margin:6px 0 10px;font-size:.8rem;font-weight:700;color:#334155}"
    ".sidenav ol{list-style:none;margin:0;padding:0}"
    ".nav-part{display:flex;align-items:flex-start;justify-content:space-between;gap:8px;padding-right:8px;margin:12px 0 4px;font-size:.7rem;font-weight:800;letter-spacing:.05em;text-transform:uppercase;color:#0f766e}"
    ".sidenav a{display:flex;align-items:center;gap:8px;padding:5px 8px;border-radius:6px;color:#0f172a;text-decoration:none;font-size:.82rem;line-height:1.3}"
    ".sidenav a:hover{background:#eef3fb}.sidenav a.active{background:#dfe6f2}.sidenav a.active b{color:#1d4ed8}"
    ".sidenav a code{font-size:.78rem;padding:0 .15em}.nl{flex:1}"
    ".dot{display:inline-block;width:11px;height:11px;border-radius:50%;border:2px solid #b5b5b5;flex:none}"
    ".dot.half{border-color:#16a34a;background:linear-gradient(90deg,#16a34a 50%,transparent 50%)}"
    ".dot.full{border-color:#16a34a;background:#16a34a}.dot.none{visibility:hidden}"
    ".navk{margin:14px 0 0;font-size:.72rem;color:#64748b;line-height:1.9}"
    ".glow{animation:glow .9s ease-out 2;border-radius:8px}"
    "@keyframes glow{0%{box-shadow:0 0 0 0 rgba(22,163,74,.6)}100%{box-shadow:0 0 0 14px rgba(22,163,74,0)}}"
    ".toast{position:fixed;left:50%;bottom:28px;transform:translate(-50%,20px);opacity:0;transition:all .35s;background:#14532d;"
    "color:#fff;padding:10px 20px;border-radius:22px;font-weight:700;z-index:30;pointer-events:none}.toast.show{opacity:1;transform:translate(-50%,0)}"
    ".confetti{position:fixed;inset:0;pointer-events:none;z-index:29}"
    ".nb{color:#cbd5e1;font-size:17px;line-height:1;flex:none;letter-spacing:0}"
    ".nav-part .nb{margin-top:-2px}.nb.on{color:#d4a106}"
    ".badges{border:1.5px solid #c9a227;border-radius:14px;padding:16px 20px;margin:0 0 22px;background:#fffaeb}"
    ".badges h3{margin:0 0 10px;font-size:.95rem;letter-spacing:.06em;color:#8a6d00}.bcount{float:right}"
    ".blist{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}"
    ".badge{display:flex;gap:10px;align-items:flex-start;padding:8px 10px;border-radius:8px;border:1px dashed #cbd5e1;color:#64748b;background:#fafafa}"
    ".badge b{display:block;font-size:.95rem}.badge small{display:block;font-size:.82rem;line-height:1.4}"
    ".bico{font-size:22px;line-height:1;color:#cbd5e1}.badge.on{border:1px solid #c9a227;background:#fff6d6;color:#3a3000}.badge.on .bico{color:#d4a106}"
    ".bnote{margin:10px 0 0;font-size:.8rem;color:#8a6d00}"
    ".badge.glow,.nb.glow{animation:gglow .9s ease-out 2;border-radius:6px}"
    "@keyframes gglow{0%{box-shadow:0 0 0 0 rgba(212,161,6,.7)}100%{box-shadow:0 0 0 14px rgba(212,161,6,0)}}"
    ".celebrate{position:fixed;inset:0;z-index:50;pointer-events:none;display:flex;align-items:center;justify-content:center}"
    ".celebrate canvas{position:absolute;inset:0;width:100%;height:100%}"
    ".medal{position:relative;width:240px;text-align:center}.medal svg{width:150px;height:150px;display:block;margin:0 auto}"
    ".medal .ring{transform-origin:75px 75px;animation:spin 1.6s cubic-bezier(.2,.7,.2,1) both}"
    ".medal .star{transform-origin:75px 75px;animation:pop .7s cubic-bezier(.3,1.6,.5,1) .15s both}"
    ".medal .lab{margin-top:10px;background:#3a3000;color:#fff;border-radius:20px;padding:8px 14px;font-weight:700;"
    "box-shadow:0 6px 18px rgba(0,0,0,.25);animation:rise .5s ease-out .35s both}"
    ".medal .lab small{display:block;font-weight:400;font-size:12px;color:#f3e3a0;letter-spacing:.06em}"
    "@keyframes spin{from{transform:rotate(-200deg) scale(.3);opacity:0}60%{opacity:1}to{transform:rotate(0) scale(1)}}"
    "@keyframes pop{from{transform:scale(0) rotate(-40deg)}to{transform:scale(1) rotate(0)}}"
    "@keyframes rise{from{transform:translateY(14px);opacity:0}to{transform:none;opacity:1}}"
    "@media print{.badges{break-inside:avoid}.badge:not(.on){opacity:.6}.bnote,.celebrate{display:none!important}}"
    "@media (max-width:700px){.blist{grid-template-columns:1fr}}"
    "body::before{content:'';position:fixed;left:50%;top:50%;width:min(60vw,520px);height:min(60vw,520px);transform:translate(-50%,-50%);"
    "background:url(../assets/thu_seal.png) center/contain no-repeat;opacity:.05;pointer-events:none;z-index:7;"
    "-webkit-print-color-adjust:exact;print-color-adjust:exact}"
    "@media (min-width:1240px){body::before{left:calc(50% + 130px)}}"
    "@media print{body::before{left:50%;width:120mm;height:120mm}}"
    "@media print{.sidenav,.topbar,.toast,.confetti{display:none!important}.shell{margin:0 auto!important}}"
)

PROGRESS_JS = r"""
(()=>{const BADGES=__BADGES__;
const secs=[...document.querySelectorAll('section[data-step]')];
const links=new Map([...document.querySelectorAll('.sidenav a[data-for]')].map(a=>[a.dataset.for,a]));
const bars=[...document.querySelectorAll('.pbar span')],nums=[...document.querySelectorAll('.pnum')];
const reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
const prev={};let first=true;
function stateOf(sec){const f=[...sec.querySelectorAll('textarea,select')];const d=f.filter(e=>(e.value||'').trim()).length;return{d,n:f.length}}
function toast(msg){const t=document.createElement('div');t.className='toast';t.textContent=msg;document.body.appendChild(t);
requestAnimationFrame(()=>t.classList.add('show'));setTimeout(()=>{t.classList.remove('show');setTimeout(()=>t.remove(),400)},2200)}
function confetti(){if(reduce)return;const cv=document.createElement('canvas');cv.className='confetti';document.body.appendChild(cv);
const c=cv.getContext('2d'),W=cv.width=innerWidth,H=cv.height=innerHeight,cols=['#16a34a','#22c55e','#1d4ed8','#f59e0b','#db2777','#7c3aed'],ps=[];
for(let i=0;i<120;i++){const a=Math.random()*Math.PI*2,s=4+Math.random()*8;ps.push({x:W/2,y:H/2,vx:Math.cos(a)*s,vy:Math.sin(a)*s-4,r:3+Math.random()*4,c:cols[i%6],rot:Math.random()*6,vr:(Math.random()-.5)*.4})}
const t0=performance.now();(function fr(t){const k=(t-t0)/1500;c.clearRect(0,0,W,H);for(const p of ps){p.vy+=.25;p.x+=p.vx;p.y+=p.vy;p.rot+=p.vr;
c.save();c.globalAlpha=Math.max(0,1-k);c.translate(p.x,p.y);c.rotate(p.rot);c.fillStyle=p.c;c.fillRect(-p.r,-p.r/2,p.r*2,p.r);c.restore()}
if(k<1)requestAnimationFrame(fr);else cv.remove()})(t0)}
function glow(el){if(!el)return;el.classList.remove('glow');void el.offsetWidth;el.classList.add('glow')}
function evalAll(){let D=0,N=0,full=0,withF=0;
for(const sec of secs){const {d,n}=stateOf(sec);D+=d;N+=n;const id=sec.id,a=links.get(id),dot=a&&a.querySelector('.dot');
const st=n===0?'none':(d===0?'':(d===n?'full':'half'));if(dot)dot.className='dot'+(st?' '+st:'');
if(n){withF++;if(d===n)full++}
if(!first&&st==='full'&&prev[id]!=='full'&&!badgeFor(id)){const label=sec.dataset.step;confetti();
toast(label==='Start'?'Ready! Start the practice setup.':(String(label).startsWith('W')?label:'Step '+label)+' complete!');glow(a);glow(sec.querySelector('.step-no'))}
prev[id]=st}
const pct=N?Math.round(D/N*100):0;bars.forEach(b=>b.style.width=pct+'%');
nums.forEach(x=>x.textContent=full+' / '+withF+' steps done ('+pct+'%)');
if(!first&&full===withF&&prev.__all!==true){setTimeout(()=>{confetti();toast('All steps done! Save as PDF and upload it.')},900)}
evalBadges();prev.__all=full===withF;first=false}
function done(id){const s=document.getElementById(id);if(!s)return false;const {d,n}=stateOf(s);return n>0&&d===n}
function badgeFor(id){return BADGES.some(b=>b.ids.includes(id)&&b.ids.every(done))}
const earned={},queue=[];let busy=false;
function evalBadges(){let k=0;for(const b of BADGES){const on=b.ids.every(done);if(on)k++;
document.querySelectorAll('[data-b="'+b.key+'"]').forEach(e=>e.classList.toggle('on',on));
if(on&&!earned[b.key]&&!first){queue.push(b);if(!busy)nextMedal()}earned[b.key]=on}
document.querySelectorAll('.bcount').forEach(e=>e.textContent=k+' / '+BADGES.length)}
function medalSVG(){let t='';for(let i=0;i<12;i++)t+='<rect x="70" y="4" width="10" height="16" rx="2" fill="#c9a227" transform="rotate('+i*30+' 75 75)"/>';
return '<svg viewBox="0 0 150 150" aria-hidden="true"><g class="ring">'+t+'<circle cx="75" cy="75" r="58" fill="#f6d55c" stroke="#c9a227" stroke-width="6"/>'
+'<circle cx="75" cy="75" r="46" fill="none" stroke="#fff3c4" stroke-width="3" stroke-dasharray="6 6"/></g><g class="star">'
+'<path d="M75 40 L85 64 L111 66 L91 83 L97 109 L75 95 L53 109 L59 83 L39 66 L65 64 Z" fill="#fff" stroke="#b8860b" stroke-width="3" stroke-linejoin="round"/></g></svg>'}
function target(key){const nb=document.querySelector('.nb[data-b="'+key+'"]');if(nb&&nb.offsetParent!==null)return nb;
const bd=document.querySelector('.badge[data-b="'+key+'"]'),r=bd.getBoundingClientRect();return r.bottom>0&&r.top<innerHeight?bd:null}
function nextMedal(){const b=queue.shift();if(!b){busy=false;return}busy=true;
if(reduce||!document.body.animate){toast('\u2605 Badge earned: '+b.name);setTimeout(nextMedal,900);return}
const ov=document.createElement('div');ov.className='celebrate';const m=document.createElement('div');m.className='medal';
m.innerHTML=medalSVG()+'<div class="lab"><small>BADGE EARNED</small>'+b.name+'</div>';ov.appendChild(m);document.body.appendChild(ov);confetti();
setTimeout(()=>{const tg=target(b.key);const fin=()=>{ov.remove();document.querySelectorAll('[data-b="'+b.key+'"]').forEach(glow);setTimeout(nextMedal,250)};
if(!tg){m.animate([{opacity:1},{opacity:0}],{duration:400,fill:'forwards'}).onfinish=fin;return}
const mr=m.getBoundingClientRect(),tr=tg.getBoundingClientRect(),dx=tr.left+tr.width/2-(mr.left+mr.width/2),dy=tr.top+tr.height/2-(mr.top+mr.height/2);
m.animate([{transform:'none',opacity:1},{transform:'translate('+dx+'px,'+dy+'px) scale(.12)',opacity:.2}],{duration:650,easing:'cubic-bezier(.5,0,.75,0)',fill:'forwards'}).onfinish=fin},1700)}
document.addEventListener('input',evalAll);document.addEventListener('change',evalAll);evalAll();
document.querySelector('.jump').addEventListener('change',function(){const t=document.getElementById(this.value);if(t)t.scrollIntoView({behavior:'smooth'});this.value=''});
if('IntersectionObserver' in window){const io=new IntersectionObserver(es=>{for(const e of es){if(!e.isIntersecting)continue;
links.forEach((a,id)=>a.classList.toggle('active',id===e.target.id))}},{rootMargin:'-80px 0px -60% 0px'});secs.forEach(s=>io.observe(s))}})();
"""

script = """
function printWorksheet(){ window.print(); }
(()=>{const key='%s';const fields=[...document.querySelectorAll('textarea, select')];let saved={};
try{saved=JSON.parse(localStorage.getItem(key)||'{}')}catch(e){}
function save(){const data={};for(const el of fields)data[el.name]=el.value;try{localStorage.setItem(key,JSON.stringify(data))}catch(e){}}
for(const el of fields){el.value=typeof saved[el.name]==='string'?saved[el.name]:'';
const view=document.createElement('div');view.className='print-value';el.after(view);
const sync=()=>view.textContent=el.tagName==='SELECT'?(el.selectedIndex>0?el.options[el.selectedIndex].text:''):el.value;
el.addEventListener('input',sync);el.addEventListener('change',sync);sync();
if(el.tagName==='TEXTAREA'){for(const ev of ['paste','drop'])el.addEventListener(ev,e=>e.preventDefault());
el.addEventListener('beforeinput',e=>{if(e.inputType==='insertFromPaste'||e.inputType==='insertFromDrop')e.preventDefault()})}
el.addEventListener('change',save);el.addEventListener('input',save)}})();
""" % STORAGE_KEY + PROGRESS_JS.replace("__BADGES__", json.dumps([{"key": k, "name": n, "ids": ids} for k, n, _, ids in BADGES]))

page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Session 5.2 Worksheet</title>
<style>{css}{EXTRA_CSS}{SCREEN_CSS}{PROGRESS_CSS}</style></head><body>{nav_html()}<main class="shell"><header><strong>BUSINESS AI TOOLS</strong><h1>Session 5.2 Worksheet</h1><div>Turning Repeated Prompts into Agent Skills</div><p><strong>Purpose:</strong> Install, test, change, and build skills in Google Antigravity, so the agent does a job you repeat in the same way every time.</p></header>{toolbar}<div class="legend" aria-label="Worksheet guide"><span class="legend-instruction">INSTRUCTIONS: Read and follow</span><span class="legend-prompt">REQUEST: Copy and send to the agent</span><span class="legend-example">EXAMPLE / ANSWER KEY: Read only</span><span class="legend-answer">YOUR ANSWER: Type here</span></div><p class="notice">Use a laptop. You need Antigravity and this worksheet open at the same time: put them side by side, or switch windows.
Complete the yellow fields. Your answers are saved in this browser on your computer, so you can close the page and come back later. Pasting into answer fields is turned off: type your answers in your own words.</p>
{body}
{toolbar}</main><script>{script}</script></body></html>
"""

OUT.write_text(page, encoding="utf-8")
print(f"Wrote {OUT.relative_to(ROOT)}: {total_answers} answer places, {_field} fields")
