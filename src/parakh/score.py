"""Marking rules and metrics. No GPU needed, so scores can be rebuilt from raw outputs at any time."""

import json
import re
import unicodedata

from rapidfuzz.distance import Levenshtein

DIGITS = {ord(c): str(i % 10) for i, c in enumerate("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩")}
LETTERS = str.maketrans({"ي": "ی", "ى": "ی", "ك": "ک", "ە": "ہ", "ه": "ہ", "ۃ": "ہ", "ة": "ہ", "أ": "ا", "إ": "ا"})


def norm(text: str) -> str:
    """Same text, different typing: digits, Arabic letter forms, diacritics, spaces, punctuation."""
    t = unicodedata.normalize("NFKC", str(text)).translate(DIGITS).translate(LETTERS).lower()
    t = "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn" or c in "\u0653\u0654")
    t = unicodedata.normalize("NFC", t).replace("\u00d7", "x").replace("\u2044", "/")
    t = re.sub(r"[\u200b-\u200f\u0640$\\{}]", "", t)
    return re.sub(r"[^\w./=^%-]+", "", t).strip(".")


def is_correct(answer: str, item: dict) -> int:
    """Our rule for `read` mode. Numbers must match exactly, words may be one letter in five off."""
    a = norm(answer)
    if not a:
        return 0
    for key in [item["key"], *item.get("accept", [])]:
        k = norm(key)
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


def parse(raw: str, n: int) -> dict[int, dict] | None:
    """Model text to {question: row}. None when it is not usable, and that counts as every item failed."""
    m = re.search(r"\{.*\}", raw or "", re.S)
    if not m:
        return None
    try:
        rows = json.loads(m.group(0))["items"]
        out = {int(r["q"]): r for r in rows}
    except (ValueError, KeyError, TypeError):
        return None
    return out if any(q in out for q in range(1, n + 1)) else None


def item_rows(record: dict, quiz: dict, truth: dict) -> list[dict]:
    """One row per question for one raw output."""
    parsed = parse(record["raw"], len(quiz["items"]))
    rows = []
    for item in quiz["items"]:
        t = truth[(record["page"], item["q"])]
        got = (parsed or {}).get(item["q"])
        answer = str(got.get("student_answer", "")) if got else ""
        if got is None:
            mark = None
        elif record["mode"] == "read":
            mark = is_correct(answer, item)
        else:
            mark = 1 if str(got.get("mark")) == "1" else 0
        rows.append({
            "model": record["model"], "page": record["page"], "quiz": record["quiz"],
            "variant": record["variant"], "mode": record["mode"], "q": item["q"],
            "truth_answer": t["answer"], "truth_mark": t["mark"],
            "answer": answer, "mark": mark, "ok": int(mark == t["mark"]),
            "cer": cer(answer, t["answer"]) if got else 1.0, "valid": int(got is not None),
        })
    return rows


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else None


def summarise(rows: list[dict]) -> dict:
    wrong = [r for r in rows if r["truth_mark"] == 0]
    right = [r for r in rows if r["truth_mark"] == 1]
    pages: dict = {}
    for r in rows:
        p = pages.setdefault((r["page"], r["variant"], r["mode"]), [0, 0])
        p[0] += r["mark"] or 0
        p[1] += r["truth_mark"]
    return {
        "items": len(rows),
        "correct_marks": sum(r["ok"] for r in rows),
        "mark_accuracy": mean(r["ok"] for r in rows),
        "wrong_answers_passed": mean(r["mark"] == 1 for r in wrong),
        "right_answers_failed": mean(r["mark"] != 1 for r in right),
        "total_mark_error": mean(abs(a - b) for a, b in pages.values()),
        "cer": mean(r["cer"] for r in rows),
        "valid": mean(r["valid"] for r in rows),
    }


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
