"""Two ways to grade a page.

direct: the model sees the photo, the answer key and the marking scheme, and gives the marks.
read:   the model never sees the key. It only copies the answers. Our rules mark the short questions,
        and the same model marks its own copy of a long answer against the scheme, without the photo.
"""

MODES = ("direct", "read")


def marks(item: dict) -> int:
    return item.get("marks", 1)


def _object(props: dict) -> dict:
    return {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}


def schema(mode: str, quiz: dict) -> dict:
    """One entry per question. A mark above the question's maximum cannot be written."""
    questions = {}
    for i in quiz["items"]:
        props = {"student_answer": {"type": "string"}}
        if mode == "direct":
            if i.get("long"):
                props["reason"] = {"type": "string"}
            props["mark"] = {"type": "integer", "enum": list(range(marks(i) + 1))}
        questions[f"q{i['q']}"] = _object(props)
    return _object(questions)


def _scheme(item: dict) -> list[str]:
    return [f"  - {s['marks']} mark{'s' if s['marks'] > 1 else ''}: {s['for']}" for s in item.get("scheme", [])]


def _example(mode: str, quiz: dict) -> str:
    parts = []
    for i in quiz["items"]:
        body = '"student_answer": "..."'
        if mode == "direct":
            body += (', "reason": "..."' if i.get("long") else "") + ', "mark": 0'
        parts.append(f'"q{i["q"]}": {{{body}}}')
    return "{" + ", ".join(parts) + "}"


COPY = (
    "For each question, copy the student's handwritten answer exactly as written, in the script it is written in. "
    "Copy mistakes too: if a sum, a word or a fact is wrong, write the wrong one and never correct it. "
    "For a short question copy only the final answer. For a long question copy all of the working. "
    "If there is no answer, use an empty string."
)


def prompt(mode: str, quiz: dict) -> str:
    n = len(quiz["items"])
    lines = [f"This photo shows one student's handwritten answers to a printed quiz with {n} questions: {quiz['title']}.",
             COPY]
    if mode == "direct":
        lines.append(
            "Then mark each answer in whole marks, from 0 to the maximum shown. Follow the answer key and the marking "
            "scheme. An answer that means the same as the key is right. Some answers may be wrong, so mark what is on "
            "the page, not what should be there. For a long question, first give a short reason that says which marks "
            "were earned."
        )
    for i in quiz["items"]:
        kind = "long question, " if i.get("long") else ""
        lines.append(f"Q{i['q']} ({kind}maximum {marks(i)}): {i['question']}")
        if mode == "direct":
            also = "; ".join(i.get("accept", []))
            lines.append(f"  Answer key: {i['key']}" + (f" (also right: {also})" if also else ""))
            if i.get("long"):
                lines += _scheme(i)
    lines.append(f"Return only JSON: {_example(mode, quiz)}")
    return "\n".join(lines)


def long_schema(item: dict) -> dict:
    return _object({"reason": {"type": "string"}, "mark": {"type": "integer", "enum": list(range(marks(item) + 1))}})


def long_prompt(item: dict, answer: str) -> str:
    """Second step of read mode: text only, no photo."""
    return "\n".join([
        "Mark one student's answer to one question. The answer was copied from handwriting, so ignore spelling.",
        f"Question (maximum {marks(item)}): {item['question']}",
        f"Answer key: {item['key']}", "Marking scheme:", *_scheme(item),
        "Give whole marks, only for what the student wrote. First give a short reason that says which marks were earned.",
        "Student's answer:", answer,
        'Return only JSON: {"reason": "...", "mark": 0}',
    ])
