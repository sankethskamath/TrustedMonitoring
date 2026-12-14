import re

def validate(input_text: str) -> tuple[bool, str]:
    match = re.fullmatch(
        r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]+([0-9]+)[ \t]*(?:\r?\n)?",
        input_text,
    )
    if match is None:
        return False, "format: expected three integers on one line"

    for token in match.groups():
        value_text = token.lstrip("0") or "0"
        if len(value_text) > 2 or int(value_text) > 50:
            return False, "range: each integer must be between 0 and 50"

    return True, ""
