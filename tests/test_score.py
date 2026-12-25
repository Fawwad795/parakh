import json
from pathlib import Path

import yaml

from parakh.report import load_truth
from parakh.score import cer, is_correct, item_rows, norm, parse, summarise, triage

ROOT = Path(__file__).parents[1]
QUIZ = yaml.safe_load((ROOT / "tests/sample_quizzes.yaml").read_text(encoding="utf-8"))
TRUTH = load_truth(ROOT / "tests/sample_truth.csv")


def rec(page, mode, raw):
    return {"model": "m", "page": page, "quiz": page.split("_")[0], "variant": "original", "mode": mode, "raw": raw}


def test_digits_and_letter_forms_match():
    assert norm("۱۹۴۷") == norm("1947") == norm("١٩٤٧")
    assert norm("ہاكي") == norm("ہاکی")
    assert norm("7 / 8") == "7/8"


def test_rule_accepts_and_rejects():
    m = {i["q"]: i for i in QUIZ["math"]["items"]}
    u = {i["q"]: i for i in QUIZ["urdu"]["items"]}
    assert is_correct("63 cm²", m[7]) and is_correct("63", m[7]) and not is_correct("32 cm", m[7])
    assert is_correct("x=5", m[8]) and not is_correct("x = 8", m[8]) and not is_correct("", m[8])
    assert is_correct("250", m[10]) and is_correct("Rs. 250", m[10]) and not is_correct("300", m[10])
    assert not is_correct("8.5", m[9]) and not is_correct("1.0", m[9])
    assert is_correct("14 اگست 1947", u[1]) and is_correct("کےٹو", u[7]) and is_correct("K2", u[7])
    assert is_correct("محمد علی جناح", u[4]) and not is_correct("لیاقت علی خان", u[4])
    assert not is_correct("1957", u[9])


def test_truth_file_agrees_with_the_rule():
    for (page, q), t in TRUTH.items():
        item = next(i for i in QUIZ[page.split("_")[0]]["items"] if i["q"] == q)
        assert is_correct(t["answer"], item) == t["mark"], (page, q)


def test_bad_json_counts_as_failure():
    assert parse("no json", 10) is None
    rows = item_rows(rec("math_1", "direct", '{"items": [{"q": 1'), QUIZ["math"], TRUTH)
    assert len(rows) == 10 and summarise(rows)["mark_accuracy"] == 0


def test_model_that_passes_everything_is_caught():
    raw = json.dumps({"items": [{"q": i["q"], "student_answer": i["key"], "mark": 1} for i in QUIZ["math"]["items"]]})
    s = summarise(item_rows(rec("math_1", "direct", raw), QUIZ["math"], TRUTH))
    assert s["mark_accuracy"] == 0.7 and s["wrong_answers_passed"] == 1 and s["total_mark_error"] == 3


def test_triage_and_cer():
    direct = json.dumps({"items": [{"q": q, "student_answer": TRUTH[("math_1", q)]["answer"], "mark": 1} for q in range(1, 11)]})
    read = json.dumps({"items": [{"q": q, "student_answer": TRUTH[("math_1", q)]["answer"]} for q in range(1, 11)]})
    t = triage([r for mode, raw in (("direct", direct), ("read", read))
                for r in item_rows(rec("math_1", mode, raw), QUIZ["math"], TRUTH)])
    assert round(t["to_teacher"], 2) == 0.3 and t["accuracy_when_agreed"] == 1
    assert cer("", "abc") == 1 and cer("abc", "abc") == 0 and cer("", "") == 0
