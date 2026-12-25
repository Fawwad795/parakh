"""Build quizzes/math.pdf and quizzes/urdu.pdf from configs/quizzes.yaml.

Needs Chrome or Edge, because a browser joins Nastaliq letters correctly, and two installed
fonts: Calibri and Noto Nastaliq Urdu.  Run: python quizzes/build.py
"""

import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import yaml

HERE = Path(__file__).parent
BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "google-chrome", "chromium",
]

NASTALIQ = next((f for d in (os.environ.get("LOCALAPPDATA", "") + "/Microsoft/Windows/Fonts", "C:/Windows/Fonts")
                 for f in Path(d).glob("NotoNastaliqUrdu*.ttf")), None)

# Calibri has its own Arabic letters in Naskh style, so Nastaliq must come first for the Urdu range.
CSS = """
@font-face { font-family: Nastaliq; src: url('NASTALIQ'); font-weight: 400 700; unicode-range: U+0600-06FF; }
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
body { margin: 0; font: 12pt/1.3 Nastaliq, Calibri; color: #000; }
.page { width: 210mm; height: 296.5mm; padding: 9mm 12mm 6mm; display: flex; flex-direction: column; }
header { display: grid; grid-template-columns: 25mm 1fr 25mm; align-items: center; text-align: center; direction: ltr; }
header img { width: 25mm; }
.uni { font-size: 11.5pt; }
.school { font-size: 14pt; font-weight: bold; }
.title { font-size: 15pt; font-weight: bold; margin-top: .5mm; }
.boxes { display: grid; grid-template-columns: 1.5fr 1.5fr 1fr 1.2fr 1.3fr; border: 1px solid #000; margin: 2mm 0 2.5mm; }
.boxes div { height: 13mm; padding: .5mm 1.5mm; font-size: 9.5pt; border-inline-end: 1px solid #000; }
.boxes div:last-child { border: 0; position: relative; }
.total { position: absolute; right: 3mm; bottom: 1mm; direction: ltr; font-size: 15pt; line-height: 1.2; }
.short { display: grid; grid-template-columns: 1fr 1fr; gap: 2mm; }
.q { border: 1px solid #555; padding: 1.5mm 2.5mm; display: flex; flex-direction: column; }
.wide { grid-column: 1 / -1; }
.text { display: flex; gap: 2mm; }
.text .body { flex: 1; }
.n { font-weight: bold; }
.m { font-weight: bold; white-space: nowrap; }
.pt { font-weight: bold; }
.space { flex: 1; }
.answer { width: 62mm; align-self: flex-end; border-bottom: 1px solid #000; font-weight: bold; }
.long { flex: 1; margin-top: 2mm; }
.frac { display: inline-block; vertical-align: middle; text-align: center; line-height: 1.05; }
.frac span { display: block; padding: 0 .8mm; }
.frac span + span { border-top: 1px solid #000; }
.math .short .q { height: 43mm; }
.math .short .wide { height: 37mm; }
.urdu .short { grid-template-columns: 1fr; gap: 1.5mm; }
.urdu .title { line-height: 1.7; font-size: 14pt; margin-top: 2.5mm; }
.urdu .boxes div { line-height: 1.9; height: 16mm; padding-top: 1.8mm; }
.urdu .text { line-height: 2; }
.urdu .short .q { height: 24.5mm; padding-top: 2.2mm; }
.urdu .long { padding-top: 2.2mm; }
.rule { flex: 1; border-bottom: 1px solid #999; }
.rule:last-child { border: 0; }
"""

LABELS = {
    "math": ["Name", "Registration No.", "Section", "Date", "Marks obtained"],
    "urdu": ["نام", "رجسٹریشن نمبر", "سیکشن", "تاریخ", "حاصل کردہ نمبر"],
}


def question(name: str, item: dict, wide: bool) -> str:
    text = re.sub(r"\{(\d+)/(\d+)\}", r'<span class="frac"><span>\1</span><span>\2</span></span>',
                  item.get("print", item["question"]))
    is_long = item.get("long")
    if name == "urdu":
        space = '<div class="rule"></div>' * (7 if is_long else 1)
    else:
        space = '<div class="space"></div>' + ("" if is_long else '<div class="answer">Answer:</div>')
    kind = "q long" if is_long else "q wide" if wide else "q"
    return (f'<div class="{kind}"><div class="text"><span class="n">{item["q"]}.</span>'
            f'<span class="body">{text}</span><span class="m">[{item["marks"]}]</span></div>{space}</div>')


def html(name: str, quiz: dict) -> str:
    items, lab = quiz["items"], LABELS[name]
    for i in items:
        assert sum(s["marks"] for s in i["scheme"]) == i["marks"], f"{name} question {i['q']}: scheme does not add up"
    short = [i for i in items if not i.get("long")]
    cells = "".join(question(name, i, n == len(short) - 1) for n, i in enumerate(short))
    longs = "".join(question(name, i, True) for i in items if i.get("long"))
    total = sum(i["marks"] for i in items)
    lang, way = ("ur", "rtl") if name == "urdu" else ("en", "ltr")
    return f"""<!doctype html><html lang="{lang}" dir="{way}"><meta charset="utf-8"><title>{quiz["title"]}</title>
<style>{CSS.replace("NASTALIQ", NASTALIQ.as_uri())}</style><div class="page {name}">
<header><img src="{(HERE / "seecs-logo.png").as_uri()}"><div>
<div class="uni">National University of Sciences and Technology (NUST)</div>
<div class="school">School of Electrical Engineering and Computer Science</div>
<div class="title" dir="{way}"><bdi>{quiz["code"]}</bdi> - {quiz.get("print_title", quiz["title"])}</div>
</div><div></div></header>
<div class="boxes">{"".join(f"<div>{x}</div>" for x in lab[:-1])}<div>{lab[-1]}<span class="total">/ {total}</span></div></div>
<div class="short">{cells}</div>{longs}</div></html>"""


def main():
    browser = next((b for b in BROWSERS if os.path.exists(b) or shutil.which(b)), None)
    if not browser:
        raise SystemExit("Chrome or Edge is needed to build the PDFs")
    if not NASTALIQ:
        raise SystemExit("Install the Noto Nastaliq Urdu font first")
    quizzes = yaml.safe_load((HERE.parent / "configs/quizzes.yaml").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        jobs = []
        for name, quiz in quizzes.items():
            page, pdf = Path(tmp) / f"{name}.html", HERE / f"{name}.pdf"
            page.write_text(html(name, quiz), encoding="utf-8")
            pdf.unlink(missing_ok=True)
            jobs.append((pdf, subprocess.Popen([
                browser, "--headless=new", "--disable-gpu", "--no-first-run", "--no-pdf-header-footer",
                f"--user-data-dir={Path(tmp) / name}", f"--print-to-pdf={pdf}", page.as_uri(),
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)))
        for pdf, job in jobs:
            try:
                job.wait(timeout=45)
            except subprocess.TimeoutExpired:
                job.kill()
            print(pdf.name, "built" if pdf.exists() else "FAILED")
            if not pdf.exists():
                raise SystemExit(1)


if __name__ == "__main__":
    main()
