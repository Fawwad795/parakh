"""Marking rules and metrics. No GPU needed, so scores can be rebuilt from raw outputs at any time."""

import json
import re
import unicodedata

from rapidfuzz.distance import Levenshtein

from parakh.prompts import marks

DIGITS = {ord(c): str(i % 10) for i, c in enumerate("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩")}
LETTERS = str.maketrans({"ي": "ی", "ى": "ی", "ك": "ک", "ە": "ہ", "ه": "ہ", "ۃ": "ہ", "ة": "ہ", "أ": "ا", "إ": "ا"})


def norm(text: str, brackets: bool = False) -> str:
    """Same text, different typing: digits, Arabic letter forms, diacritics, spaces, punctuation.
    Brackets change the meaning of a sum, so the marking rule keeps them."""
    t = str(text)
    for read, latex in (("\x0crac", "\\frac"), ("\x09ext", "\\text"), ("\x09imes", "\\times"), ("\x0dight", "\\right")):
        t = t.replace(read, latex)  # LaTeX that JSON read as control characters
    t = re.sub(r"\\(text|mathrm|left|right)(?![a-z])", "", t.replace("\\times", "x"))
    t = unicodedata.normalize("NFKC", t).translate(DIGITS).translate(LETTERS).lower()
    t = "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn" or c in "\u0653\u0654")
    t = unicodedata.normalize("NFC", t).replace("\u00d7", "x").replace("\u2044", "/").replace("\u2212", "-")
    t = re.sub(r"\\[dt]?frac\{([^{}]*)\}\{([^{}]*)\}", r" \1/\2", t)  # LaTeX fractions
    t = re.sub(r"(?<=\d)\s+(?=\d+/\d)", "_", t.strip())  # 1 7/12 is not 17/12
    t = re.sub(r"[\u200b-\u200f\u0640$\\{}]", "", t)
    t = re.sub(r"[^\w./=^%+()-]+" if brackets else r"[^\w./=^%+-]+", "", t).strip(".")
    t = re.sub(r"(^|=)\+", r"\1", t)  # x = +8 is x = 8
    return re.sub(r"(?<=\d)(ء|/-$)", "", t)  # the Urdu year sign, and Rs 2040/-


def is_correct(answer: str, item: dict) -> int:
    """Our rule for `read` mode. Numbers must match exactly, words may be one letter in five off."""
    a = norm(answer, brackets=True)
    if not a:
        return 0
    for key in [item["key"], *item.get("accept", [])]:
        k = norm(key, brackets=True)
        if a == k:
            return 1
        if not re.search(r"\d", k) and not re.search(r"\d", a):
            if Levenshtein.normalized_similarity(a, k) >= 0.8:
                return 1
    return 0


def cer(answer: str, truth: str) -> float:
    a, t = norm(answer), norm(truth)
    if not t:
        return 0.0 if not a else 1.0
    return min(1.0, Levenshtein.distance(a, t) / len(t))


def _json(raw: str) -> dict | None:
    m = re.search(r"\{.*\}", raw or "", re.S)
    try:
        out = json.loads(m.group(0), strict=False) if m else None
    except ValueError:
        return None
    return out if isinstance(out, dict) else None


def parse(raw: str, quiz: dict) -> dict[int, dict] | None:
    """Model text to {question: answer}. None when it is not usable, and that counts as every question failed."""
    data = _json(raw) or {}
    out = {i["q"]: data[f"q{i['q']}"] for i in quiz["items"] if isinstance(data.get(f"q{i['q']}"), dict)}
    return out or None


def valid_mark(value, item: dict) -> int | None:
    """A whole mark from 0 to the maximum. Anything else is a failure."""
    return value if type(value) is int and 0 <= value <= marks(item) else None


def item_rows(record: dict, quiz: dict, truth: dict) -> list[dict]:
    """One row per question for one raw output. A missing mark costs the question's full marks."""
    parsed = parse(record["raw"], quiz) or {}
    rows = []
    for item in quiz["items"]:
        t = truth[(record["page"], item["q"])]
        got = parsed.get(item["q"])
        answer = str(got.get("student_answer", "")) if got else ""
        if got is None:
            mark = None
        elif record["mode"] == "direct":
            mark = valid_mark(got.get("mark"), item)
        elif item.get("long"):
            second = _json(record.get("long_raw", {}).get(str(item["q"]), "")) or {}
            mark = valid_mark(second.get("mark"), item)
        else:
            mark = is_correct(answer, item) * marks(item)
        # Working in maths can be written in many right ways, so it has no fair error rate.
        copied = not (item.get("long") and record["quiz"] == "math")
        a, b = norm(answer), norm(t["answer"])
        rows.append({
            "model": record["model"], "page": record["page"], "quiz": record["quiz"],
            "variant": record["variant"], "mode": record["mode"], "q": item["q"], "max": marks(item),
            "truth_answer": t["answer"], "truth_mark": t["mark"],
            "answer": answer, "mark": mark, "ok": int(mark == t["mark"]),
            "error": marks(item) if mark is None else abs(mark - t["mark"]),
            "edits": min(Levenshtein.distance(a, b), len(b)) if copied else 0, "chars": len(b) if copied else 0,
            "valid": int(mark is not None),
        })
    return rows


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else None


def summarise(rows: list[dict]) -> dict:
    """mark_error decides the winner: the gap to the human mark, added up over the questions of a page."""
    lost = [r for r in rows if r["truth_mark"] < r["max"]]
    given = [r for r in rows if r["mark"] is not None]
    pages: dict = {}
    for r in rows:
        p = pages.setdefault((r["page"], r["variant"], r["mode"]), {"error": 0, "total": 0})
        p["error"] += r["error"]
        p["total"] += (r["mark"] or 0) - r["truth_mark"]
    chars = sum(r["chars"] for r in rows)
    return {
        "items": len(rows),
        "mark_error": mean(p["error"] for p in pages.values()),
        "total_mark_error": mean(abs(p["total"]) for p in pages.values()),
        "correct_marks": sum(r["ok"] for r in rows),
        "mark_accuracy": mean(r["ok"] for r in rows),
        "marks_too_high": sum(max(0, r["mark"] - r["truth_mark"]) for r in given),
        "marks_too_low": sum(max(0, r["truth_mark"] - r["mark"]) for r in given),
        "wrong_answers_passed": mean(r["mark"] is not None and r["mark"] > r["truth_mark"] for r in lost),
        "cer": sum(r["edits"] for r in rows) / chars if chars else None,
        "valid": mean(r["valid"] for r in rows),
    }


def rank_key(entry: dict) -> tuple:
    """Lowest mark error in direct mode, then fewest wrong answers passed, then cheapest in direct mode."""
    d = entry["direct"]
    return d["mark_error"], d["wrong_answers_passed"] or 0, entry["usd_per_1000_pages"]


def triage(rows: list[dict]) -> dict:
    """Accept a mark only when both modes agree. Everything else goes to a teacher."""
    pairs: dict = {}
    for r in rows:
        pairs.setdefault((r["page"], r["variant"], r["q"]), {})[r["mode"]] = r
    both = [p for p in pairs.values() if len(p) == 2]
    agree = [p for p in both if p["direct"]["mark"] is not None and p["direct"]["mark"] == p["read"]["mark"]]
    return {
        "to_teacher": 1 - len(agree) / len(both) if both else None,
        "accuracy_when_agreed": mean(p["direct"]["ok"] for p in agree),
    }
