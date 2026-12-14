import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"
    match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]*(?:\r?\n)?", input_text)
    if match is None:
        return False, "format: expected one integer on one line"
    x = int(match.group(1))
    if not 30 <= x <= 100:
        return False, "range: x must be between 30 and 100"
    return True, ""
