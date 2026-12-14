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

    match = re.fullmatch(
        r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*",
        text,
        flags=re.ASCII,
    )
    if match is None:
        return False, "format: expected two integers on one line"

    try:
        a, b = map(int, match.groups())
    except Exception:
        return False, "format: invalid integer"

    if not (1 <= b < a <= 10**12):
        return False, "range: require 1 <= b < a <= 10^12"

    return True, ""
