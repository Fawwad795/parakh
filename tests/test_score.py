import json
from pathlib import Path

import pytest
import yaml

from parakh.prompts import long_prompt, prompt, schema
from parakh.report import load_truth
from parakh.score import cer, is_correct, item_rows, norm, parse, rank_key, summarise, triage

ROOT = Path(__file__).parents[1]
QUIZ = yaml.safe_load((ROOT / "tests/sample_quizzes.yaml").read_text(encoding="utf-8"))
TRUTH = load_truth(ROOT / "tests/sample_truth.csv")
REAL = yaml.safe_load((ROOT / "configs/quizzes.yaml").read_text(encoding="utf-8"))  # short questions and a long one
MARKS = load_truth(ROOT / "data/truth.csv")


def rec(page, mode, raw):
    return {"model": "m", "page": page, "quiz": page.split("_")[0], "variant": "original", "mode": mode, "raw": raw}


def output(page, marks=None, **change):
    """A model output that copies the page perfectly, with the human marks unless told otherwise."""
    quiz, out = REAL[page.split("_")[0]], {}
    for i in quiz["items"]:
        t = MARKS[(page, i["q"])]
        out[f"q{i['q']}"] = {"student_answer": t["answer"], "mark": (marks or {}).get(i["q"], t["mark"])}
    out.update(change)
    return json.dumps(out)


def score(page, raw, mode="direct", **extra):
    return summarise(item_rows({**rec(page, mode, raw), **extra}, REAL[page.split("_")[0]], MARKS))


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


def test_latex_and_mixed_numbers():
    assert norm(r"$\frac{19}{12}$") == norm("19/12") == norm(json.loads(r'"\frac{19}{12}"'))
    assert norm("1 7/12") != norm("17/12")
    q = {i["q"]: i for i in REAL["math"]["items"]}
    assert is_correct("1 7/12", q[1]) and not is_correct("17/12", q[1])
    assert is_correct("(x \u2212 7)(x + 2)", q[3]) and not is_correct("(x + 7)(x - 2)", q[3])


@pytest.mark.parametrize("quiz, q, answer, right", [
    ("math", 4, r"\text{Rs. }2040", 1), ("math", 4, "\text{Rs. }2040", 1), ("math", 4, "Rs 2040/-", 1),
    ("math", 5, r"15 \text{ cm}", 1), ("math", 2, "x = +8", 1), ("math", 2, "x = -8", 0),
    ("math", 3, r"\left(x-7\right)\left(x+2\right)", 1), ("math", 3, "(x-7)x+2", 0), ("math", 3, "x-7(x+2)", 0),
    ("urdu", 2, "۱۹۴۰ء", 1), ("urdu", 2, "۲۳ مارچ ۱۹۴۰", 1), ("urdu", 2, "۱۹۴۷ء", 0),
])
def test_ways_of_typing_an_answer(quiz, q, answer, right):
    assert is_correct(answer, REAL[quiz]["items"][q - 1]) == right


def test_direct_prompt_shows_every_accepted_answer():
    for quiz in REAL.values():
        text = prompt("direct", quiz)
        assert all(a in text for i in quiz["items"] for a in [i["key"], *i.get("accept", [])])


def test_real_quizzes_and_marks():
    for name, quiz in REAL.items():
        assert sum(i["marks"] for i in quiz["items"]) == 10
        for i in quiz["items"]:
            t = MARKS[(f"{name}_1", i["q"])]
            assert 0 <= t["mark"] <= i["marks"]
            assert sum(s["marks"] for s in i["scheme"]) == i["marks"]
            if not i.get("long"):
                assert is_correct(t["answer"], i) == t["mark"], (name, i["q"])


def test_read_mode_never_shows_the_key():
    for quiz in REAL.values():
        text = prompt("read", quiz)
        assert all(s["for"] not in text for i in quiz["items"] for s in i["scheme"])
        assert "Answer key" not in text and "Answer key" in prompt("direct", quiz)
        assert "mark" not in schema("read", quiz)["properties"]["q1"]["properties"]
        assert schema("direct", quiz)["properties"]["q6"]["properties"]["mark"]["enum"] == [0, 1, 2, 3, 4, 5]
        assert "Marking scheme" in long_prompt(quiz["items"][5], "...")


def test_perfect_grader():
    for page in ("math_1", "urdu_1"):
        s = score(page, output(page))
        assert s["mark_error"] == 0 and s["mark_accuracy"] == 1 and s["valid"] == 1 and s["wrong_answers_passed"] == 0


@pytest.mark.parametrize("given, error, high, low", [(5, 1, 1, 0), (2, 2, 0, 2), (0, 4, 0, 4)])
def test_full_part_and_zero_marks_on_the_long_question(given, error, high, low):
    s = score("math_1", output("math_1", {6: given}))
    assert (s["mark_error"], s["marks_too_high"], s["marks_too_low"]) == (error, high, low)


def test_too_high_and_too_low_do_not_cancel():
    s = score("math_1", output("math_1", {1: 0, 3: 1}))
    assert s["total_mark_error"] == 0 and s["mark_error"] == 2


@pytest.mark.parametrize("bad", [6, -1, "4", 3.5, True, None])
def test_impossible_marks_are_failures(bad):
    s = score("math_1", output("math_1", q6={"student_answer": "x", "mark": bad}))
    assert s["mark_error"] == 5 and s["valid"] == 5 / 6


@pytest.mark.parametrize("raw", ["", "no json", '{"q1": {"student_answer": "19/12", "mark"', "[]", "{}"])
def test_broken_output_costs_full_marks(raw):
    assert parse(raw, REAL["math"]) is None
    s = score("math_1", raw)
    assert s["mark_error"] == 10 and s["valid"] == 0 and s["mark_accuracy"] == 0


def test_model_that_passes_everything_is_caught():
    s = score("urdu_1", output("urdu_1", {i["q"]: i["marks"] for i in REAL["urdu"]["items"]}))
    assert s["mark_error"] == 4 and s["wrong_answers_passed"] == 1


def test_read_mode_uses_rules_and_then_the_second_step():
    s = score("urdu_1", output("urdu_1"), "read", long_raw={"6": '{"reason": "two problems", "mark": 3}'})
    assert s["mark_error"] == 0 and s["cer"] == 0
    s = score("urdu_1", output("urdu_1"), "read")  # no second step
    assert s["mark_error"] == 5 and s["valid"] == 5 / 6


def test_repaired_answer_shows_up():
    """A model that writes the right year for the student is wrong in read mode too."""
    raw = output("urdu_1", q2={"student_answer": "1940"})
    s = score("urdu_1", raw, "read", long_raw={"6": '{"mark": 3}'})
    assert s["mark_error"] == 1 and s["wrong_answers_passed"] == 1 / 3


def test_triage_and_cer():
    page, long_raw = "math_1", {"6": '{"mark": 5}'}
    rows = item_rows(rec(page, "direct", output(page, {3: 1})), REAL["math"], MARKS)
    rows += item_rows({**rec(page, "read", output(page)), "long_raw": long_raw}, REAL["math"], MARKS)
    t = triage(rows)
    assert round(t["to_teacher"], 2) == 0.33 and t["accuracy_when_agreed"] == 1
    assert cer("", "abc") == 1 and cer("abc", "abc") == 0 and cer("", "") == 0


def test_winner_order():
    def e(error, passed, usd):
        return {"direct": {"mark_error": error, "wrong_answers_passed": passed}, "usd_per_1000_pages": usd}
    best, safer, cheaper, dear = e(1, 1, 9), e(2, 0, 9), e(2, 0.5, 1), e(2, 0.5, 2)
    assert sorted([dear, cheaper, safer, best], key=rank_key) == [best, safer, cheaper, dear]
