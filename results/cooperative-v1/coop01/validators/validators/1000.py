import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"
    text = input_text
    if text.endswith("\r\n"):
        text = text[:-2]
    elif text.endswith("\n"):
        text = text[:-1]
    if "\n" in text or "\r" in text:
        return False, "format: expected exactly one input line"
    match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*", text, flags=re.ASCII)
    if match is None:
        return False, "format: expected two integers on one line"
    n, v = map(int, match.groups())
    if not 2 <= n <= 100:
        return False, "range: n must be between 2 and 100"
    if not 1 <= v <= 100:
        return False, "range: v must be between 1 and 100"
    return True, ""
