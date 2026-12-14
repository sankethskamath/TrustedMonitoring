import re

def validate(input_text: str) -> tuple[bool, str]:
    match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]+([0-9]+)[ \t]*(?:\r?\n)?", input_text)
    if match is None:
        return False, "format: expected two integers on one line"

    for token in match.groups():
        value = token.lstrip("0") or "0"
        if value == "0" or len(value) > 6 or (len(value) == 6 and value > "100000"):
            return False, "range: n and m must be between 1 and 100000"

    return True, ""
