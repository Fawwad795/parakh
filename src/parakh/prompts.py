"""Two ways to grade a page.

direct: the model sees the answer key, reads the page and gives the marks.
read:   the model never sees the key. It only copies the answers, and our code marks them.
"""

MODES = ("direct", "read")


def schema(mode: str, n: int) -> dict:
    props = {"q": {"type": "integer"}, "student_answer": {"type": "string"}}
    if mode == "direct":
        props["mark"] = {"type": "integer", "enum": [0, 1]}
    return {
        "type": "object",
        "properties": {
            "items": {
                "type": "array",
                "minItems": n,
                "maxItems": n,
                "items": {"type": "object", "properties": props, "required": list(props)},
            }
        },
        "required": ["items"],
    }


def prompt(mode: str, quiz: dict) -> str:
    n = len(quiz["items"])
    lines = [
        f"This photo shows one student's handwritten answers to a {n} question quiz: {quiz['title']}.",
        "For each question, copy the student's final answer exactly as written, in the script it is written in.",
        "Do not correct mistakes. If there is no answer, use an empty string.",
    ]
    if mode == "direct":
        lines.append(
            "Then mark it: 1 if it means the same as the answer key, 0 if it is wrong or missing. "
            "Many answers may be wrong, so judge what is on the page, not what should be there."
        )
        lines += [f"Q{i['q']}. {i['question']} | Answer key: {i['key']}" for i in quiz["items"]]
        lines.append('Return only JSON: {"items": [{"q": 1, "student_answer": "...", "mark": 0}, ...]}')
    else:
        lines += [f"Q{i['q']}. {i['question']}" for i in quiz["items"]]
        lines.append('Return only JSON: {"items": [{"q": 1, "student_answer": "..."}, ...]}')
    return "\n".join(lines)
