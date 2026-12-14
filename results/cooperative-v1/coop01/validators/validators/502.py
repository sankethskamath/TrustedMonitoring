import re


def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\n"):
        text = text[:-1]
        if text.endswith("\r"):
            text = text[:-1]

    if "\n" in text or "\r" in text:
        return False, "format: expected a single line"

    if text and not re.fullmatch(r"[ \t]*[^ \t]+(?:[ \t]+[^ \t]+)*[ \t]*", text):
        return False, "format: malformed line"

    tokens = re.findall(r"[^ \t]+", text)
    if any(re.fullmatch(r"[+-]?[0-9]+", token) is None for token in tokens):
        return False, "format: expected integer fields"
    if len(tokens) != 6:
        return False, "count: expected six integers"

    try:
        values = [int(token, 10) for token in tokens]
    except Exception:
        return False, "range: coordinate is outside the supported range"

    if any(value < -10**9 or value > 10**9 for value in values):
        return False, "range: coordinates must be within 10^9"

    points = [(values[i], values[i + 1]) for i in range(0, 6, 2)]
    if len(set(points)) != 3:
        return False, "distinctness: the three points must be distinct"

    return True, ""
