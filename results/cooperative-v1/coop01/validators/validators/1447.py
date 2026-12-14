import re

def validate(input_text: str) -> tuple[bool, str]:
    match = re.fullmatch(
        r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*(?:\r?\n)?",
        input_text,
    )
    if match is None:
        return False, "format: expected two integers on one line"

    for token in match.groups():
        value_text = token.lstrip("0") or "0"
        if len(value_text) > 4:
            return False, "range: n and m must be between 1 and 1000"
        value = int(value_text)
        if not 1 <= value <= 1000:
            return False, "range: n and m must be between 1 and 1000"

    return True, ""
