import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    text = input_text
    if text.endswith("\n"):
        text = text[:-1]
        if text.endswith("\r"):
            text = text[:-1]

    match = re.fullmatch(
        r"[ \t]*([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]+([+-]?[0-9]+)[ \t]*",
        text,
    )
    if match is None:
        return False, "format: expected three integers on one line"

    for token in match.groups():
        digits = token.lstrip("+-").lstrip("0") or "0"
        if token.startswith("-") or digits not in ("1", "2", "3", "4", "5", "6", "7", "8", "9"):
            return False, "range: each integer must be between 1 and 9"

    return True, ""
