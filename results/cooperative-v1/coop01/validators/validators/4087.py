import re

def validate(input_text: str) -> tuple[bool, str]:
    if not isinstance(input_text, str):
        return False, "format: input must be text"

    match = re.fullmatch(r"[ \t]*([0-9]+)[ \t]*(?:\r?\n)?", input_text)
    if match is None:
        return False, "format: expected one integer on a single line"

    digits = match.group(1).lstrip("0")
    if not digits or len(digits) > 4 or (len(digits) == 4 and digits > "1000"):
        return False, "range: a must be between 1 and 1000"

    return True, ""
