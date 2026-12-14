import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\r\n"):
        text = text[:-2]
    elif text.endswith("\n"):
        text = text[:-1]

    match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*", text)
    if match is None:
        return False, "format: expected exactly two integer tokens on one line"

    t, x = map(int, match.groups())
    if not (1 <= t <= 100 and 1 <= x <= 100):
        return False, "range: T and X must be between 1 and 100"

    return True, ""
